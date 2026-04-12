"""
Property-based tests for simulation time monotonicity using Hypothesis.

**Validates: Requirements 24.4, 24.5**
"""
import pytest
from hypothesis import given, strategies as st
from datetime import datetime

from models.schemas import CityState, Node, WasteBin, Coordinates
from simulation.engine import run_simulation_tick


class TestSimulationTimeMonotonicity:
    """Property 8: Simulation Time Monotonicity - Validates: Requirements 24.4, 24.5"""
    
    @given(
        initial_tick=st.integers(min_value=0, max_value=1000),
        delta_time=st.floats(min_value=0.1, max_value=60.0)
    )
    def test_timestamp_always_increases(self, initial_tick, delta_time):
        """Property: Timestamp must always increase after a simulation tick"""
        state = CityState(
            timestamp=datetime.now(),
            tick=initial_tick,
            nodes=[Node(id="NODE_A", name="Node A", coords=Coordinates(lat=12.92, lon=80.10), type="station", time_multiplier={})],
            bins=[WasteBin(id="BIN_A", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10), fill_level=50.0, base_fill_rate=1.0, current_fill_rate=1.0, status="normal")],
            roads=[], vehicles=[], alerts=[], simulation_speed=1.0, active_events={}, stress_score=0.0
        )
        initial_timestamp = state.timestamp
        updated_state = run_simulation_tick(state, delta_time)
        assert updated_state.timestamp > initial_timestamp
        time_diff = (updated_state.timestamp - initial_timestamp).total_seconds()
        assert abs(time_diff - delta_time) < 0.001
    
    @given(
        initial_tick=st.integers(min_value=0, max_value=1000),
        delta_time=st.floats(min_value=0.1, max_value=60.0)
    )
    def test_tick_counter_increments_by_one(self, initial_tick, delta_time):
        """Property: Tick counter must increment by exactly 1"""
        state = CityState(
            timestamp=datetime.now(),
            tick=initial_tick,
            nodes=[Node(id="NODE_A", name="Node A", coords=Coordinates(lat=12.92, lon=80.10), type="station", time_multiplier={})],
            bins=[WasteBin(id="BIN_A", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10), fill_level=50.0, base_fill_rate=1.0, current_fill_rate=1.0, status="normal")],
            roads=[], vehicles=[], alerts=[], simulation_speed=1.0, active_events={}, stress_score=0.0
        )
        updated_state = run_simulation_tick(state, delta_time)
        assert updated_state.tick == initial_tick + 1
    
    @given(
        initial_tick=st.integers(min_value=0, max_value=100),
        delta_time=st.floats(min_value=0.1, max_value=10.0),
        num_ticks=st.integers(min_value=2, max_value=5)
    )
    def test_multiple_ticks_maintain_monotonicity(self, initial_tick, delta_time, num_ticks):
        """Property: Multiple consecutive ticks maintain monotonic time progression"""
        state = CityState(
            timestamp=datetime.now(),
            tick=initial_tick,
            nodes=[Node(id="NODE_A", name="Node A", coords=Coordinates(lat=12.92, lon=80.10), type="station", time_multiplier={})],
            bins=[WasteBin(id="BIN_A", node_id="NODE_A", coords=Coordinates(lat=12.92, lon=80.10), fill_level=50.0, base_fill_rate=1.0, current_fill_rate=1.0, status="normal")],
            roads=[], vehicles=[], alerts=[], simulation_speed=1.0, active_events={}, stress_score=0.0
        )
        current_state = state
        previous_timestamp = current_state.timestamp
        previous_tick = current_state.tick
        for i in range(num_ticks):
            current_state = run_simulation_tick(current_state, delta_time)
            assert current_state.timestamp > previous_timestamp
            assert current_state.tick == previous_tick + 1
            previous_timestamp = current_state.timestamp
            previous_tick = current_state.tick
        assert current_state.tick == state.tick + num_ticks
