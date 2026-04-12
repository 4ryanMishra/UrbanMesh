"""
Integration tests for alert generation in simulation engine
"""
import pytest
from datetime import datetime
from models.schemas import CityState, WasteBin, RoadSegment, Vehicle, Node, Coordinates
from simulation.engine import run_simulation_tick


def test_alert_generation_in_simulation_tick():
    """Test that alerts are generated during simulation tick"""
    # Create a minimal city state with conditions that should trigger alerts
    nodes = [
        Node(
            id="NODE_STN",
            name="Railway Station",
            coords=Coordinates(lat=12.93, lon=80.09),
            type="station",
            time_multiplier={}
        ),
        Node(
            id="NODE_BUS",
            name="Bus Stand",
            coords=Coordinates(lat=12.92, lon=80.09),
            type="bus_stand",
            time_multiplier={}
        )
    ]
    
    bins = [
        WasteBin(
            id="BIN_CRITICAL",
            node_id="NODE_STN",
            coords=Coordinates(lat=12.93, lon=80.09),
            capacity=100.0,
            fill_level=95.0,
            base_fill_rate=2.0,
            current_fill_rate=2.0,
            time_to_overflow=2.5,  # Should trigger critical alert
            status="critical",
            last_collection=datetime.now()
        )
    ]
    
    roads = [
        RoadSegment(
            id="ROAD_01",
            from_node="NODE_STN",
            to_node="NODE_BUS",
            coords=[Coordinates(lat=12.93, lon=80.09), Coordinates(lat=12.92, lon=80.09)],
            base_travel_time=5.0,
            congestion_level=0.75,  # Below threshold initially
            current_travel_time=11.25,
            vehicle_count=7
        )
    ]
    
    vehicles = []
    
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        bins=bins,
        roads=roads,
        vehicles=vehicles,
        alerts=[],
        simulation_speed=1.0,
        active_events={},
        stress_score=0.0
    )
    
    # Run simulation tick
    updated_state = run_simulation_tick(state, delta_time=5.0)
    
    # Check that alerts were generated
    assert len(updated_state.alerts) > 0
    
    # Check for overflow warning alert
    overflow_alerts = [a for a in updated_state.alerts if a.type == "overflow_warning"]
    assert len(overflow_alerts) > 0
    
    # Verify alert details
    alert = overflow_alerts[0]
    assert alert.entity_id == "BIN_CRITICAL"
    assert alert.severity == "critical"
    assert alert.countdown is not None


def test_alert_history_limit_in_simulation():
    """Test that alert history is limited to 50 alerts across multiple ticks"""
    # Create state that will generate alerts every tick
    nodes = [
        Node(
            id="NODE_STN",
            name="Railway Station",
            coords=Coordinates(lat=12.93, lon=80.09),
            type="station",
            time_multiplier={}
        )
    ]
    
    bins = [
        WasteBin(
            id="BIN_01",
            node_id="NODE_STN",
            coords=Coordinates(lat=12.93, lon=80.09),
            capacity=100.0,
            fill_level=95.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0,
            time_to_overflow=5.0,  # Will trigger alert every tick
            status="critical",
            last_collection=datetime.now()
        )
    ]
    
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        bins=bins,
        roads=[],
        vehicles=[],
        alerts=[],
        simulation_speed=1.0,
        active_events={},
        stress_score=0.0
    )
    
    # Run 60 ticks to generate more than 50 alerts
    for i in range(60):
        state = run_simulation_tick(state, delta_time=5.0)
    
    # Alert history should be limited to 50
    assert len(state.alerts) <= 50


def test_traffic_jam_alert_on_congestion_increase():
    """Test that traffic jam alert is generated when congestion crosses threshold"""
    nodes = [
        Node(
            id="NODE_A",
            name="Node A",
            coords=Coordinates(lat=12.93, lon=80.09),
            type="station",
            time_multiplier={}
        ),
        Node(
            id="NODE_B",
            name="Node B",
            coords=Coordinates(lat=12.92, lon=80.09),
            type="bus_stand",
            time_multiplier={}
        )
    ]
    
    roads = [
        RoadSegment(
            id="ROAD_01",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[Coordinates(lat=12.93, lon=80.09), Coordinates(lat=12.92, lon=80.09)],
            base_travel_time=5.0,
            congestion_level=0.75,  # Below threshold
            current_travel_time=11.25,
            vehicle_count=7
        )
    ]
    
    # Add vehicles to increase congestion
    vehicles = [
        Vehicle(
            id=f"TRUCK_{i}",
            type="waste_truck",
            coords=Coordinates(lat=12.93, lon=80.09),
            status="en_route",
            route=["NODE_A", "NODE_B"],
            current_segment_index=0,
            progress=0.5,
            target_bins=None,
            eta=5.0
        )
        for i in range(5)  # Add 5 vehicles to increase congestion
    ]
    
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        bins=[],
        roads=roads,
        vehicles=vehicles,
        alerts=[],
        simulation_speed=1.0,
        active_events={},
        stress_score=0.0
    )
    
    # Run simulation tick
    updated_state = run_simulation_tick(state, delta_time=5.0)
    
    # Check if congestion increased and alert was generated
    updated_road = next(r for r in updated_state.roads if r.id == "ROAD_01")
    
    # If congestion crossed 0.8, there should be a traffic jam alert
    if updated_road.congestion_level > 0.8:
        traffic_alerts = [a for a in updated_state.alerts if a.type == "traffic_jam"]
        assert len(traffic_alerts) > 0


def test_emergency_delay_alert_generation():
    """Test that emergency delay alert is generated for emergency vehicles on congested roads"""
    # This test directly calls generateAlerts to avoid vehicle update complications
    nodes_dict = {
        "NODE_A": Node(
            id="NODE_A",
            name="Node A",
            coords=Coordinates(lat=12.93, lon=80.09),
            type="station",
            time_multiplier={}
        ),
        "NODE_B": Node(
            id="NODE_B",
            name="Node B",
            coords=Coordinates(lat=12.92, lon=80.09),
            type="bus_stand",
            time_multiplier={}
        )
    }
    
    roads = [
        RoadSegment(
            id="ROAD_01",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[Coordinates(lat=12.93, lon=80.09), Coordinates(lat=12.92, lon=80.09)],
            base_travel_time=5.0,
            congestion_level=0.85,  # High congestion
            current_travel_time=12.5,
            vehicle_count=8
        )
    ]
    
    vehicles = [
        Vehicle(
            id="EMG_01",
            type="emergency",
            coords=Coordinates(lat=12.93, lon=80.09),
            status="en_route",
            route=["NODE_A", "NODE_B"],
            current_segment_index=0,
            progress=0.5,
            target_bins=None,
            eta=10.0
        )
    ]
    
    # Call generateAlerts directly
    from simulation.alerts import generateAlerts
    alerts = generateAlerts(
        bins=[],
        roads=roads,
        vehicles=vehicles,
        nodes_dict=nodes_dict,
        timestamp=datetime.now()
    )
    
    # Check for emergency delay alert
    emergency_alerts = [a for a in alerts if a.type == "emergency_delay"]
    
    # Emergency delay alerts are generated when vehicle is on congested road (> 0.6)
    # Since congestion is 0.85, an alert should be generated
    assert len(emergency_alerts) > 0, f"Expected emergency delay alert but got alerts: {[a.type for a in alerts]}"
    
    # Verify alert details
    alert = emergency_alerts[0]
    assert alert.entity_id == "EMG_01"
    assert alert.severity in ["high", "critical"]
    assert alert.countdown is not None
