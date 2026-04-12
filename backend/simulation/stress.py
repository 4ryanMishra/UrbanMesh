"""
District Stress Score Calculation
Calculates a 0-100 stress score representing overall city health
"""
from models.schemas import CityState
from typing import List


def calc_stress_score(state: CityState) -> float:
    """
    Calculate district stress score (0-100) from city state.
    
    The stress score represents overall city health, combining:
    - Traffic pressure: road congestion levels and risk scores
    - Emergency risk: blocked routes for emergency vehicles
    - Event boost: active scenario events increase stress
    
    Formula:
        base_stress = traffic_pressure×0.70 + emergency_risk×0.30
        final_stress = base_stress + (0.08 × num_active_events)
        capped at 100.0
    
    Args:
        state: Current city state with roads, vehicles, events
    
    Returns:
        Stress score from 0.0 (healthy) to 100.0 (critical)
    
    Preconditions:
        - state.roads is not empty
        - All road congestion_levels are in [0.0, 1.0]
        - All road risk_scores are in [0.0, 100.0]
    
    Postconditions:
        - Returns value in [0.0, 100.0]
        - Higher values indicate worse city health
    """
    # Calculate traffic pressure from congestion and risk scores
    traffic_pressure = _calc_traffic_pressure(state)
    
    # Calculate emergency risk from blocked routes
    emergency_risk = _calc_emergency_risk(state)
    
    # Weighted combination (removed waste pressure)
    base_stress = (
        traffic_pressure * 0.70 +
        emergency_risk * 0.30
    )
    
    # Add event boost (0.08 per active event)
    num_events = len(state.active_events)
    event_boost = num_events * 0.08 * 100.0  # Scale to 0-100 range
    
    # Final stress score (capped at 100)
    final_stress = min(base_stress + event_boost, 100.0)
    
    return final_stress


def _calc_traffic_pressure(state: CityState) -> float:
    """
    Calculate traffic pressure from road congestion levels and risk scores.
    
    Considers:
    - Average congestion across all roads
    - Average risk score across all roads (if available)
    - Number of jammed roads (congestion > 0.8)
    - Number of high-risk roads (risk_score > 70, if available)
    - Peak congestion level
    
    Returns:
        Pressure score 0-100
    """
    if not state.roads:
        return 0.0
    
    total_congestion = 0.0
    total_risk = 0.0
    jammed_count = 0
    high_risk_count = 0
    max_congestion = 0.0
    has_risk_scores = hasattr(state.roads[0], 'risk_score')
    
    for road in state.roads:
        # Accumulate congestion levels
        total_congestion += road.congestion_level
        
        # Accumulate risk scores (if field exists)
        if has_risk_scores:
            total_risk += road.risk_score
        
        # Count jammed roads
        if road.congestion_level > 0.8:
            jammed_count += 1
        
        # Count high-risk roads (if field exists)
        if has_risk_scores and road.risk_score > 70.0:
            high_risk_count += 1
        
        # Track peak congestion
        max_congestion = max(max_congestion, road.congestion_level)
    
    # Average congestion (0-1, scale to 0-100)
    avg_congestion = (total_congestion / len(state.roads)) * 100.0
    
    # Average risk score (already 0-100, or 0 if not available)
    avg_risk = (total_risk / len(state.roads)) if has_risk_scores else 0.0
    
    # Jammed ratio (0-1, scale to 0-100)
    jammed_ratio = (jammed_count / len(state.roads)) * 100.0
    
    # High-risk ratio (0-1, scale to 0-100, or 0 if not available)
    high_risk_ratio = ((high_risk_count / len(state.roads)) * 100.0) if has_risk_scores else 0.0
    
    # Peak congestion (0-1, scale to 0-100)
    peak_congestion = max_congestion * 100.0
    
    # Combine metrics with weights
    # If risk scores available:
    # - 25% from average congestion
    # - 30% from average risk score
    # - 20% from jammed roads
    # - 15% from high-risk roads
    # - 10% from peak congestion
    # If risk scores not available:
    # - 40% from average congestion
    # - 40% from jammed roads
    # - 20% from peak congestion
    if has_risk_scores:
        pressure = (
            avg_congestion * 0.25 +
            avg_risk * 0.30 +
            jammed_ratio * 0.20 +
            high_risk_ratio * 0.15 +
            peak_congestion * 0.10
        )
    else:
        pressure = (
            avg_congestion * 0.40 +
            jammed_ratio * 0.40 +
            peak_congestion * 0.20
        )
    
    return min(pressure, 100.0)


def _calc_emergency_risk(state: CityState) -> float:
    """
    Calculate emergency risk from blocked routes.
    
    Considers:
    - Number of emergency vehicles
    - Roads with high congestion that block emergency routes
    - Emergency vehicles delayed by traffic
    
    Returns:
        Risk score 0-100
    """
    if not state.roads:
        return 0.0
    
    # Count emergency vehicles
    emergency_vehicles = [v for v in state.vehicles if v.type == "emergency"]
    
    if not emergency_vehicles:
        # No emergency vehicles = baseline risk from blocked routes
        blocked_roads = sum(1 for road in state.roads if road.congestion_level > 0.8)
        blocked_ratio = blocked_roads / len(state.roads)
        return blocked_ratio * 100.0
    
    # Count roads with high congestion (potential blockers)
    blocked_roads = sum(1 for road in state.roads if road.congestion_level > 0.8)
    blocked_ratio = blocked_roads / len(state.roads)
    
    # Count emergency vehicles that are delayed (on congested routes)
    delayed_vehicles = 0
    for vehicle in emergency_vehicles:
        if vehicle.status == "en_route" and len(vehicle.route) > vehicle.current_segment_index + 1:
            # Check if current road segment is congested
            current_node = vehicle.route[vehicle.current_segment_index]
            next_node = vehicle.route[vehicle.current_segment_index + 1]
            
            # Find the road segment
            for road in state.roads:
                if road.from_node == current_node and road.to_node == next_node:
                    if road.congestion_level > 0.6:
                        delayed_vehicles += 1
                    break
    
    # Delayed ratio
    delayed_ratio = delayed_vehicles / len(emergency_vehicles) if emergency_vehicles else 0.0
    
    # Combine metrics with weights
    # - 60% from blocked roads
    # - 40% from delayed emergency vehicles
    risk = (
        blocked_ratio * 100.0 * 0.60 +
        delayed_ratio * 100.0 * 0.40
    )
    
    return min(risk, 100.0)
