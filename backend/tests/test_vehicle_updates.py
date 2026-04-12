"""
Unit tests for vehicle position updates and route following.

Tests the updateVehiclePosition() function to ensure:
- Progress calculation is correct
- Segment advancement works when progress >= 1.0
- Vehicle goes idle when route completes
- Coordinates stay within Tambaram bounds
- Position interpolation is accurate
"""
import pytest
from models.schemas import Vehicle, Node, RoadSegment, Coordinates
from simulation.vehicle_updates import updateVehiclePosition


def test_vehicle_progress_increment():
    """Test that progress increments correctly based on travel time."""
    # Create test nodes
    node_a = Node(
        id="NODE_A",
        name="Node A",
        coords=Coordinates(lat=12.92, lon=80.10),
        type="station",
        time_multiplier={}
    )
    node_b = Node(
        id="NODE_B",
        name="Node B",
        coords=Coordinates(lat=12.93, lon=80.10),
        type="bus_stand",
        time_multiplier={}
    )
    
    # Create test road (5 minute travel time)
    road = RoadSegment(
        id="ROAD_A_B",
        from_node="NODE_A",
        to_node="NODE_B",
        coords=[node_a.coords, node_b.coords],
        base_travel_time=5.0,
        congestion_level=0.0,
        current_travel_time=5.0,
        vehicle_count=0
    )
    
    # Create test vehicle
    vehicle = Vehicle(
        id="TRUCK_01",
        type="waste_truck",
        coords=node_a.coords,
        status="en_route",
        route=["NODE_A", "NODE_B"],
        current_segment_index=0,
        progress=0.0
    )
    
    nodes_dict = {"NODE_A": node_a, "NODE_B": node_b}
    roads_dict = {"ROAD_A_B": road}
    
    # Update with 60 seconds (1 minute) elapsed
    # Expected progress: (60 / 60) / 5.0 = 0.2
    updated = updateVehiclePosition(vehicle, nodes_dict, roads_dict, 60.0)
    
    assert updated.progress == pytest.approx(0.2, abs=0.01)
    assert updated.status == "en_route"
    assert updated.current_segment_index == 0


def test_vehicle_advances_to_next_segment():
    """Test that vehicle advances to next segment when progress >= 1.0."""
    node_a = Node(
        id="NODE_A",
        name="Node A",
        coords=Coordinates(lat=12.92, lon=80.10),
        type="station",
        time_multiplier={}
    )
    node_b = Node(
        id="NODE_B",
        name="Node B",
        coords=Coordinates(lat=12.93, lon=80.10),
        type="bus_stand",
        time_multiplier={}
    )
    node_c = Node(
        id="NODE_C",
        name="Node C",
        coords=Coordinates(lat=12.93, lon=80.11),
        type="market",
        time_multiplier={}
    )
    
    road_ab = RoadSegment(
        id="ROAD_A_B",
        from_node="NODE_A",
        to_node="NODE_B",
        coords=[node_a.coords, node_b.coords],
        base_travel_time=2.0,
        congestion_level=0.0,
        current_travel_time=2.0,
        vehicle_count=0
    )
    
    road_bc = RoadSegment(
        id="ROAD_B_C",
        from_node="NODE_B",
        to_node="NODE_C",
        coords=[node_b.coords, node_c.coords],
        base_travel_time=3.0,
        congestion_level=0.0,
        current_travel_time=3.0,
        vehicle_count=0
    )
    
    # Vehicle at 90% progress on first segment
    vehicle = Vehicle(
        id="TRUCK_01",
        type="waste_truck",
        coords=node_a.coords,
        status="en_route",
        route=["NODE_A", "NODE_B", "NODE_C"],
        current_segment_index=0,
        progress=0.9
    )
    
    nodes_dict = {"NODE_A": node_a, "NODE_B": node_b, "NODE_C": node_c}
    roads_dict = {"ROAD_A_B": road_ab, "ROAD_B_C": road_bc}
    
    # Update with 30 seconds (0.5 minutes) elapsed
    # Progress increment: (30 / 60) / 2.0 = 0.25
    # New progress: 0.9 + 0.25 = 1.15 >= 1.0
    # Should advance to segment 1 with progress 0.15
    updated = updateVehiclePosition(vehicle, nodes_dict, roads_dict, 30.0)
    
    assert updated.current_segment_index == 1
    assert updated.progress == pytest.approx(0.15, abs=0.01)
    assert updated.status == "en_route"


def test_vehicle_goes_idle_when_route_completes():
    """Test that vehicle status becomes idle when route completes."""
    node_a = Node(
        id="NODE_A",
        name="Node A",
        coords=Coordinates(lat=12.92, lon=80.10),
        type="station",
        time_multiplier={}
    )
    node_b = Node(
        id="NODE_B",
        name="Node B",
        coords=Coordinates(lat=12.93, lon=80.10),
        type="bus_stand",
        time_multiplier={}
    )
    
    road = RoadSegment(
        id="ROAD_A_B",
        from_node="NODE_A",
        to_node="NODE_B",
        coords=[node_a.coords, node_b.coords],
        base_travel_time=1.0,
        congestion_level=0.0,
        current_travel_time=1.0,
        vehicle_count=0
    )
    
    # Vehicle at 95% progress on final segment
    vehicle = Vehicle(
        id="TRUCK_01",
        type="waste_truck",
        coords=node_a.coords,
        status="en_route",
        route=["NODE_A", "NODE_B"],
        current_segment_index=0,
        progress=0.95
    )
    
    nodes_dict = {"NODE_A": node_a, "NODE_B": node_b}
    roads_dict = {"ROAD_A_B": road}
    
    # Update with 10 seconds elapsed
    # Progress increment: (10 / 60) / 1.0 = 0.167
    # New progress: 0.95 + 0.167 = 1.117 >= 1.0
    # Should complete route and go idle
    updated = updateVehiclePosition(vehicle, nodes_dict, roads_dict, 10.0)
    
    assert updated.status == "idle"
    assert updated.route == []
    assert updated.current_segment_index == 0
    assert updated.progress == 0.0


def test_vehicle_position_interpolation():
    """Test that vehicle position is correctly interpolated between nodes."""
    node_a = Node(
        id="NODE_A",
        name="Node A",
        coords=Coordinates(lat=12.92, lon=80.10),
        type="station",
        time_multiplier={}
    )
    node_b = Node(
        id="NODE_B",
        name="Node B",
        coords=Coordinates(lat=12.93, lon=80.10),
        type="bus_stand",
        time_multiplier={}
    )
    
    road = RoadSegment(
        id="ROAD_A_B",
        from_node="NODE_A",
        to_node="NODE_B",
        coords=[node_a.coords, node_b.coords],
        base_travel_time=10.0,
        congestion_level=0.0,
        current_travel_time=10.0,
        vehicle_count=0
    )
    
    vehicle = Vehicle(
        id="TRUCK_01",
        type="waste_truck",
        coords=node_a.coords,
        status="en_route",
        route=["NODE_A", "NODE_B"],
        current_segment_index=0,
        progress=0.0
    )
    
    nodes_dict = {"NODE_A": node_a, "NODE_B": node_b}
    roads_dict = {"ROAD_A_B": road}
    
    # Update to 50% progress
    # Need 5 minutes = 300 seconds
    updated = updateVehiclePosition(vehicle, nodes_dict, roads_dict, 300.0)
    
    # At 50% progress, should be halfway between nodes
    expected_lat = 12.92 + (12.93 - 12.92) * 0.5
    expected_lon = 80.10  # Same longitude
    
    assert updated.progress == pytest.approx(0.5, abs=0.01)
    assert updated.coords.lat == pytest.approx(expected_lat, abs=0.001)
    assert updated.coords.lon == pytest.approx(expected_lon, abs=0.001)


def test_vehicle_coordinates_stay_within_bounds():
    """Test that vehicle coordinates are clamped to Tambaram bounds."""
    # Create nodes at extreme positions
    node_a = Node(
        id="NODE_A",
        name="Node A",
        coords=Coordinates(lat=12.91, lon=80.09),  # Min bounds
        type="station",
        time_multiplier={}
    )
    node_b = Node(
        id="NODE_B",
        name="Node B",
        coords=Coordinates(lat=12.94, lon=80.11),  # Max bounds
        type="bus_stand",
        time_multiplier={}
    )
    
    road = RoadSegment(
        id="ROAD_A_B",
        from_node="NODE_A",
        to_node="NODE_B",
        coords=[node_a.coords, node_b.coords],
        base_travel_time=5.0,
        congestion_level=0.0,
        current_travel_time=5.0,
        vehicle_count=0
    )
    
    vehicle = Vehicle(
        id="TRUCK_01",
        type="waste_truck",
        coords=node_a.coords,
        status="en_route",
        route=["NODE_A", "NODE_B"],
        current_segment_index=0,
        progress=0.0
    )
    
    nodes_dict = {"NODE_A": node_a, "NODE_B": node_b}
    roads_dict = {"ROAD_A_B": road}
    
    # Update multiple times and verify bounds
    for _ in range(10):
        vehicle = updateVehiclePosition(vehicle, nodes_dict, roads_dict, 30.0)
        
        # Verify Tambaram bounds
        assert 12.91 <= vehicle.coords.lat <= 12.94
        assert 80.09 <= vehicle.coords.lon <= 80.11


def test_idle_vehicle_not_updated():
    """Test that idle vehicles are not updated."""
    node_a = Node(
        id="NODE_A",
        name="Node A",
        coords=Coordinates(lat=12.92, lon=80.10),
        type="station",
        time_multiplier={}
    )
    
    vehicle = Vehicle(
        id="TRUCK_01",
        type="waste_truck",
        coords=node_a.coords,
        status="idle",
        route=[],
        current_segment_index=0,
        progress=0.0
    )
    
    nodes_dict = {"NODE_A": node_a}
    roads_dict = {}
    
    updated = updateVehiclePosition(vehicle, nodes_dict, roads_dict, 60.0)
    
    # Vehicle should remain unchanged
    assert updated.status == "idle"
    assert updated.progress == 0.0
    assert updated.coords == vehicle.coords


def test_vehicle_with_no_road_segment():
    """Test that vehicle stays in place if road segment not found."""
    node_a = Node(
        id="NODE_A",
        name="Node A",
        coords=Coordinates(lat=12.92, lon=80.10),
        type="station",
        time_multiplier={}
    )
    node_b = Node(
        id="NODE_B",
        name="Node B",
        coords=Coordinates(lat=12.93, lon=80.10),
        type="bus_stand",
        time_multiplier={}
    )
    
    vehicle = Vehicle(
        id="TRUCK_01",
        type="waste_truck",
        coords=node_a.coords,
        status="en_route",
        route=["NODE_A", "NODE_B"],
        current_segment_index=0,
        progress=0.0
    )
    
    nodes_dict = {"NODE_A": node_a, "NODE_B": node_b}
    roads_dict = {}  # No roads!
    
    updated = updateVehiclePosition(vehicle, nodes_dict, roads_dict, 60.0)
    
    # Vehicle should remain unchanged
    assert updated.progress == 0.0
    assert updated.coords == vehicle.coords
    assert updated.status == "en_route"



def test_collect_bins_at_node_resets_fill_level():
    """Test that collectBinsAtNode resets fill level to 0% for bins at the node."""
    from simulation.vehicle_updates import collectBinsAtNode
    from models.schemas import WasteBin, Coordinates
    from datetime import datetime, timedelta
    
    # Create bins at different nodes with various fill levels
    old_time = datetime.now() - timedelta(hours=2)
    
    bins = [
        WasteBin(
            id="BIN_STN_01",
            node_id="NODE_STN",
            coords=Coordinates(lat=12.92, lon=80.10),
            fill_level=85.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0,
            status="critical",
            time_to_overflow=15.0,
            last_collection=old_time
        ),
        WasteBin(
            id="BIN_STN_02",
            node_id="NODE_STN",
            coords=Coordinates(lat=12.92, lon=80.10),
            fill_level=75.0,
            base_fill_rate=0.8,
            current_fill_rate=0.8,
            status="warning",
            time_to_overflow=30.0,
            last_collection=old_time
        ),
        WasteBin(
            id="BIN_MKT_01",
            node_id="NODE_MKT",
            coords=Coordinates(lat=12.93, lon=80.10),
            fill_level=90.0,
            base_fill_rate=1.2,
            current_fill_rate=1.2,
            status="critical",
            time_to_overflow=8.0,
            last_collection=old_time
        )
    ]
    
    # Collect bins at NODE_STN
    updated_bins = collectBinsAtNode(bins, "NODE_STN")
    
    # Check that bins at NODE_STN are reset
    stn_bins = [b for b in updated_bins if b.node_id == "NODE_STN"]
    assert len(stn_bins) == 2
    
    for bin in stn_bins:
        assert bin.fill_level == 0.0
        assert bin.status == "normal"
        assert bin.time_to_overflow is None
        assert bin.last_collection > old_time
    
    # Check that bins at other nodes are unchanged
    mkt_bins = [b for b in updated_bins if b.node_id == "NODE_MKT"]
    assert len(mkt_bins) == 1
    assert mkt_bins[0].fill_level == 90.0
    assert mkt_bins[0].status == "critical"
    assert mkt_bins[0].last_collection == old_time


def test_collect_bins_at_node_updates_timestamp():
    """Test that collectBinsAtNode updates last_collection timestamp."""
    from simulation.vehicle_updates import collectBinsAtNode
    from models.schemas import WasteBin, Coordinates
    from datetime import datetime, timedelta
    import time
    
    old_time = datetime.now() - timedelta(hours=1)
    
    bins = [
        WasteBin(
            id="BIN_STN_01",
            node_id="NODE_STN",
            coords=Coordinates(lat=12.92, lon=80.10),
            fill_level=50.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0,
            last_collection=old_time
        )
    ]
    
    # Small delay to ensure timestamp difference
    time.sleep(0.01)
    
    updated_bins = collectBinsAtNode(bins, "NODE_STN")
    
    assert updated_bins[0].last_collection > old_time
    assert (datetime.now() - updated_bins[0].last_collection).total_seconds() < 1.0


def test_collect_bins_at_empty_node():
    """Test that collectBinsAtNode handles nodes with no bins gracefully."""
    from simulation.vehicle_updates import collectBinsAtNode
    from models.schemas import WasteBin, Coordinates
    
    bins = [
        WasteBin(
            id="BIN_STN_01",
            node_id="NODE_STN",
            coords=Coordinates(lat=12.92, lon=80.10),
            fill_level=50.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0
        )
    ]
    
    # Try to collect at a node with no bins
    updated_bins = collectBinsAtNode(bins, "NODE_EMPTY")
    
    # All bins should remain unchanged
    assert len(updated_bins) == 1
    assert updated_bins[0].fill_level == 50.0
    assert updated_bins[0].node_id == "NODE_STN"


def test_collect_bins_preserves_bin_properties():
    """Test that collectBinsAtNode preserves bin properties other than fill level."""
    from simulation.vehicle_updates import collectBinsAtNode
    from models.schemas import WasteBin, Coordinates
    
    bins = [
        WasteBin(
            id="BIN_STN_01",
            node_id="NODE_STN",
            coords=Coordinates(lat=12.92, lon=80.10),
            capacity=100.0,
            fill_level=80.0,
            base_fill_rate=1.5,
            current_fill_rate=1.8,
            status="critical"
        )
    ]
    
    updated_bins = collectBinsAtNode(bins, "NODE_STN")
    
    # Check that other properties are preserved
    assert updated_bins[0].id == "BIN_STN_01"
    assert updated_bins[0].node_id == "NODE_STN"
    assert updated_bins[0].coords.lat == 12.92
    assert updated_bins[0].coords.lon == 80.10
    assert updated_bins[0].capacity == 100.0
    assert updated_bins[0].base_fill_rate == 1.5
    assert updated_bins[0].current_fill_rate == 1.8
    
    # But fill level and status should be reset
    assert updated_bins[0].fill_level == 0.0
    assert updated_bins[0].status == "normal"


def test_collect_bins_with_multiple_nodes():
    """Test that collectBinsAtNode only affects bins at the specified node."""
    from simulation.vehicle_updates import collectBinsAtNode
    from models.schemas import WasteBin, Coordinates
    
    bins = [
        WasteBin(
            id="BIN_A_01",
            node_id="NODE_A",
            coords=Coordinates(lat=12.92, lon=80.10),
            fill_level=60.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0
        ),
        WasteBin(
            id="BIN_A_02",
            node_id="NODE_A",
            coords=Coordinates(lat=12.92, lon=80.10),
            fill_level=70.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0
        ),
        WasteBin(
            id="BIN_B_01",
            node_id="NODE_B",
            coords=Coordinates(lat=12.93, lon=80.10),
            fill_level=80.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0
        ),
        WasteBin(
            id="BIN_C_01",
            node_id="NODE_C",
            coords=Coordinates(lat=12.93, lon=80.11),
            fill_level=90.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0
        )
    ]
    
    # Collect at NODE_A
    updated_bins = collectBinsAtNode(bins, "NODE_A")
    
    # Check NODE_A bins are collected
    node_a_bins = [b for b in updated_bins if b.node_id == "NODE_A"]
    assert all(b.fill_level == 0.0 for b in node_a_bins)
    
    # Check other nodes are unchanged
    node_b_bins = [b for b in updated_bins if b.node_id == "NODE_B"]
    assert node_b_bins[0].fill_level == 80.0
    
    node_c_bins = [b for b in updated_bins if b.node_id == "NODE_C"]
    assert node_c_bins[0].fill_level == 90.0
