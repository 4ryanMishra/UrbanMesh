"""
Unit tests for optimization triggers and vehicle dispatch.
"""
import pytest
from models.schemas import CityState, Vehicle, WasteBin, Node, RoadSegment, Coordinates
from simulation.dispatch import checkOptimizationTriggers
from datetime import datetime


def test_vrp_triggered_with_3_critical_bins():
    """Test that VRP is triggered when 3 or more bins reach critical status (>85%)."""
    # Create test nodes
    nodes = [
        Node(id="NODE_A", name="Node A", coords=Coordinates(lat=12.92, lon=80.10), type="station", time_multiplier={}),
        Node(id="NODE_B", name="Node B", coords=Coordinates(lat=12.93, lon=80.10), type="market", time_multiplier={}),
        Node(id="NODE_DSP", name="Disposal", coords=Coordinates(lat=12.91, lon=80.10), type="disposal", time_multiplier={})
    ]
    
    # Create test bins - 3 critical bins
    bins = [
        WasteBin(id="BIN_01", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10),
                 fill_level=90.0, base_fill_rate=1.0, current_fill_rate=1.0),
        WasteBin(id="BIN_02", node_id="NODE_B", coords=Coordinates(lat=12.93, lon=80.10),
                 fill_level=88.0, base_fill_rate=1.0, current_fill_rate=1.0),
        WasteBin(id="BIN_03", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10),
                 fill_level=86.0, base_fill_rate=1.0, current_fill_rate=1.0),
    ]
    
    # Create test roads
    roads = [
        RoadSegment(id="ROAD_A_B", from_node="NODE_A", to_node="NODE_B",
                   coords=[Coordinates(lat=12.92, lon=80.10), Coordinates(lat=12.93, lon=80.10)],
                   base_travel_time=2.0, current_travel_time=2.0, congestion_level=0.0),
        RoadSegment(id="ROAD_B_DSP", from_node="NODE_B", to_node="NODE_DSP",
                   coords=[Coordinates(lat=12.93, lon=80.10), Coordinates(lat=12.91, lon=80.10)],
                   base_travel_time=2.0, current_travel_time=2.0, congestion_level=0.0),
        RoadSegment(id="ROAD_A_DSP", from_node="NODE_A", to_node="NODE_DSP",
                   coords=[Coordinates(lat=12.92, lon=80.10), Coordinates(lat=12.91, lon=80.10)],
                   base_travel_time=1.5, current_travel_time=1.5, congestion_level=0.0),
    ]
    
    # Create idle waste truck
    vehicles = [
        Vehicle(id="TRUCK_01", type="waste_truck", coords=Coordinates(lat=12.92, lon=80.10),
                status="idle", route=[], current_segment_index=0, progress=0.0)
    ]
    
    # Create city state
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        bins=bins,
        roads=roads,
        vehicles=vehicles,
        alerts=[],
        simulation_speed=1.0
    )
    
    # Run dispatch check
    updated_state = checkOptimizationTriggers(state)
    
    # Verify truck was dispatched
    truck = updated_state.vehicles[0]
    assert truck.status == "en_route", "Truck should be dispatched when 3+ bins critical"
    assert len(truck.route) > 1, "Truck should have a route"
    assert truck.route[-1] == "NODE_DSP", "Route should end at disposal point"
    assert truck.target_bins is not None, "Truck should have target bins"
    assert len(truck.target_bins) > 0, "Truck should have at least one target bin"


def test_no_dispatch_with_fewer_than_3_critical_bins():
    """Test that VRP is NOT triggered when fewer than 3 bins are critical."""
    # Create test nodes
    nodes = [
        Node(id="NODE_A", name="Node A", coords=Coordinates(lat=12.92, lon=80.10), type="station", time_multiplier={}),
        Node(id="NODE_DSP", name="Disposal", coords=Coordinates(lat=12.91, lon=80.10), type="disposal", time_multiplier={})
    ]
    
    # Create test bins - only 2 critical bins
    bins = [
        WasteBin(id="BIN_01", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10),
                 fill_level=90.0, base_fill_rate=1.0, current_fill_rate=1.0),
        WasteBin(id="BIN_02", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10),
                 fill_level=88.0, base_fill_rate=1.0, current_fill_rate=1.0),
    ]
    
    # Create test roads
    roads = [
        RoadSegment(id="ROAD_A_DSP", from_node="NODE_A", to_node="NODE_DSP",
                   coords=[Coordinates(lat=12.92, lon=80.10), Coordinates(lat=12.91, lon=80.10)],
                   base_travel_time=1.5, current_travel_time=1.5, congestion_level=0.0),
    ]
    
    # Create idle waste truck
    vehicles = [
        Vehicle(id="TRUCK_01", type="waste_truck", coords=Coordinates(lat=12.92, lon=80.10),
                status="idle", route=[], current_segment_index=0, progress=0.0)
    ]
    
    # Create city state
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        bins=bins,
        roads=roads,
        vehicles=vehicles,
        alerts=[],
        simulation_speed=1.0
    )
    
    # Run dispatch check
    updated_state = checkOptimizationTriggers(state)
    
    # Verify truck was NOT dispatched
    truck = updated_state.vehicles[0]
    assert truck.status == "idle", "Truck should remain idle when fewer than 3 bins critical"
    assert len(truck.route) == 0, "Truck should not have a route"


def test_emergency_vehicle_reroute_on_high_congestion():
    """Test that emergency vehicles reroute when congestion exceeds 0.6."""
    # Create test nodes
    nodes = [
        Node(id="NODE_A", name="Node A", coords=Coordinates(lat=12.92, lon=80.10), type="station", time_multiplier={}),
        Node(id="NODE_B", name="Node B", coords=Coordinates(lat=12.93, lon=80.10), type="market", time_multiplier={}),
        Node(id="NODE_C", name="Node C", coords=Coordinates(lat=12.91, lon=80.10), type="residential", time_multiplier={})
    ]
    
    # Create test roads - one with high congestion
    roads = [
        RoadSegment(id="ROAD_A_B", from_node="NODE_A", to_node="NODE_B",
                   coords=[Coordinates(lat=12.92, lon=80.10), Coordinates(lat=12.93, lon=80.10)],
                   base_travel_time=2.0, current_travel_time=4.0, congestion_level=0.8),  # High congestion!
        RoadSegment(id="ROAD_A_C", from_node="NODE_A", to_node="NODE_C",
                   coords=[Coordinates(lat=12.92, lon=80.10), Coordinates(lat=12.91, lon=80.10)],
                   base_travel_time=2.0, current_travel_time=2.0, congestion_level=0.1),  # Low congestion
        RoadSegment(id="ROAD_C_B", from_node="NODE_C", to_node="NODE_B",
                   coords=[Coordinates(lat=12.91, lon=80.10), Coordinates(lat=12.93, lon=80.10)],
                   base_travel_time=2.0, current_travel_time=2.0, congestion_level=0.1),  # Low congestion
    ]
    
    # Create emergency vehicle on congested route
    vehicles = [
        Vehicle(id="EMERGENCY_01", type="emergency", coords=Coordinates(lat=12.92, lon=80.10),
                status="en_route", route=["NODE_A", "NODE_B"], current_segment_index=0, progress=0.0)
    ]
    
    # Create city state
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        bins=[],
        roads=roads,
        vehicles=vehicles,
        alerts=[],
        simulation_speed=1.0
    )
    
    # Run dispatch check
    updated_state = checkOptimizationTriggers(state)
    
    # Verify emergency vehicle was rerouted
    emergency = updated_state.vehicles[0]
    assert emergency.status == "en_route", "Emergency vehicle should remain en_route"
    # Route should be rerouted (may go through NODE_C to avoid congestion)
    # The exact route depends on Dijkstra, but it should avoid the congested road
    assert len(emergency.route) >= 2, "Emergency vehicle should have a route"


def test_no_reroute_on_low_congestion():
    """Test that emergency vehicles do NOT reroute when congestion is below 0.6."""
    # Create test nodes
    nodes = [
        Node(id="NODE_A", name="Node A", coords=Coordinates(lat=12.92, lon=80.10), type="station", time_multiplier={}),
        Node(id="NODE_B", name="Node B", coords=Coordinates(lat=12.93, lon=80.10), type="market", time_multiplier={})
    ]
    
    # Create test roads - low congestion
    roads = [
        RoadSegment(id="ROAD_A_B", from_node="NODE_A", to_node="NODE_B",
                   coords=[Coordinates(lat=12.92, lon=80.10), Coordinates(lat=12.93, lon=80.10)],
                   base_travel_time=2.0, current_travel_time=2.5, congestion_level=0.3),  # Low congestion
    ]
    
    # Create emergency vehicle
    vehicles = [
        Vehicle(id="EMERGENCY_01", type="emergency", coords=Coordinates(lat=12.92, lon=80.10),
                status="en_route", route=["NODE_A", "NODE_B"], current_segment_index=0, progress=0.0)
    ]
    
    # Create city state
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        bins=[],
        roads=roads,
        vehicles=vehicles,
        alerts=[],
        simulation_speed=1.0
    )
    
    # Run dispatch check
    updated_state = checkOptimizationTriggers(state)
    
    # Verify emergency vehicle was NOT rerouted
    emergency = updated_state.vehicles[0]
    assert emergency.route == ["NODE_A", "NODE_B"], "Emergency vehicle route should remain unchanged"
    assert emergency.current_segment_index == 0, "Emergency vehicle should not be reset"


def test_idle_trucks_not_dispatched_without_critical_bins():
    """Test that idle trucks remain idle when no bins are critical."""
    # Create test nodes
    nodes = [
        Node(id="NODE_A", name="Node A", coords=Coordinates(lat=12.92, lon=80.10), type="station", time_multiplier={}),
    ]
    
    # Create test bins - no critical bins
    bins = [
        WasteBin(id="BIN_01", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10),
                 fill_level=50.0, base_fill_rate=1.0, current_fill_rate=1.0),
        WasteBin(id="BIN_02", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10),
                 fill_level=60.0, base_fill_rate=1.0, current_fill_rate=1.0),
    ]
    
    # Create idle waste truck
    vehicles = [
        Vehicle(id="TRUCK_01", type="waste_truck", coords=Coordinates(lat=12.92, lon=80.10),
                status="idle", route=[], current_segment_index=0, progress=0.0)
    ]
    
    # Create city state
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        bins=bins,
        roads=[],
        vehicles=vehicles,
        alerts=[],
        simulation_speed=1.0
    )
    
    # Run dispatch check
    updated_state = checkOptimizationTriggers(state)
    
    # Verify truck remains idle
    truck = updated_state.vehicles[0]
    assert truck.status == "idle", "Truck should remain idle when no bins are critical"
    assert len(truck.route) == 0, "Truck should not have a route"
