"""
Integration tests for stress score API endpoint
"""
import pytest
from models.schemas import CityState
from data.city_graph import NODES, ROADS, VEHICLES
from datetime import datetime


def create_test_state() -> CityState:
    """Create a test city state"""
    return CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=list(NODES.values()),
        bins=list(BINS.values()),
        roads=list(ROADS.values()),
        vehicles=list(VEHICLES.values()),
        alerts=[],
        simulation_speed=1.0,
        active_events={},
        stress_score=0.0
    )


def test_stress_score_updates_in_state():
    """Test that stress score is calculated and stored in state"""
    from simulation.engine import run_simulation_tick
    
    # Create initial state
    state = create_test_state()
    
    # Run simulation tick
    updated_state = run_simulation_tick(state, 5.0)
    
    # Verify stress score is calculated
    assert hasattr(updated_state, 'stress_score')
    assert 0.0 <= updated_state.stress_score <= 100.0


def test_stress_score_changes_with_conditions():
    """Test that stress score changes based on city conditions"""
    from simulation.engine import run_simulation_tick
    
    # Create state with low stress
    state_low = create_test_state()
    # Set all bins to low fill
    for bin in state_low.bins:
        bin.fill_level = 10.0
        bin.status = "normal"
    # Set all roads to low congestion
    for road in state_low.roads:
        road.congestion_level = 0.1
    
    # Run tick
    updated_low = run_simulation_tick(state_low, 5.0)
    
    # Create state with high stress
    state_high = create_test_state()
    # Set all bins to high fill
    for bin in state_high.bins:
        bin.fill_level = 95.0
        bin.status = "critical"
        bin.time_to_overflow = 5.0
    # Set all roads to high congestion
    for road in state_high.roads:
        road.congestion_level = 0.9
    
    # Run tick
    updated_high = run_simulation_tick(state_high, 5.0)
    
    # High stress should be greater than low stress
    assert updated_high.stress_score > updated_low.stress_score


def test_stress_score_included_in_state_dict():
    """Test that stress score is included when state is serialized"""
    state = create_test_state()
    state.stress_score = 42.5
    
    # Serialize to dict
    state_dict = state.model_dump()
    
    # Verify stress_score is in dict
    assert "stress_score" in state_dict
    assert state_dict["stress_score"] == 42.5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
