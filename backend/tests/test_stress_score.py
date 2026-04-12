"""
Tests for stress score calculation
"""
import pytest
from models.schemas import CityState, WasteBin, RoadSegment, Vehicle, Node, Coordinates
from simulation.stress import calc_stress_score, _calc_waste_pressure, _calc_traffic_pressure, _calc_emergency_risk
from datetime import datetime


def create_test_node(node_id: str) -> Node:
    """Helper to create a test node"""
    return Node(
        id=node_id,
        name=f"Test {node_id}",
        coords=Coordinates(lat=12.92, lon=80.10),
        type="residential",
        time_multiplier={}
    )


def create_test_bin(bin_id: str, fill_level: float, status: str = "normal", time_to_overflow: float = None) -> WasteBin:
    """Helper to create a test bin"""
    return WasteBin(
        id=bin_id,
        node_id="NODE_TEST",
        coords=Coordinates(lat=12.92, lon=80.10),
        capacity=100.0,
        fill_level=fill_level,
        base_fill_rate=1.0,
        current_fill_rate=1.0,
        time_to_overflow=time_to_overflow,
        status=status,
        last_collection=datetime.now()
    )


def create_test_road(road_id: str, congestion: float) -> RoadSegment:
    """Helper to create a test road"""
    return RoadSegment(
        id=road_id,
        from_node="NODE_A",
        to_node="NODE_B",
        coords=[Coordinates(lat=12.92, lon=80.10), Coordinates(lat=12.93, lon=80.11)],
        base_travel_time=5.0,
        congestion_level=congestion,
        current_travel_time=5.0 * (1 + congestion * 2),
        vehicle_count=0
    )


def create_test_vehicle(vehicle_id: str, vehicle_type: str = "waste_truck") -> Vehicle:
    """Helper to create a test vehicle"""
    return Vehicle(
        id=vehicle_id,
        type=vehicle_type,
        coords=Coordinates(lat=12.92, lon=80.10),
        status="idle",
        route=[],
        current_segment_index=0,
        progress=0.0,
        target_bins=None,
        eta=None
    )


class TestStressScoreBounds:
    """Test that stress score stays within valid bounds"""
    
    def test_stress_score_never_exceeds_100(self):
        """Stress score should never exceed 100.0"""
        # Create worst-case scenario
        bins = [create_test_bin(f"BIN_{i}", 100.0, "overflow", 0.0) for i in range(10)]
        roads = [create_test_road(f"ROAD_{i}", 1.0) for i in range(10)]
        vehicles = [create_test_vehicle(f"VEH_{i}", "emergency") for i in range(5)]
        nodes = [create_test_node(f"NODE_{i}") for i in range(5)]
        
        state = CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=nodes,
            bins=bins,
            roads=roads,
            vehicles=vehicles,
            alerts=[],
            simulation_speed=1.0,
            active_events={"event1": {}, "event2": {}, "event3": {}},  # 3 events
            stress_score=0.0
        )
        
        score = calc_stress_score(state)
        assert score <= 100.0, f"Stress score {score} exceeds maximum 100.0"
    
    def test_stress_score_never_below_zero(self):
        """Stress score should never be negative"""
        # Create best-case scenario
        bins = [create_test_bin(f"BIN_{i}", 0.0, "normal", None) for i in range(10)]
        roads = [create_test_road(f"ROAD_{i}", 0.0) for i in range(10)]
        vehicles = [create_test_vehicle(f"VEH_{i}") for i in range(2)]
        nodes = [create_test_node(f"NODE_{i}") for i in range(5)]
        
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
        
        score = calc_stress_score(state)
        assert score >= 0.0, f"Stress score {score} is negative"
    
    def test_stress_score_in_valid_range(self):
        """Stress score should always be in [0.0, 100.0]"""
        # Create moderate scenario
        bins = [
            create_test_bin("BIN_1", 50.0, "normal", None),
            create_test_bin("BIN_2", 75.0, "warning", 20.0),
            create_test_bin("BIN_3", 90.0, "critical", 10.0)
        ]
        roads = [
            create_test_road("ROAD_1", 0.3),
            create_test_road("ROAD_2", 0.6),
            create_test_road("ROAD_3", 0.9)
        ]
        vehicles = [create_test_vehicle("VEH_1")]
        nodes = [create_test_node("NODE_1")]
        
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
        
        score = calc_stress_score(state)
        assert 0.0 <= score <= 100.0, f"Stress score {score} out of valid range [0.0, 100.0]"


class TestStressScoreComponents:
    """Test individual stress score components"""
    
    def test_waste_pressure_increases_with_fill_level(self):
        """Waste pressure should increase as bins fill up"""
        # Low fill scenario
        bins_low = [create_test_bin(f"BIN_{i}", 20.0, "normal", None) for i in range(5)]
        state_low = CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=[create_test_node("NODE_1")],
            bins=bins_low,
            roads=[create_test_road("ROAD_1", 0.0)],
            vehicles=[],
            alerts=[],
            simulation_speed=1.0,
            active_events={},
            stress_score=0.0
        )
        
        # High fill scenario
        bins_high = [create_test_bin(f"BIN_{i}", 90.0, "critical", 10.0) for i in range(5)]
        state_high = CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=[create_test_node("NODE_1")],
            bins=bins_high,
            roads=[create_test_road("ROAD_1", 0.0)],
            vehicles=[],
            alerts=[],
            simulation_speed=1.0,
            active_events={},
            stress_score=0.0
        )
        
        pressure_low = _calc_waste_pressure(state_low)
        pressure_high = _calc_waste_pressure(state_high)
        
        assert pressure_high > pressure_low, "Waste pressure should increase with fill level"
    
    def test_traffic_pressure_increases_with_congestion(self):
        """Traffic pressure should increase as roads get congested"""
        # Low congestion scenario
        roads_low = [create_test_road(f"ROAD_{i}", 0.1) for i in range(5)]
        state_low = CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=[create_test_node("NODE_1")],
            bins=[create_test_bin("BIN_1", 50.0)],
            roads=roads_low,
            vehicles=[],
            alerts=[],
            simulation_speed=1.0,
            active_events={},
            stress_score=0.0
        )
        
        # High congestion scenario
        roads_high = [create_test_road(f"ROAD_{i}", 0.9) for i in range(5)]
        state_high = CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=[create_test_node("NODE_1")],
            bins=[create_test_bin("BIN_1", 50.0)],
            roads=roads_high,
            vehicles=[],
            alerts=[],
            simulation_speed=1.0,
            active_events={},
            stress_score=0.0
        )
        
        pressure_low = _calc_traffic_pressure(state_low)
        pressure_high = _calc_traffic_pressure(state_high)
        
        assert pressure_high > pressure_low, "Traffic pressure should increase with congestion"
    
    def test_event_boost_increases_stress(self):
        """Active events should increase stress score"""
        bins = [create_test_bin("BIN_1", 50.0)]
        roads = [create_test_road("ROAD_1", 0.5)]
        nodes = [create_test_node("NODE_1")]
        vehicles = []
        
        # No events
        state_no_events = CityState(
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
        
        # With events
        state_with_events = CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=nodes,
            bins=bins,
            roads=roads,
            vehicles=vehicles,
            alerts=[],
            simulation_speed=1.0,
            active_events={"event1": {}, "event2": {}},
            stress_score=0.0
        )
        
        score_no_events = calc_stress_score(state_no_events)
        score_with_events = calc_stress_score(state_with_events)
        
        assert score_with_events > score_no_events, "Events should increase stress score"
        # Each event adds 0.08 * 100 = 8 points
        expected_boost = 2 * 8.0
        assert abs((score_with_events - score_no_events) - expected_boost) < 1.0, \
            f"Event boost should be approximately {expected_boost}"


class TestStressScoreEdgeCases:
    """Test edge cases for stress score calculation"""
    
    def test_empty_bins_list(self):
        """Should handle empty bins list gracefully"""
        state = CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=[create_test_node("NODE_1")],
            bins=[],  # Empty
            roads=[create_test_road("ROAD_1", 0.5)],
            vehicles=[],
            alerts=[],
            simulation_speed=1.0,
            active_events={},
            stress_score=0.0
        )
        
        score = calc_stress_score(state)
        assert 0.0 <= score <= 100.0, "Should handle empty bins list"
    
    def test_empty_roads_list(self):
        """Should handle empty roads list gracefully"""
        state = CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=[create_test_node("NODE_1")],
            bins=[create_test_bin("BIN_1", 50.0)],
            roads=[],  # Empty
            vehicles=[],
            alerts=[],
            simulation_speed=1.0,
            active_events={},
            stress_score=0.0
        )
        
        score = calc_stress_score(state)
        assert 0.0 <= score <= 100.0, "Should handle empty roads list"
    
    def test_all_bins_at_capacity(self):
        """Should handle all bins at 100% fill"""
        bins = [create_test_bin(f"BIN_{i}", 100.0, "overflow", 0.0) for i in range(5)]
        state = CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=[create_test_node("NODE_1")],
            bins=bins,
            roads=[create_test_road("ROAD_1", 0.5)],
            vehicles=[],
            alerts=[],
            simulation_speed=1.0,
            active_events={},
            stress_score=0.0
        )
        
        score = calc_stress_score(state)
        assert score > 50.0, "All bins at capacity should produce high stress"
        assert score <= 100.0, "Should not exceed maximum"
    
    def test_all_roads_jammed(self):
        """Should handle all roads at maximum congestion"""
        roads = [create_test_road(f"ROAD_{i}", 1.0) for i in range(5)]
        state = CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=[create_test_node("NODE_1")],
            bins=[create_test_bin("BIN_1", 50.0)],
            roads=roads,
            vehicles=[],
            alerts=[],
            simulation_speed=1.0,
            active_events={},
            stress_score=0.0
        )
        
        score = calc_stress_score(state)
        assert score > 30.0, "All roads jammed should produce elevated stress"
        assert score <= 100.0, "Should not exceed maximum"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
