"""
Main simulation engine - orchestrates all updates
"""
from models.schemas import CityState, RoadSegment, Vehicle, Alert, Coordinates
from simulation.traffic import update_traffic_congestion, get_downstream_roads
from simulation.event_overlay import get_event_waste_multiplier, get_event_speed_factor, get_event_capacity_factor
from simulation.stress import calc_stress_score
from simulation.dispatch import checkOptimizationTriggers
from simulation.vehicle_updates import updateVehiclePosition
from simulation.alerts import generateAlerts, limitAlertHistory
from simulation.state_engine import StateEngine
from ml.ml_predictor import MLPredictor
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from queue import Queue
import uuid


# ============================================================================
# Global State Engine and ML Predictor (initialized on first use)
# ============================================================================
_state_engine: Optional[StateEngine] = None
_ml_predictor: Optional[MLPredictor] = None
_cv_queue: Optional[Queue] = None


def get_state_engine(roads: Dict[str, RoadSegment]) -> StateEngine:
    """
    Get or create global StateEngine instance.
    
    Args:
        roads: Dictionary of road_id -> RoadSegment
    
    Returns:
        StateEngine instance
    """
    global _state_engine
    
    if _state_engine is None:
        # Build road graph from roads
        road_graph = {}
        for road_id, road in roads.items():
            # Get adjacent roads (roads that start from this road's end node)
            adjacent_roads = [
                r.id for r in roads.values()
                if r.from_node == road.to_node
            ]
            road_graph[road_id] = adjacent_roads
        
        _state_engine = StateEngine(road_graph)
    
    return _state_engine


def get_ml_predictor() -> MLPredictor:
    """
    Get or create global MLPredictor instance.
    
    Returns:
        MLPredictor instance
    """
    global _ml_predictor
    
    if _ml_predictor is None:
        _ml_predictor = MLPredictor()
        _ml_predictor.load_models()
    
    return _ml_predictor


def run_simulation_tick(state: CityState, delta_time: float, cv_queue: Optional[Queue] = None) -> CityState:
    """
    Execute one simulation tick - update all city state.
    
    This is the heart of the simulation engine. Every 5 seconds (in demo mode),
    this function:
    1. Processes CV queue and updates road states (if CV engine active)
    2. Updates all road congestion levels with propagation
    3. Updates all vehicle positions along routes
    4. Computes risk scores for all roads
    5. Generates alerts for critical conditions
    
    Args:
        state: Current city state
        delta_time: Time elapsed since last tick (seconds)
        cv_queue: Optional CV queue for computer vision data
    
    Returns:
        Updated city state after simulation step
    
    Preconditions:
        - state.timestamp is valid
        - delta_time > 0.0
        - All roads have valid congestion levels [0.0, 1.0]
    
    Postconditions:
        - Returns updated state with incremented tick counter
        - All road congestion levels reflect current traffic
        - All vehicle positions updated along routes
        - Risk scores computed for all roads
        - Alerts generated for critical conditions
        - State timestamp advanced by delta_time
    """
    # Get current simulation hour for time-of-day multipliers
    current_hour = state.timestamp.hour
    
    # ========================================================================
    # STEP 0: Advance event timers and remove expired events
    # ========================================================================
    # Mutate active_events in-place to preserve global reference
    expired_event_ids = []
    for event_id, event in state.active_events.items():
        # Update elapsed time
        event['elapsed_minutes'] += (delta_time / 60.0)  # delta_time is in seconds
        
        # Mark expired events for removal
        if event['elapsed_minutes'] >= event['duration_minutes']:
            expired_event_ids.append(event_id)
    
    # Remove expired events
    for event_id in expired_event_ids:
        del state.active_events[event_id]
    
    # Convert state to mutable dicts for updates
    nodes_dict = {node.id: node for node in state.nodes}
    roads_dict = {road.id: road for road in state.roads}
    vehicles_dict = {vehicle.id: vehicle for vehicle in state.vehicles}
    
    # Get or create state engine and ML predictor
    state_engine = get_state_engine(roads_dict)
    ml_predictor = get_ml_predictor()
    
    # ========================================================================
    # STEP 0.5: Process CV queue and update road states (Task 4.1.4, 4.1.5)
    # ========================================================================
    if cv_queue is not None and not cv_queue.empty():
        # Process CV queue to update camera road states
        roads_list = list(roads_dict.values())
        updated_roads = state_engine.process_cv_queue(cv_queue, roads_list)
        # Update roads_dict with processed roads
        for road in updated_roads:
            roads_dict[road.id] = road
    
    # Store previous road congestion for alert change detection
    previous_road_congestion = {road.id: road.congestion_level for road in state.roads}
    
    # ========================================================================
    # STEP 1: Update traffic congestion with CV override or time-of-day
    # ========================================================================
    for road_id, road in roads_dict.items():
        # Task 4.1.6: Use CV override for camera roads (has_cv_data=True)
        if road.has_cv_data and road.cv_vehicle_count is not None:
            # Use CV vehicle count to compute density override
            road.congestion_level = state_engine.compute_density_override(road, road.cv_vehicle_count)
            # Note: density_level field will be added in Task 1.2.7
            # road.density_level = state_engine.classify_density(road.congestion_level)
        else:
            # Task 4.1.7: Use time-of-day multipliers for non-camera roads
            # Count vehicles on this road segment
            vehicles_on_road = sum(
                1 for v in vehicles_dict.values()
                if v.status == "en_route" and len(v.route) > v.current_segment_index + 1
                and v.route[v.current_segment_index] == road.from_node
                and v.route[v.current_segment_index + 1] == road.to_node
            )
            
            # Get downstream roads for propagation
            downstream_roads = get_downstream_roads(roads_dict, road.to_node)
            
            # Update congestion with propagation (existing logic)
            updated_road = update_traffic_congestion(road, downstream_roads, vehicles_on_road)
            
            # Apply time-of-day density computation
            road.congestion_level = state_engine.compute_time_of_day_density(
                updated_road, 
                current_hour
            )
            # Note: density_level field will be added in Task 1.2.7
            # road.density_level = state_engine.classify_density(road.congestion_level)
        
        roads_dict[road_id] = road
    
    # ========================================================================
    # STEP 1.5: Propagate congestion and compute risk scores (Tasks 4.1.10, 4.1.11)
    # ========================================================================
    # Task 4.1.10: Call state_engine.propagate_congestion() each tick
    roads_list = list(roads_dict.values())
    updated_roads = state_engine.propagate_congestion(roads_list)
    # Update roads_dict with propagated congestion
    for road in updated_roads:
        roads_dict[road.id] = road
    
    # Task 4.1.11: Call state_engine.compute_risk_score() for all roads
    # Note: risk_score field will be added in Task 1.2.7
    # For now, compute but don't store (will be used when field is added)
    for road_id, road in roads_dict.items():
        risk_score = state_engine.compute_risk_score(road)
        # road.risk_score = risk_score  # Uncomment when field is added
        roads_dict[road_id] = road
    
    # ========================================================================
    # STEP 1.6: Update ML predictions for all roads
    # ========================================================================
    roads_list = list(roads_dict.values())
    updated_roads = ml_predictor.predict_all_roads(roads_list)
    # Update roads_dict with ML predictions
    for road in updated_roads:
        roads_dict[road.id] = road
    
    # ========================================================================
    # STEP 2: Update vehicle positions and speeds based on road density
    # ========================================================================
    # Task 4.1.8, 4.1.9: Update vehicle speed based on road density
    # Implement inverse proportionality: speed = base_speed / (1 + density)
    # This translates to: travel_time = base_travel_time * (1 + density)
    for road_id, road in roads_dict.items():
        # Apply density-based speed adjustment
        density_factor = 1.0 + road.congestion_level
        road.current_travel_time = road.base_travel_time * density_factor
        roads_dict[road_id] = road
    
    for vehicle_id, vehicle in vehicles_dict.items():
        updated_vehicle = updateVehiclePosition(vehicle, nodes_dict, roads_dict, delta_time)
        vehicles_dict[vehicle_id] = updated_vehicle
    
    # ========================================================================
    # STEP 3: Generate alerts for critical conditions
    # ========================================================================
    new_alerts = generateAlerts(
        roads=list(roads_dict.values()),
        vehicles=list(vehicles_dict.values()),
        nodes_dict=nodes_dict,
        timestamp=state.timestamp + timedelta(seconds=delta_time),
        previous_road_congestion=previous_road_congestion
    )
    
    # Combine with existing alert history and limit to 50 most recent
    all_alerts = state.alerts + new_alerts
    limited_alerts = limitAlertHistory(all_alerts, max_alerts=50)
    
    # ========================================================================
    # STEP 4: Build updated state
    # ========================================================================
    # Get recent violations from state engine
    recent_violations = state_engine.get_recent_violations()
    
    updated_state = CityState(
        timestamp=state.timestamp + timedelta(seconds=delta_time),
        tick=state.tick + 1,
        nodes=list(nodes_dict.values()),
        roads=list(roads_dict.values()),
        vehicles=list(vehicles_dict.values()),
        alerts=limited_alerts,  # Limited alert history (max 50)
        violations=recent_violations,  # Recent violations (last 60 seconds)
        simulation_speed=state.simulation_speed,
        active_events=state.active_events
    )
    
    # ========================================================================
    # STEP 5: Check optimization triggers and dispatch vehicles
    # ========================================================================
    updated_state = checkOptimizationTriggers(updated_state)
    
    # ========================================================================
    # STEP 6: Calculate stress score
    # ========================================================================
    stress_score = calc_stress_score(updated_state)
    updated_state.stress_score = stress_score
    
    return updated_state
