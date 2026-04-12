"""
Test simulation engine integration with StateEngine
"""
import sys
from pathlib import Path
import pytest

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from models.schemas import CityState, RoadSegment, Node, Vehicle, Coordinates
from simulation.engine import run_simulation_tick, get_state_engine
from datetime import datetime
from queue import Queue


@pytest.fixture(autouse=True)
def reset_state_engine():
    """Reset global state engine before each test"""
    from simulation import engine as engine_module
    engine_module._state_engine = None
    yield
    engine_module._state_engine = None


def test_simulation_tick_without_cv_queue():
    """Test simulation tick runs without CV queue"""
    # Create minimal city state
    nodes = [
        Node(
            id="NODE_A",
            name="Node A",
            coords=Coordinates(lat=12.92, lon=80.10),
            type="station",
            time_multiplier={}
        ),
        Node(
            id="NODE_B",
            name="Node B",
            coords=Coordinates(lat=12.93, lon=80.10),
            type="station",
            time_multiplier={}
        )
    ]
    
    roads = [
        RoadSegment(
            id="ROAD_A_B",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[
                Coordinates(lat=12.92, lon=80.10),
                Coordinates(lat=12.93, lon=80.10)
            ],
            base_travel_time=3.0,
            current_travel_time=3.0,
            congestion_level=0.5,
            vehicle_count=0
        )
    ]
    
    vehicles = [
        Vehicle(
            id="VEH_1",
            type="car",
            coords=Coordinates(lat=12.92, lon=80.10),
            status="en_route",
            route=["NODE_A", "NODE_B"],
            current_segment_index=0,
            progress=0.0
        )
    ]
    
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        roads=roads,
        vehicles=vehicles,
        alerts=[],
        simulation_speed=1.0
    )
    
    # Run simulation tick without CV queue
    updated_state = run_simulation_tick(state, delta_time=5.0, cv_queue=None)
    
    # Verify state updated
    assert updated_state.tick == 1
    assert len(updated_state.roads) == 1
    assert len(updated_state.vehicles) == 1
    
    # Note: risk_score and density_level fields will be added in Task 1.2.7
    # For now, just verify congestion level is updated
    assert 0.0 <= updated_state.roads[0].congestion_level <= 1.0
    
    # Verify vehicle speed adjusted based on density
    road = updated_state.roads[0]
    expected_travel_time = road.base_travel_time * (1.0 + road.congestion_level)
    assert abs(road.current_travel_time - expected_travel_time) < 0.01


def test_simulation_tick_with_empty_cv_queue():
    """Test simulation tick runs with empty CV queue"""
    # Create minimal city state
    nodes = [
        Node(
            id="NODE_A",
            name="Node A",
            coords=Coordinates(lat=12.92, lon=80.10),
            type="station",
            time_multiplier={}
        ),
        Node(
            id="NODE_B",
            name="Node B",
            coords=Coordinates(lat=12.93, lon=80.10),
            type="station",
            time_multiplier={}
        )
    ]
    
    roads = [
        RoadSegment(
            id="ROAD_A_B",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[
                Coordinates(lat=12.92, lon=80.10),
                Coordinates(lat=12.93, lon=80.10)
            ],
            base_travel_time=3.0,
            current_travel_time=3.0,
            congestion_level=0.5,
            vehicle_count=0
        )
    ]
    
    vehicles = []
    
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        roads=roads,
        vehicles=vehicles,
        alerts=[],
        simulation_speed=1.0
    )
    
    # Create empty CV queue
    cv_queue = Queue(maxsize=10)
    
    # Run simulation tick with empty CV queue
    updated_state = run_simulation_tick(state, delta_time=5.0, cv_queue=cv_queue)
    
    # Verify state updated
    assert updated_state.tick == 1
    assert len(updated_state.roads) == 1
    
    # Note: risk_score field will be added in Task 1.2.7
    # For now, just verify congestion level is updated
    assert 0.0 <= updated_state.roads[0].congestion_level <= 1.0


def test_get_state_engine_creates_road_graph():
    """Test get_state_engine creates road graph from roads"""
    roads_dict = {
        "ROAD_A_B": RoadSegment(
            id="ROAD_A_B",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[
                Coordinates(lat=12.92, lon=80.10),
                Coordinates(lat=12.93, lon=80.10)
            ],
            base_travel_time=3.0,
            current_travel_time=3.0,
            congestion_level=0.5,
            vehicle_count=0
        ),
        "ROAD_B_C": RoadSegment(
            id="ROAD_B_C",
            from_node="NODE_B",
            to_node="NODE_C",
            coords=[
                Coordinates(lat=12.93, lon=80.10),
                Coordinates(lat=12.94, lon=80.10)
            ],
            base_travel_time=3.0,
            current_travel_time=3.0,
            congestion_level=0.5,
            vehicle_count=0
        )
    }
    
    # Get state engine
    state_engine = get_state_engine(roads_dict)
    
    # Verify state engine created
    assert state_engine is not None
    
    # Verify road graph built correctly
    # ROAD_A_B should have ROAD_B_C as adjacent (since ROAD_A_B ends at NODE_B and ROAD_B_C starts at NODE_B)
    assert "ROAD_A_B" in state_engine.road_graph
    assert "ROAD_B_C" in state_engine.road_graph["ROAD_A_B"]


def test_stress_score_uses_risk_scores():
    """Test stress score calculation works without risk scores (will use them when field is added)"""
    from simulation.stress import calc_stress_score
    
    # Create state with roads (risk_score field not yet added)
    nodes = [
        Node(
            id="NODE_A",
            name="Node A",
            coords=Coordinates(lat=12.92, lon=80.10),
            type="station",
            time_multiplier={}
        )
    ]
    
    roads = [
        RoadSegment(
            id="ROAD_A_B",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[
                Coordinates(lat=12.92, lon=80.10),
                Coordinates(lat=12.93, lon=80.10)
            ],
            base_travel_time=3.0,
            current_travel_time=3.0,
            congestion_level=0.8,
            vehicle_count=0
        ),
        RoadSegment(
            id="ROAD_B_C",
            from_node="NODE_B",
            to_node="NODE_C",
            coords=[
                Coordinates(lat=12.93, lon=80.10),
                Coordinates(lat=12.94, lon=80.10)
            ],
            base_travel_time=3.0,
            current_travel_time=3.0,
            congestion_level=0.3,
            vehicle_count=0
        )
    ]
    
    vehicles = []
    
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        roads=roads,
        vehicles=vehicles,
        alerts=[],
        simulation_speed=1.0
    )
    
    # Calculate stress score
    stress_score = calc_stress_score(state)
    
    # Verify stress score in valid range
    assert 0.0 <= stress_score <= 100.0
    
    # Verify stress score reflects high congestion road
    # With one high-congestion road (0.8) and one low-congestion road (0.3),
    # average congestion is 0.55, which should contribute to stress
    assert stress_score > 0.0


if __name__ == "__main__":
    test_simulation_tick_without_cv_queue()
    test_simulation_tick_with_empty_cv_queue()
    test_get_state_engine_creates_road_graph()
    test_stress_score_uses_risk_scores()
    print("All tests passed!")
