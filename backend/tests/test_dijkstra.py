"""
Unit tests for Dijkstra's shortest path algorithm with congestion penalties.

Tests shortest path computation, path validity, and edge cases.
"""
import pytest
from optimization.dijkstra import dijkstraWithCongestion
from models.schemas import Node, RoadSegment, Coordinates


def create_test_graph():
    """Create a simple test graph with 4 nodes."""
    nodes = {
        "A": Node(
            id="A",
            name="Node A",
            coords=Coordinates(lat=12.92, lon=80.10),
            type="station",
            time_multiplier={}
        ),
        "B": Node(
            id="B",
            name="Node B",
            coords=Coordinates(lat=12.93, lon=80.10),
            type="market",
            time_multiplier={}
        ),
        "C": Node(
            id="C",
            name="Node C",
            coords=Coordinates(lat=12.92, lon=80.11),
            type="residential",
            time_multiplier={}
        ),
        "D": Node(
            id="D",
            name="Node D",
            coords=Coordinates(lat=12.93, lon=80.11),
            type="disposal",
            time_multiplier={}
        ),
    }
    return nodes


def create_test_roads():
    """
    Create test road network:
    A -> B (time: 5, congestion: 0.2)
    A -> C (time: 10, congestion: 0.0)
    B -> D (time: 5, congestion: 0.3)
    C -> D (time: 3, congestion: 0.0)
    B -> C (time: 2, congestion: 0.9)  # Heavily congested shortcut
    """
    roads = {
        "ROAD_AB": RoadSegment(
            id="ROAD_AB",
            from_node="A",
            to_node="B",
            coords=[
                Coordinates(lat=12.92, lon=80.10),
                Coordinates(lat=12.93, lon=80.10)
            ],
            base_travel_time=5.0,
            current_travel_time=5.0,
            congestion_level=0.2,
            vehicle_count=2
        ),
        "ROAD_AC": RoadSegment(
            id="ROAD_AC",
            from_node="A",
            to_node="C",
            coords=[
                Coordinates(lat=12.92, lon=80.10),
                Coordinates(lat=12.92, lon=80.11)
            ],
            base_travel_time=10.0,
            current_travel_time=10.0,
            congestion_level=0.0,
            vehicle_count=0
        ),
        "ROAD_BD": RoadSegment(
            id="ROAD_BD",
            from_node="B",
            to_node="D",
            coords=[
                Coordinates(lat=12.93, lon=80.10),
                Coordinates(lat=12.93, lon=80.11)
            ],
            base_travel_time=5.0,
            current_travel_time=5.0,
            congestion_level=0.3,
            vehicle_count=3
        ),
        "ROAD_CD": RoadSegment(
            id="ROAD_CD",
            from_node="C",
            to_node="D",
            coords=[
                Coordinates(lat=12.92, lon=80.11),
                Coordinates(lat=12.93, lon=80.11)
            ],
            base_travel_time=3.0,
            current_travel_time=3.0,
            congestion_level=0.0,
            vehicle_count=0
        ),
        "ROAD_BC": RoadSegment(
            id="ROAD_BC",
            from_node="B",
            to_node="C",
            coords=[
                Coordinates(lat=12.93, lon=80.10),
                Coordinates(lat=12.92, lon=80.11)
            ],
            base_travel_time=2.0,
            current_travel_time=6.0,  # Heavily congested: 2 * (1 + 0.9 * 2) = 5.6 ≈ 6
            congestion_level=0.9,
            vehicle_count=9
        ),
    }
    return roads


def test_shortest_path_basic():
    """Test basic shortest path computation."""
    graph = create_test_graph()
    roads = create_test_roads()
    
    # Path from A to D
    # Expected: A -> B -> D (total: 5 + 5 = 10)
    # Alternative: A -> C -> D (total: 10 + 3 = 13)
    path = dijkstraWithCongestion("A", "D", graph, roads)
    
    assert path == ["A", "B", "D"], f"Expected ['A', 'B', 'D'], got {path}"


def test_shortest_path_with_high_congestion():
    """Test that high congestion roads are avoided when alternatives exist."""
    graph = create_test_graph()
    roads = create_test_roads()
    
    # Path from A to C
    # Direct route: A -> C (time: 10)
    # Via B: A -> B -> C (time: 5 + 6 = 11, B->C is congested)
    # Should choose direct route
    path = dijkstraWithCongestion("A", "C", graph, roads)
    
    assert path == ["A", "C"], f"Expected ['A', 'C'], got {path}"


def test_path_validity_all_nodes_connected():
    """Test that all consecutive nodes in path are connected by valid roads."""
    graph = create_test_graph()
    roads = create_test_roads()
    
    path = dijkstraWithCongestion("A", "D", graph, roads)
    
    # Verify all consecutive nodes are connected
    for i in range(len(path) - 1):
        from_node = path[i]
        to_node = path[i + 1]
        
        # Check if there's a road connecting these nodes
        road_exists = any(
            road.from_node == from_node and road.to_node == to_node
            for road in roads.values()
        )
        
        assert road_exists, f"No road exists from {from_node} to {to_node}"


def test_empty_path_when_no_route_exists():
    """Test that empty list is returned when no valid path exists."""
    graph = create_test_graph()
    
    # Create disconnected graph - no roads from A
    roads = {
        "ROAD_BD": RoadSegment(
            id="ROAD_BD",
            from_node="B",
            to_node="D",
            coords=[
                Coordinates(lat=12.93, lon=80.10),
                Coordinates(lat=12.93, lon=80.11)
            ],
            base_travel_time=5.0,
            current_travel_time=5.0,
            congestion_level=0.3,
            vehicle_count=3
        ),
    }
    
    path = dijkstraWithCongestion("A", "D", graph, roads)
    
    assert path == [], f"Expected empty list for disconnected graph, got {path}"


def test_same_start_and_end():
    """Test that path from node to itself returns single-node path."""
    graph = create_test_graph()
    roads = create_test_roads()
    
    path = dijkstraWithCongestion("A", "A", graph, roads)
    
    assert path == ["A"], f"Expected ['A'], got {path}"


def test_path_starts_and_ends_correctly():
    """Test that path starts at start_node and ends at end_node."""
    graph = create_test_graph()
    roads = create_test_roads()
    
    path = dijkstraWithCongestion("A", "D", graph, roads)
    
    assert len(path) > 0, "Path should not be empty"
    assert path[0] == "A", f"Path should start with 'A', got {path[0]}"
    assert path[-1] == "D", f"Path should end with 'D', got {path[-1]}"


def test_congestion_affects_path_choice():
    """Test that congestion-adjusted travel times affect path selection."""
    graph = create_test_graph()
    roads = create_test_roads()
    
    # Modify roads to make congested route shorter in base time but longer with congestion
    roads["ROAD_BC"].base_travel_time = 1.0
    roads["ROAD_BC"].current_travel_time = 10.0  # Very congested
    roads["ROAD_BC"].congestion_level = 0.95
    
    # Path from B to D
    # Direct: B -> D (time: 5)
    # Via C: B -> C -> D (time: 10 + 3 = 13, due to congestion)
    # Should choose direct route
    path = dijkstraWithCongestion("B", "D", graph, roads)
    
    assert path == ["B", "D"], f"Expected ['B', 'D'] to avoid congestion, got {path}"


def test_multiple_paths_chooses_shortest():
    """Test that algorithm chooses the shortest path when multiple paths exist."""
    graph = create_test_graph()
    
    # Create roads with clear shortest path
    roads = {
        "ROAD_AB": RoadSegment(
            id="ROAD_AB",
            from_node="A",
            to_node="B",
            coords=[Coordinates(lat=12.92, lon=80.10), Coordinates(lat=12.93, lon=80.10)],
            base_travel_time=2.0,
            current_travel_time=2.0,
            congestion_level=0.0,
            vehicle_count=0
        ),
        "ROAD_BD": RoadSegment(
            id="ROAD_BD",
            from_node="B",
            to_node="D",
            coords=[Coordinates(lat=12.93, lon=80.10), Coordinates(lat=12.93, lon=80.11)],
            base_travel_time=2.0,
            current_travel_time=2.0,
            congestion_level=0.0,
            vehicle_count=0
        ),
        "ROAD_AC": RoadSegment(
            id="ROAD_AC",
            from_node="A",
            to_node="C",
            coords=[Coordinates(lat=12.92, lon=80.10), Coordinates(lat=12.92, lon=80.11)],
            base_travel_time=5.0,
            current_travel_time=5.0,
            congestion_level=0.0,
            vehicle_count=0
        ),
        "ROAD_CD": RoadSegment(
            id="ROAD_CD",
            from_node="C",
            to_node="D",
            coords=[Coordinates(lat=12.92, lon=80.11), Coordinates(lat=12.93, lon=80.11)],
            base_travel_time=5.0,
            current_travel_time=5.0,
            congestion_level=0.0,
            vehicle_count=0
        ),
    }
    
    # Path from A to D
    # Route 1: A -> B -> D (time: 2 + 2 = 4) - SHORTEST
    # Route 2: A -> C -> D (time: 5 + 5 = 10)
    path = dijkstraWithCongestion("A", "D", graph, roads)
    
    assert path == ["A", "B", "D"], f"Expected shortest path ['A', 'B', 'D'], got {path}"
    
    # Verify total travel time
    total_time = sum(
        roads[f"ROAD_{path[i]}{path[i+1]}"].current_travel_time
        for i in range(len(path) - 1)
    )
    assert total_time == 4.0, f"Expected total time 4.0, got {total_time}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
