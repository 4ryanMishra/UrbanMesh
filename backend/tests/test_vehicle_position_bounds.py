"""
Property Test: Vehicle Position Bounds
Validates: Requirements 7.6, 23.2, 23.3

Property 7: Vehicle Position Bounds
- Vehicle coordinates must always stay within Tambaram bounds [12.91-12.94 lat, 80.09-80.11 lon]
- Test with random routes and progress values
"""

import pytest
from hypothesis import given, strategies as st
from models.schemas import Coordinates, Vehicle
from simulation.vehicle_updates import updateVehiclePosition

# Tambaram bounds
MIN_LAT = 12.91
MAX_LAT = 12.94
MIN_LON = 80.09
MAX_LON = 80.11

@given(
    start_lat=st.floats(min_value=MIN_LAT, max_value=MAX_LAT),
    start_lon=st.floats(min_value=MIN_LON, max_value=MAX_LON),
    end_lat=st.floats(min_value=MIN_LAT, max_value=MAX_LAT),
    end_lon=st.floats(min_value=MIN_LON, max_value=MAX_LON),
    progress=st.floats(min_value=0.0, max_value=1.0),
    delta_time=st.floats(min_value=1.0, max_value=300.0)
)
def test_vehicle_position_always_within_tambaram_bounds(
    start_lat, start_lon, end_lat, end_lon, progress, delta_time
):
    """
    Property: Vehicle coordinates must always stay within Tambaram bounds
    """
    # Create vehicle with route
    vehicle = Vehicle(
        id="TEST_TRUCK_1",
        type="waste_truck",
        coords=Coordinates(lat=start_lat, lon=start_lon),
        status="en_route",
        route=["NODE_A", "NODE_B"],
        progress=progress,
        current_segment_index=0
    )
    
    # Mock road network with coordinates within bounds
    road_network = {
        "NODE_A": Coordinates(lat=start_lat, lon=start_lon),
        "NODE_B": Coordinates(lat=end_lat, lon=end_lon)
    }
    
    # Mock travel times
    travel_times = {("NODE_A", "NODE_B"): 10.0}
    
    # Update vehicle position
    updateVehiclePosition(vehicle, road_network, travel_times, delta_time)
    
    # Assert coordinates within bounds
    assert MIN_LAT <= vehicle.coords.lat <= MAX_LAT, \
        f"Latitude {vehicle.coords.lat} out of bounds [{MIN_LAT}, {MAX_LAT}]"
    assert MIN_LON <= vehicle.coords.lon <= MAX_LON, \
        f"Longitude {vehicle.coords.lon} out of bounds [{MIN_LON}, {MAX_LON}]"


def test_vehicle_position_bounds_with_real_tambaram_nodes():
    """Test with actual Tambaram node coordinates"""
    from data.city_graph import NODES
    
    # Test all pairs of real nodes
    node_ids = list(NODES.keys())
    
    for i, start_node_id in enumerate(node_ids):
        for end_node_id in node_ids[i+1:]:
            vehicle = Vehicle(
                id=f"TEST_{i}",
                type="waste_truck",
                coords=NODES[start_node_id].coords,
                status="en_route",
                route=[start_node_id, end_node_id],
                progress=0.5,
                current_segment_index=0
            )
            
            road_network = {nid: node.coords for nid, node in NODES.items()}
            travel_times = {(start_node_id, end_node_id): 10.0}
            
            updateVehiclePosition(vehicle, road_network, travel_times, 5.0)
            
            # Assert within bounds
            assert MIN_LAT <= vehicle.coords.lat <= MAX_LAT
            assert MIN_LON <= vehicle.coords.lon <= MAX_LON


def test_vehicle_at_route_boundaries():
    """Test vehicle position at route start and end"""
    start_coord = Coordinates(lat=12.92, lon=80.10)
    end_coord = Coordinates(lat=12.93, lon=80.105)
    
    # Test at start (progress = 0.0)
    vehicle_start = Vehicle(
        id="TEST_START",
        type="waste_truck",
        coords=start_coord,
        status="en_route",
        route=["NODE_A", "NODE_B"],
        progress=0.0,
        current_segment_index=0
    )
    
    road_network = {
        "NODE_A": start_coord,
        "NODE_B": end_coord
    }
    travel_times = {("NODE_A", "NODE_B"): 10.0}
    
    updateVehiclePosition(vehicle_start, road_network, travel_times, 0.1)
    
    assert MIN_LAT <= vehicle_start.coords.lat <= MAX_LAT
    assert MIN_LON <= vehicle_start.coords.lon <= MAX_LON
    
    # Test at end (progress = 1.0)
    vehicle_end = Vehicle(
        id="TEST_END",
        type="waste_truck",
        coords=end_coord,
        status="en_route",
        route=["NODE_A", "NODE_B"],
        progress=0.99,
        current_segment_index=0
    )
    
    updateVehiclePosition(vehicle_end, road_network, travel_times, 1.0)
    
    assert MIN_LAT <= vehicle_end.coords.lat <= MAX_LAT
    assert MIN_LON <= vehicle_end.coords.lon <= MAX_LON
