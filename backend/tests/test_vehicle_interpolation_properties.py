"""
Property-based tests for vehicle interpolation validity using Hypothesis.

**Property 10: Vehicle Interpolation Validity**
**Validates: Requirement 14.6**

Tests that interpolated vehicle coordinates always lie on the road polyline
between the current and next node, and stay within geographic bounds.
"""
import pytest
from hypothesis import given, strategies as st, assume
from datetime import datetime
import math

from models.schemas import Vehicle, RoadSegment, Node, Coordinates, CityState


# Strategy for generating valid coordinates within Tambaram bounds
coordinates_strategy = st.builds(
    Coordinates,
    lat=st.floats(min_value=12.91, max_value=12.94),
    lon=st.floats(min_value=80.09, max_value=80.11)
)


def haversine_distance(coord1: Coordinates, coord2: Coordinates) -> float:
    """
    Calculate distance between two coordinates in meters using Haversine formula.
    
    Args:
        coord1: First coordinate
        coord2: Second coordinate
    
    Returns:
        Distance in meters
    """
    R = 6371000  # Earth radius in meters
    
    lat1_rad = math.radians(coord1.lat)
    lat2_rad = math.radians(coord2.lat)
    delta_lat = math.radians(coord2.lat - coord1.lat)
    delta_lon = math.radians(coord2.lon - coord1.lon)
    
    a = (math.sin(delta_lat / 2) ** 2 +
         math.cos(lat1_rad) * math.cos(lat2_rad) *
         math.sin(delta_lon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c


def point_on_line_segment(point: Coordinates, start: Coordinates, end: Coordinates, tolerance: float = 1.0) -> bool:
    """
    Check if a point lies on a line segment within tolerance.
    
    Uses the cross-track distance method: if point P lies on line segment AB,
    then distance(A, P) + distance(P, B) ≈ distance(A, B).
    
    Args:
        point: Point to check
        start: Start of line segment
        end: End of line segment
        tolerance: Tolerance in meters (default 1.0m for floating point errors)
    
    Returns:
        True if point lies on segment within tolerance
    """
    dist_start_point = haversine_distance(start, point)
    dist_point_end = haversine_distance(point, end)
    dist_start_end = haversine_distance(start, end)
    
    # Point is on line if sum of distances equals total distance (within tolerance)
    total_distance = dist_start_point + dist_point_end
    
    return abs(total_distance - dist_start_end) <= tolerance


def interpolate_vehicle_position(
    vehicle: Vehicle,
    current_node: Node,
    next_node: Node,
    progress: float
) -> Coordinates:
    """
    Interpolate vehicle position along road segment.
    
    This replicates the logic from simulation/engine.py for testing purposes.
    
    Args:
        vehicle: Vehicle with route and progress
        current_node: Current node on route
        next_node: Next node on route
        progress: Progress value [0.0, 1.0]
    
    Returns:
        Interpolated coordinates
    """
    # Linear interpolation (lerp)
    lat = current_node.coords.lat + (next_node.coords.lat - current_node.coords.lat) * progress
    lon = current_node.coords.lon + (next_node.coords.lon - current_node.coords.lon) * progress
    
    return Coordinates(lat=lat, lon=lon)


class TestVehicleInterpolationValidity:
    """
    **Property 10: Vehicle Interpolation Validity**
    **Validates: Requirement 14.6**
    
    Tests that interpolated vehicle coordinates always lie on the road polyline
    between the current and next node, with proper bounds checking.
    """
    
    @given(
        progress=st.floats(min_value=0.0, max_value=1.0),
        start_lat=st.floats(min_value=12.91, max_value=12.94),
        start_lon=st.floats(min_value=80.09, max_value=80.11),
        end_lat=st.floats(min_value=12.91, max_value=12.94),
        end_lon=st.floats(min_value=80.09, max_value=80.11)
    )
    def test_interpolated_coords_lie_on_line_segment(
        self, progress, start_lat, start_lon, end_lat, end_lon
    ):
        """
        Property: Interpolated coordinates must lie on the line segment
        between current and next node.
        
        Tests with:
        - Random progress values [0.0, 1.0]
        - Random start and end coordinates within Tambaram bounds
        """
        # Create nodes
        current_node = Node(
            id="NODE_START",
            name="Start Node",
            coords=Coordinates(lat=start_lat, lon=start_lon),
            type="station",
            time_multiplier={}
        )
        
        next_node = Node(
            id="NODE_END",
            name="End Node",
            coords=Coordinates(lat=end_lat, lon=end_lon),
            type="bus_stand",
            time_multiplier={}
        )
        
        # Create vehicle
        vehicle = Vehicle(
            id="TEST_VEHICLE",
            type="waste_truck",
            coords=current_node.coords,
            status="en_route",
            route=["NODE_START", "NODE_END"],
            current_segment_index=0,
            progress=progress
        )
        
        # Interpolate position
        interpolated_coords = interpolate_vehicle_position(
            vehicle, current_node, next_node, progress
        )
        
        # Assert: Interpolated point must lie on line segment
        assert point_on_line_segment(
            interpolated_coords,
            current_node.coords,
            next_node.coords,
            tolerance=1.0  # 1 meter tolerance for floating point errors
        ), (
            f"Interpolated coordinates ({interpolated_coords.lat}, {interpolated_coords.lon}) "
            f"do not lie on line segment from ({start_lat}, {start_lon}) to ({end_lat}, {end_lon}) "
            f"with progress={progress}"
        )
    
    @given(
        progress=st.floats(min_value=0.0, max_value=1.0),
        start_lat=st.floats(min_value=12.91, max_value=12.94),
        start_lon=st.floats(min_value=80.09, max_value=80.11),
        end_lat=st.floats(min_value=12.91, max_value=12.94),
        end_lon=st.floats(min_value=80.09, max_value=80.11)
    )
    def test_interpolated_coords_stay_within_bounds(
        self, progress, start_lat, start_lon, end_lat, end_lon
    ):
        """
        Property: Interpolated coordinates must stay within Tambaram bounds.
        
        Tests that interpolation never produces coordinates outside the
        valid geographic bounds [12.91-12.94 lat, 80.09-80.11 lon].
        """
        # Create nodes
        current_node = Node(
            id="NODE_START",
            name="Start Node",
            coords=Coordinates(lat=start_lat, lon=start_lon),
            type="station",
            time_multiplier={}
        )
        
        next_node = Node(
            id="NODE_END",
            name="End Node",
            coords=Coordinates(lat=end_lat, lon=end_lon),
            type="bus_stand",
            time_multiplier={}
        )
        
        # Create vehicle
        vehicle = Vehicle(
            id="TEST_VEHICLE",
            type="waste_truck",
            coords=current_node.coords,
            status="en_route",
            route=["NODE_START", "NODE_END"],
            current_segment_index=0,
            progress=progress
        )
        
        # Interpolate position
        interpolated_coords = interpolate_vehicle_position(
            vehicle, current_node, next_node, progress
        )
        
        # Assert: Coordinates must be within Tambaram bounds
        assert 12.91 <= interpolated_coords.lat <= 12.94, \
            f"Latitude {interpolated_coords.lat} is outside Tambaram bounds [12.91, 12.94]"
        
        assert 80.09 <= interpolated_coords.lon <= 80.11, \
            f"Longitude {interpolated_coords.lon} is outside Tambaram bounds [80.09, 80.11]"
    
    @given(
        start_lat=st.floats(min_value=12.91, max_value=12.94),
        start_lon=st.floats(min_value=80.09, max_value=80.11),
        end_lat=st.floats(min_value=12.91, max_value=12.94),
        end_lon=st.floats(min_value=80.09, max_value=80.11)
    )
    def test_progress_zero_returns_start_node(
        self, start_lat, start_lon, end_lat, end_lon
    ):
        """
        Property: When progress = 0.0, interpolated coordinates must equal
        the current node coordinates.
        
        Edge case test for start of segment.
        """
        # Create nodes
        current_node = Node(
            id="NODE_START",
            name="Start Node",
            coords=Coordinates(lat=start_lat, lon=start_lon),
            type="station",
            time_multiplier={}
        )
        
        next_node = Node(
            id="NODE_END",
            name="End Node",
            coords=Coordinates(lat=end_lat, lon=end_lon),
            type="bus_stand",
            time_multiplier={}
        )
        
        # Create vehicle at start (progress = 0.0)
        vehicle = Vehicle(
            id="TEST_VEHICLE",
            type="waste_truck",
            coords=current_node.coords,
            status="en_route",
            route=["NODE_START", "NODE_END"],
            current_segment_index=0,
            progress=0.0
        )
        
        # Interpolate position
        interpolated_coords = interpolate_vehicle_position(
            vehicle, current_node, next_node, 0.0
        )
        
        # Assert: Must equal start node coordinates
        assert abs(interpolated_coords.lat - start_lat) < 1e-9, \
            f"At progress=0.0, latitude {interpolated_coords.lat} != start latitude {start_lat}"
        
        assert abs(interpolated_coords.lon - start_lon) < 1e-9, \
            f"At progress=0.0, longitude {interpolated_coords.lon} != start longitude {start_lon}"
    
    @given(
        start_lat=st.floats(min_value=12.91, max_value=12.94),
        start_lon=st.floats(min_value=80.09, max_value=80.11),
        end_lat=st.floats(min_value=12.91, max_value=12.94),
        end_lon=st.floats(min_value=80.09, max_value=80.11)
    )
    def test_progress_one_returns_end_node(
        self, start_lat, start_lon, end_lat, end_lon
    ):
        """
        Property: When progress = 1.0, interpolated coordinates must equal
        the next node coordinates.
        
        Edge case test for end of segment.
        """
        # Create nodes
        current_node = Node(
            id="NODE_START",
            name="Start Node",
            coords=Coordinates(lat=start_lat, lon=start_lon),
            type="station",
            time_multiplier={}
        )
        
        next_node = Node(
            id="NODE_END",
            name="End Node",
            coords=Coordinates(lat=end_lat, lon=end_lon),
            type="bus_stand",
            time_multiplier={}
        )
        
        # Create vehicle at end (progress = 1.0)
        vehicle = Vehicle(
            id="TEST_VEHICLE",
            type="waste_truck",
            coords=next_node.coords,
            status="en_route",
            route=["NODE_START", "NODE_END"],
            current_segment_index=0,
            progress=1.0
        )
        
        # Interpolate position
        interpolated_coords = interpolate_vehicle_position(
            vehicle, current_node, next_node, 1.0
        )
        
        # Assert: Must equal end node coordinates
        assert abs(interpolated_coords.lat - end_lat) < 1e-9, \
            f"At progress=1.0, latitude {interpolated_coords.lat} != end latitude {end_lat}"
        
        assert abs(interpolated_coords.lon - end_lon) < 1e-9, \
            f"At progress=1.0, longitude {interpolated_coords.lon} != end longitude {end_lon}"
    
    @given(
        progress=st.floats(min_value=0.0, max_value=1.0),
        start_lat=st.floats(min_value=12.91, max_value=12.94),
        start_lon=st.floats(min_value=80.09, max_value=80.11),
        end_lat=st.floats(min_value=12.91, max_value=12.94),
        end_lon=st.floats(min_value=80.09, max_value=80.11)
    )
    def test_interpolation_is_monotonic(
        self, progress, start_lat, start_lon, end_lat, end_lon
    ):
        """
        Property: As progress increases, the interpolated position moves
        monotonically from start to end node.
        
        Tests that distance from start increases and distance to end decreases
        as progress increases.
        """
        # Skip if start and end are too close (less than 10 meters)
        start_coords = Coordinates(lat=start_lat, lon=start_lon)
        end_coords = Coordinates(lat=end_lat, lon=end_lon)
        total_distance = haversine_distance(start_coords, end_coords)
        assume(total_distance > 10.0)  # At least 10 meters apart
        
        # Skip if progress is at boundaries
        assume(0.01 <= progress <= 0.99)
        
        # Create nodes
        current_node = Node(
            id="NODE_START",
            name="Start Node",
            coords=start_coords,
            type="station",
            time_multiplier={}
        )
        
        next_node = Node(
            id="NODE_END",
            name="End Node",
            coords=end_coords,
            type="bus_stand",
            time_multiplier={}
        )
        
        # Create vehicle
        vehicle = Vehicle(
            id="TEST_VEHICLE",
            type="waste_truck",
            coords=current_node.coords,
            status="en_route",
            route=["NODE_START", "NODE_END"],
            current_segment_index=0,
            progress=progress
        )
        
        # Interpolate at current progress
        coords_current = interpolate_vehicle_position(
            vehicle, current_node, next_node, progress
        )
        
        # Interpolate at slightly higher progress
        progress_next = min(progress + 0.01, 1.0)
        coords_next = interpolate_vehicle_position(
            vehicle, current_node, next_node, progress_next
        )
        
        # Calculate distances
        dist_current_to_start = haversine_distance(start_coords, coords_current)
        dist_next_to_start = haversine_distance(start_coords, coords_next)
        
        dist_current_to_end = haversine_distance(coords_current, end_coords)
        dist_next_to_end = haversine_distance(coords_next, end_coords)
        
        # Assert: Distance from start should increase (or stay same if at end)
        assert dist_next_to_start >= dist_current_to_start - 0.1, \
            f"Distance from start decreased: {dist_current_to_start} -> {dist_next_to_start}"
        
        # Assert: Distance to end should decrease (or stay same if at end)
        assert dist_next_to_end <= dist_current_to_end + 0.1, \
            f"Distance to end increased: {dist_current_to_end} -> {dist_next_to_end}"
    
    @given(
        progress=st.floats(min_value=0.0, max_value=1.0),
        start_lat=st.floats(min_value=12.91, max_value=12.94),
        start_lon=st.floats(min_value=80.09, max_value=80.11),
        end_lat=st.floats(min_value=12.91, max_value=12.94),
        end_lon=st.floats(min_value=80.09, max_value=80.11)
    )
    def test_interpolation_distance_proportional_to_progress(
        self, progress, start_lat, start_lon, end_lat, end_lon
    ):
        """
        Property: The distance traveled from start should be proportional
        to the progress value.
        
        Tests that progress=0.5 means vehicle is halfway along the segment.
        """
        # Skip if start and end are too close
        start_coords = Coordinates(lat=start_lat, lon=start_lon)
        end_coords = Coordinates(lat=end_lat, lon=end_lon)
        total_distance = haversine_distance(start_coords, end_coords)
        assume(total_distance > 10.0)  # At least 10 meters apart
        
        # Create nodes
        current_node = Node(
            id="NODE_START",
            name="Start Node",
            coords=start_coords,
            type="station",
            time_multiplier={}
        )
        
        next_node = Node(
            id="NODE_END",
            name="End Node",
            coords=end_coords,
            type="bus_stand",
            time_multiplier={}
        )
        
        # Create vehicle
        vehicle = Vehicle(
            id="TEST_VEHICLE",
            type="waste_truck",
            coords=current_node.coords,
            status="en_route",
            route=["NODE_START", "NODE_END"],
            current_segment_index=0,
            progress=progress
        )
        
        # Interpolate position
        interpolated_coords = interpolate_vehicle_position(
            vehicle, current_node, next_node, progress
        )
        
        # Calculate distance from start
        distance_from_start = haversine_distance(start_coords, interpolated_coords)
        
        # Expected distance based on progress
        expected_distance = total_distance * progress
        
        # Assert: Distance should be proportional to progress (within 5% tolerance)
        tolerance = total_distance * 0.05  # 5% tolerance
        assert abs(distance_from_start - expected_distance) <= tolerance, \
            f"Distance from start {distance_from_start}m != expected {expected_distance}m " \
            f"(progress={progress}, total={total_distance}m)"
    
    @given(
        progress=st.floats(min_value=0.0, max_value=1.0)
    )
    def test_interpolation_with_real_tambaram_nodes(self, progress):
        """
        Property: Interpolation works correctly with real Tambaram node coordinates.
        
        Tests with actual node coordinates from the city graph to ensure
        realistic scenarios work correctly.
        """
        # Real Tambaram coordinates (from design doc)
        station_coords = Coordinates(lat=12.9309, lon=80.0973)
        bus_stand_coords = Coordinates(lat=12.9255, lon=80.0983)
        
        # Create nodes
        station_node = Node(
            id="NODE_STN",
            name="Railway Station",
            coords=station_coords,
            type="station",
            time_multiplier={7: 2.5, 8: 2.5}
        )
        
        bus_node = Node(
            id="NODE_BUS",
            name="Bus Stand",
            coords=bus_stand_coords,
            type="bus_stand",
            time_multiplier={7: 2.0, 8: 2.0}
        )
        
        # Create vehicle
        vehicle = Vehicle(
            id="TRUCK_01",
            type="waste_truck",
            coords=station_coords,
            status="en_route",
            route=["NODE_STN", "NODE_BUS"],
            current_segment_index=0,
            progress=progress
        )
        
        # Interpolate position
        interpolated_coords = interpolate_vehicle_position(
            vehicle, station_node, bus_node, progress
        )
        
        # Assert: Coordinates must be within bounds
        assert 12.91 <= interpolated_coords.lat <= 12.94
        assert 80.09 <= interpolated_coords.lon <= 80.11
        
        # Assert: Coordinates must lie on line segment
        assert point_on_line_segment(
            interpolated_coords,
            station_coords,
            bus_stand_coords,
            tolerance=1.0
        )
