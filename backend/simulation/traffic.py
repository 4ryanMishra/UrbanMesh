"""
Traffic congestion updates with downstream propagation
"""
from models.schemas import RoadSegment
from typing import List, Dict

# Congestion propagation threshold (propagate if > 70%)
CONGESTION_PROPAGATION_THRESHOLD = 0.7

# Congestion propagation factor (downstream gets 50% of upstream)
CONGESTION_PROPAGATION_FACTOR = 0.5

# Smoothing factor for congestion updates
CONGESTION_SMOOTHING_FACTOR = 0.4

# Road capacity (max vehicles per segment)
DEFAULT_ROAD_CAPACITY = 10


def update_traffic_congestion(
    road: RoadSegment,
    downstream_roads: List[RoadSegment],
    vehicles_on_road: int
) -> RoadSegment:
    """
    Update road congestion level with downstream propagation.
    
    Implements:
    - Base congestion from vehicle density: min(vehicle_count / capacity, 1.0)
    - Downstream propagation: if upstream > 0.7, propagate 50% to downstream
    - Smoothing factor 0.4 for new congestion values
    - Travel time penalty: base_time * (1 + congestion * 2)
    
    Args:
        road: Current road segment
        downstream_roads: Connected downstream road segments
        vehicles_on_road: Number of vehicles currently on this road
    
    Returns:
        Updated road with new congestion level and travel time
    
    Preconditions:
        - road.congestion_level >= 0.0 and road.congestion_level <= 1.0
        - vehicles_on_road >= 0
        - road.base_travel_time > 0.0
    
    Postconditions:
        - result.congestion_level >= 0.0 and result.congestion_level <= 1.0
        - result.current_travel_time = result.base_travel_time * (1 + result.congestion_level * 2)
        - Congestion propagates to downstream if result.congestion_level > 0.7
    """
    # Calculate base congestion from vehicle density
    base_congestion = min(vehicles_on_road / DEFAULT_ROAD_CAPACITY, 1.0)
    
    # Check for downstream congestion propagation
    downstream_congestion = 0.0
    for downstream_road in downstream_roads:
        if downstream_road.congestion_level > CONGESTION_PROPAGATION_THRESHOLD:
            # Propagate 50% of downstream congestion
            propagated = downstream_road.congestion_level * CONGESTION_PROPAGATION_FACTOR
            downstream_congestion = max(downstream_congestion, propagated)
    
    # Combine base and downstream congestion
    new_congestion = min(base_congestion + downstream_congestion, 1.0)
    
    # Apply smoothing (40% new value, 60% old value)
    smoothed_congestion = (
        CONGESTION_SMOOTHING_FACTOR * new_congestion +
        (1 - CONGESTION_SMOOTHING_FACTOR) * road.congestion_level
    )
    
    # Ensure bounds [0.0, 1.0]
    smoothed_congestion = max(0.0, min(smoothed_congestion, 1.0))
    
    # Calculate travel time with congestion penalty
    # Formula: base_time * (1 + congestion * 2)
    # At 0% congestion: travel_time = base_time
    # At 50% congestion: travel_time = base_time * 2
    # At 100% congestion: travel_time = base_time * 3
    new_travel_time = road.base_travel_time * (1.0 + smoothed_congestion * 2.0)
    
    # Create updated road (immutable update)
    updated_road = road.model_copy(deep=True)
    updated_road.congestion_level = smoothed_congestion
    updated_road.current_travel_time = new_travel_time
    updated_road.vehicle_count = vehicles_on_road
    
    return updated_road


def get_downstream_roads(
    all_roads: Dict[str, RoadSegment],
    from_node: str
) -> List[RoadSegment]:
    """
    Get all roads that start from the given node (downstream roads).
    
    Args:
        all_roads: Dictionary of all road segments
        from_node: Node ID to find downstream roads from
    
    Returns:
        List of road segments starting from from_node
    """
    downstream = []
    for road in all_roads.values():
        if road.from_node == from_node:
            downstream.append(road)
    return downstream
