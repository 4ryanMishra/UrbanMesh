"""
Integration test for dispatch functionality in simulation engine.
"""
import pytest
from models.schemas import CityState, Vehicle, WasteBin, Node, RoadSegment, Coordinates
from simulation.engine import run_simulation_tick
from datetime import datetime


def test_dispatch_integration_with_simulation_tick():
    """Test that dispatch is triggered during simulation tick when bins reach critical."""
    # Create test nodes
    nodes = [
        Node(id="NODE_A", name="Node A", coords=Coordinates(lat=12.92, lon=80.10), type="station", time_multiplier={}),
        Node(id="NODE_B", name="Node B", coords=Coordinates(lat=12.93, lon=80.10), type="market", time_multiplier={}),
        Node(id="NODE_DSP", name="Disposal", coords=Coordinates(lat=12.91, lon=80.10), type="disposal", time_multiplier={})
    ]
    
    # Create test bins - 3 critical bins (>85%)
    bins = [
        WasteBin(id="BIN_01", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10),
                 fill_level=90.0, base_fill_rate=0.1, current_fill_rate=0.1),
        WasteBin(id="BIN_02", node_id="NODE_B", coords=Coordinates(lat=12.93, lon=80.10),
                 fill_level=88.0, base_fill_rate=0.1, current_fill_rate=0.1),
        WasteBin(id="BIN_03", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10),
                 fill_level=86.0, base_fill_rate=0.1, current_fill_rate=0.1),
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
    
    # Run simulation tick (should trigger dispatch)
    updated_state = run_simulation_tick(state, delta_time=5.0)
    
    # Verify truck was dispatched
    truck = updated_state.vehicles[0]
    assert truck.status == "en_route", "Truck should be dispatched when 3+ bins critical"
    assert len(truck.route) > 1, "Truck should have a route"
    assert truck.route[-1] == "NODE_DSP", "Route should end at disposal point"
    assert truck.target_bins is not None, "Truck should have target bins"
    
    # Verify simulation state was updated correctly
    assert updated_state.tick == 1, "Tick counter should increment"
    assert updated_state.timestamp > state.timestamp, "Timestamp should advance"


def test_no_dispatch_when_bins_below_critical():
    """Test that dispatch is NOT triggered when bins are below critical threshold."""
    # Create test nodes
    nodes = [
        Node(id="NODE_A", name="Node A", coords=Coordinates(lat=12.92, lon=80.10), type="station", time_multiplier={}),
    ]
    
    # Create test bins - below critical threshold
    bins = [
        WasteBin(id="BIN_01", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10),
                 fill_level=70.0, base_fill_rate=0.1, current_fill_rate=0.1),
        WasteBin(id="BIN_02", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10),
                 fill_level=75.0, base_fill_rate=0.1, current_fill_rate=0.1),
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
    
    # Run simulation tick
    updated_state = run_simulation_tick(state, delta_time=5.0)
    
    # Verify truck was NOT dispatched
    truck = updated_state.vehicles[0]
    assert truck.status == "idle", "Truck should remain idle when bins below critical"
    assert len(truck.route) == 0, "Truck should not have a route"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
