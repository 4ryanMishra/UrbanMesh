"""
Optimization triggers and vehicle dispatch logic.

Handles automatic dispatch of emergency vehicles based on
critical conditions in the city.
(Waste truck dispatch removed - see Task 4.1.1-4.1.3)
"""
from typing import Dict, List
from models.schemas import CityState, Vehicle, Node, RoadSegment
from optimization.dijkstra import dijkstraWithCongestion


def checkOptimizationTriggers(state: CityState) -> CityState:
    """
    Check for optimization triggers and dispatch vehicles accordingly.
    
    This function implements the core autonomous dispatch logic:
    1. Reroute emergency vehicles if congestion on route exceeds 0.6
    
    Args:
        state: Current city state
    
    Returns:
        Updated city state with dispatched vehicles
    
    Requirements:
        - 6.3: Reroute emergency vehicles around congestion
        - 22.10: Congestion reroute threshold = 0.6
    """
    # Convert to dicts for easier lookup
    nodes_dict = {node.id: node for node in state.nodes}
    roads_dict = {road.id: road for road in state.roads}
    vehicles_dict = {vehicle.id: vehicle for vehicle in state.vehicles}
    for vehicle in state.vehicles:
        if vehicle.type == "emergency" and vehicle.status == "en_route":
            # Check if current route has high congestion (>0.6)
            needs_reroute = False
            
            if len(vehicle.route) > vehicle.current_segment_index + 1:
                # Get current and next node
                current_node_id = vehicle.route[vehicle.current_segment_index]
                next_node_id = vehicle.route[vehicle.current_segment_index + 1]
                
                # Find road segment
                road_key = f"ROAD_{current_node_id.split('_')[1]}_{next_node_id.split('_')[1]}"
                road = roads_dict.get(road_key)
                
                if road and road.congestion_level > 0.6:
                    needs_reroute = True
            
            # Reroute if needed
            if needs_reroute and len(vehicle.route) > 0:
                # Get destination (last node in route)
                destination = vehicle.route[-1]
                current_position = vehicle.route[vehicle.current_segment_index]
                
                # Compute new route using Dijkstra with congestion penalties
                new_route = dijkstraWithCongestion(
                    start_node=current_position,
                    end_node=destination,
                    graph=nodes_dict,
                    roads=roads_dict
                )
                
                if len(new_route) > 1:
                    # Update vehicle with new route
                    updated_vehicle = vehicle.model_copy(deep=True)
                    updated_vehicle.route = new_route
                    updated_vehicle.current_segment_index = 0
                    updated_vehicle.progress = 0.0
                    
                    vehicles_dict[vehicle.id] = updated_vehicle
    
    # ========================================================================
    # Build updated state
    # ========================================================================
    updated_state = state.model_copy(deep=True)
    updated_state.vehicles = list(vehicles_dict.values())
    
    return updated_state
