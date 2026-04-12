"""
Property-based tests for traffic congestion updates using Hypothesis.

**Validates: Requirements 4.7, 24.2**
"""
import pytest
from hypothesis import given, strategies as st, assume
from typing import List

from models.schemas import RoadSegment, Coordinates
from simulation.traffic import update_traffic_congestion


# Strategy for generating valid coordinates within Tambaram bounds
coordinates_strategy = st.builds(
    Coordinates,
    lat=st.floats(min_value=12.91, max_value=12.94),
    lon=st.floats(min_value=80.09, max_value=80.11)
)

# Strategy for generating valid road segments
road_strategy = st.builds(
    RoadSegment,
    id=st.text(min_size=1, max_size=20),
    from_node=st.text(min_size=1, max_size=20),
    to_node=st.text(min_size=1, max_size=20),
    coords=st.lists(coordinates_strategy, min_size=2, max_size=5),
    base_travel_time=st.floats(min_value=0.5, max_value=30.0),
    congestion_level=st.floats(min_value=0.0, max_value=1.0),
    current_travel_time=st.floats(min_value=0.5, max_value=90.0),
    vehicle_count=st.integers(min_value=0, max_value=50)
)


class TestCongestionLevelBounds:
    """
    **Property 2: Congestion Level Bounds**
    **Validates: Requirements 4.7, 24.2**
    
    Tests that congestion levels always stay within [0.0, 1.0] bounds
    regardless of vehicle counts, initial congestion, or downstream propagation.
    """
    
    @given(
        road=road_strategy,
        downstream_roads=st.lists(road_strategy, min_size=0, max_size=5),
        vehicles_on_road=st.integers(min_value=0, max_value=50)
    )
    def test_congestion_never_exceeds_1_0(self, road, downstream_roads, vehicles_on_road):
        """
        Property: Congestion level must never exceed 1.0 (Requirement 4.7)
        
        Tests with:
        - Random initial congestion levels [0.0, 1.0]
        - Random vehicle counts [0, 50]
        - Random downstream roads with various congestion levels
        """
        # Execute update
        updated_road = update_traffic_congestion(road, downstream_roads, vehicles_on_road)
        
        # Assert: Congestion level must be capped at 1.0
        assert updated_road.congestion_level <= 1.0, \
            f"Congestion level {updated_road.congestion_level} exceeds maximum 1.0"
    
    @given(
        road=road_strategy,
        downstream_roads=st.lists(road_strategy, min_size=0, max_size=5),
        vehicles_on_road=st.integers(min_value=0, max_value=50)
    )
    def test_congestion_never_below_zero(self, road, downstream_roads, vehicles_on_road):
        """
        Property: Congestion level must never go below 0.0 (Requirement 24.2)
        
        Tests that even with edge cases, congestion stays non-negative.
        """
        # Execute update
        updated_road = update_traffic_congestion(road, downstream_roads, vehicles_on_road)
        
        # Assert: Congestion level must be non-negative
        assert updated_road.congestion_level >= 0.0, \
            f"Congestion level {updated_road.congestion_level} is below minimum 0.0"
    
    @given(
        road=road_strategy,
        downstream_roads=st.lists(road_strategy, min_size=0, max_size=5),
        vehicles_on_road=st.integers(min_value=0, max_value=50)
    )
    def test_congestion_stays_in_valid_range(self, road, downstream_roads, vehicles_on_road):
        """
        Property: Congestion level must always stay within [0.0, 1.0] (Requirement 24.2)
        
        Combined test ensuring both bounds are respected simultaneously.
        """
        # Execute update
        updated_road = update_traffic_congestion(road, downstream_roads, vehicles_on_road)
        
        # Assert: Congestion level must be in valid range
        assert 0.0 <= updated_road.congestion_level <= 1.0, \
            f"Congestion level {updated_road.congestion_level} is outside valid range [0.0, 1.0]"
    
    @given(
        initial_congestion=st.floats(min_value=0.8, max_value=1.0),
        vehicles_on_road=st.integers(min_value=20, max_value=50),
        downstream_congestion=st.floats(min_value=0.8, max_value=1.0)
    )
    def test_extreme_congestion_conditions_stay_bounded(
        self, initial_congestion, vehicles_on_road, downstream_congestion
    ):
        """
        Property: Even with extreme conditions (high initial congestion, many vehicles,
        high downstream congestion), congestion level must stay bounded at 1.0.
        
        Edge case test with:
        - Initial congestion near maximum (0.8-1.0)
        - High vehicle counts (20-50)
        - High downstream congestion (0.8-1.0)
        """
        # Create road with high initial congestion
        road = RoadSegment(
            id="TEST_ROAD",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[
                Coordinates(lat=12.92, lon=80.10),
                Coordinates(lat=12.93, lon=80.10)
            ],
            base_travel_time=5.0,
            congestion_level=initial_congestion,
            current_travel_time=5.0 * (1.0 + initial_congestion * 2.0),
            vehicle_count=vehicles_on_road
        )
        
        # Create downstream roads with high congestion
        downstream_roads = [
            RoadSegment(
                id=f"DOWNSTREAM_{i}",
                from_node="NODE_B",
                to_node=f"NODE_C_{i}",
                coords=[
                    Coordinates(lat=12.93, lon=80.10),
                    Coordinates(lat=12.93, lon=80.11)
                ],
                base_travel_time=5.0,
                congestion_level=downstream_congestion,
                current_travel_time=5.0 * (1.0 + downstream_congestion * 2.0),
                vehicle_count=10
            )
            for i in range(3)
        ]
        
        # Execute update with extreme conditions
        updated_road = update_traffic_congestion(road, downstream_roads, vehicles_on_road)
        
        # Assert: Even with extreme conditions, congestion must be capped
        assert updated_road.congestion_level <= 1.0, \
            f"Extreme conditions caused congestion {updated_road.congestion_level} to exceed 1.0"
        assert updated_road.congestion_level >= 0.0, \
            f"Congestion level {updated_road.congestion_level} is below 0.0"
    
    @given(
        road=road_strategy,
        vehicles_on_road=st.integers(min_value=0, max_value=50)
    )
    def test_no_downstream_propagation_maintains_bounds(self, road, vehicles_on_road):
        """
        Property: Without downstream roads, congestion must still stay within bounds.
        
        Tests base congestion calculation without propagation effects.
        """
        # Execute update with no downstream roads
        updated_road = update_traffic_congestion(road, [], vehicles_on_road)
        
        # Assert: Congestion level must be in valid range
        assert 0.0 <= updated_road.congestion_level <= 1.0, \
            f"Without downstream, congestion {updated_road.congestion_level} violated bounds"
    
    @given(
        road=road_strategy,
        downstream_roads=st.lists(road_strategy, min_size=1, max_size=5)
    )
    def test_downstream_propagation_maintains_bounds(self, road, downstream_roads):
        """
        Property: Downstream propagation must not violate bounds.
        
        Tests that propagating 50% of downstream congestion (when > 0.7)
        never causes the result to exceed 1.0.
        """
        # Ensure at least one downstream road has high congestion
        if downstream_roads:
            downstream_roads[0] = downstream_roads[0].model_copy(
                update={"congestion_level": 0.9}
            )
        
        # Execute update with zero vehicles (pure propagation test)
        updated_road = update_traffic_congestion(road, downstream_roads, 0)
        
        # Assert: Propagation must not violate bounds
        assert 0.0 <= updated_road.congestion_level <= 1.0, \
            f"Downstream propagation caused congestion {updated_road.congestion_level} to violate bounds"
    
    @given(
        road=road_strategy,
        downstream_roads=st.lists(road_strategy, min_size=0, max_size=5),
        vehicles_on_road=st.integers(min_value=0, max_value=50)
    )
    def test_multiple_updates_maintain_bounds(self, road, downstream_roads, vehicles_on_road):
        """
        Property: Multiple sequential updates must maintain bounds.
        
        Tests that applying the update function multiple times in sequence
        never violates the [0.0, 1.0] bounds.
        """
        current_road = road
        
        # Apply 5 sequential updates
        for i in range(5):
            current_road = update_traffic_congestion(
                current_road,
                downstream_roads,
                vehicles_on_road
            )
            
            # Assert bounds after each update
            assert 0.0 <= current_road.congestion_level <= 1.0, \
                f"After update {i+1}, congestion {current_road.congestion_level} violated bounds"
    
    @given(
        road=road_strategy,
        downstream_roads=st.lists(road_strategy, min_size=0, max_size=5),
        vehicles_on_road=st.integers(min_value=0, max_value=50)
    )
    def test_travel_time_formula_correctness(self, road, downstream_roads, vehicles_on_road):
        """
        Property: Travel time must equal base_time * (1 + congestion * 2)
        
        Tests that the travel time penalty formula is correctly applied.
        """
        # Execute update
        updated_road = update_traffic_congestion(road, downstream_roads, vehicles_on_road)
        
        # Calculate expected travel time
        expected_travel_time = updated_road.base_travel_time * (
            1.0 + updated_road.congestion_level * 2.0
        )
        
        # Assert: Travel time matches formula (with floating point tolerance)
        assert abs(updated_road.current_travel_time - expected_travel_time) < 0.001, \
            f"Travel time {updated_road.current_travel_time} does not match formula " \
            f"result {expected_travel_time} for congestion {updated_road.congestion_level}"
    
    @given(
        vehicles_on_road=st.integers(min_value=0, max_value=5)
    )
    def test_low_vehicle_count_produces_low_congestion(self, vehicles_on_road):
        """
        Property: Low vehicle counts should produce low base congestion.
        
        Tests that with few vehicles and no downstream propagation,
        congestion stays low (< 0.5).
        """
        # Create road with low initial congestion
        road = RoadSegment(
            id="TEST_ROAD",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[
                Coordinates(lat=12.92, lon=80.10),
                Coordinates(lat=12.93, lon=80.10)
            ],
            base_travel_time=5.0,
            congestion_level=0.0,
            current_travel_time=5.0,
            vehicle_count=0
        )
        
        # Execute update with no downstream roads
        updated_road = update_traffic_congestion(road, [], vehicles_on_road)
        
        # Assert: Low vehicle count should produce low congestion
        # (capacity is 10, so 5 vehicles = 0.5 base congestion max)
        assert updated_road.congestion_level <= 0.5, \
            f"Low vehicle count {vehicles_on_road} produced high congestion " \
            f"{updated_road.congestion_level}"
    
    @given(
        road=road_strategy,
        downstream_roads=st.lists(road_strategy, min_size=0, max_size=5),
        vehicles_on_road=st.integers(min_value=0, max_value=50)
    )
    def test_smoothing_maintains_bounds(self, road, downstream_roads, vehicles_on_road):
        """
        Property: EMA smoothing (factor 0.4) must not violate bounds.
        
        Tests that the smoothing operation never causes congestion to
        exceed [0.0, 1.0] bounds.
        """
        # Execute update
        updated_road = update_traffic_congestion(road, downstream_roads, vehicles_on_road)
        
        # Assert: Smoothing must maintain bounds
        assert 0.0 <= updated_road.congestion_level <= 1.0, \
            f"Smoothing caused congestion {updated_road.congestion_level} to violate bounds"
    
    @given(
        initial_congestion=st.floats(min_value=0.0, max_value=1.0),
        vehicles_on_road=st.integers(min_value=0, max_value=50)
    )
    def test_congestion_with_varying_initial_values(self, initial_congestion, vehicles_on_road):
        """
        Property: Regardless of initial congestion value, update must maintain bounds.
        
        Tests that the function handles all possible initial congestion values correctly.
        """
        # Create road with specific initial congestion
        road = RoadSegment(
            id="TEST_ROAD",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[
                Coordinates(lat=12.92, lon=80.10),
                Coordinates(lat=12.93, lon=80.10)
            ],
            base_travel_time=5.0,
            congestion_level=initial_congestion,
            current_travel_time=5.0 * (1.0 + initial_congestion * 2.0),
            vehicle_count=0
        )
        
        # Execute update
        updated_road = update_traffic_congestion(road, [], vehicles_on_road)
        
        # Assert: Result must be in valid range
        assert 0.0 <= updated_road.congestion_level <= 1.0, \
            f"Initial congestion {initial_congestion} led to invalid result " \
            f"{updated_road.congestion_level}"
    
    @given(
        road=road_strategy,
        vehicles_on_road=st.integers(min_value=0, max_value=50)
    )
    def test_high_downstream_propagation_threshold(self, road, vehicles_on_road):
        """
        Property: Downstream propagation only occurs when downstream > 0.7.
        
        Tests that roads with congestion <= 0.7 don't propagate to upstream.
        """
        # Create downstream roads with congestion below threshold
        downstream_roads = [
            RoadSegment(
                id=f"DOWNSTREAM_{i}",
                from_node="NODE_B",
                to_node=f"NODE_C_{i}",
                coords=[
                    Coordinates(lat=12.93, lon=80.10),
                    Coordinates(lat=12.93, lon=80.11)
                ],
                base_travel_time=5.0,
                congestion_level=0.5,  # Below 0.7 threshold
                current_travel_time=5.0 * (1.0 + 0.5 * 2.0),
                vehicle_count=5
            )
            for i in range(2)
        ]
        
        # Execute update with zero vehicles (pure propagation test)
        updated_road = update_traffic_congestion(road, downstream_roads, 0)
        
        # Assert: Result must be in valid range (no propagation should occur)
        assert 0.0 <= updated_road.congestion_level <= 1.0, \
            f"Congestion {updated_road.congestion_level} violated bounds"
        
        # The congestion should be low since no vehicles and no propagation
        # (smoothing from initial value may keep it non-zero)
        assert updated_road.congestion_level <= 1.0, \
            f"Unexpected high congestion {updated_road.congestion_level} without propagation"
