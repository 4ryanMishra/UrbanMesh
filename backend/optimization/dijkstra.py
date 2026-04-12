"""
Dijkstra's shortest path algorithm with congestion penalties for emergency routing.

Implements priority queue-based shortest path computation using congestion-adjusted
travel times as edge weights.
"""
from typing import List, Dict, Optional
from models.schemas import Node, RoadSegment
import heapq


def dijkstraWithCongestion(
    start_node: str,
    end_node: str,
    graph: Dict[str, Node],
    roads: Dict[str, RoadSegment]
) -> List[str]:
    """
    Dijkstra's shortest path with congestion penalties for emergency routing.
    
    Computes the shortest path from start_node to end_node considering
    congestion-adjusted travel times. Emergency vehicles use this to find
    the fastest route avoiding heavily congested roads.
    
    Args:
        start_node: Starting node ID
        end_node: Destination node ID
        graph: City node graph (dict of node_id -> Node)
        roads: Road network with congestion-adjusted travel times (dict of road_id -> RoadSegment)
    
    Returns:
        Shortest path as list of node IDs from start to end.
        Returns empty list if no valid path exists.
    
    Preconditions:
        - start_node in graph and end_node in graph
        - All roads have valid current_travel_time > 0.0
        - Graph is connected (path exists from start to end)
        - All road congestion levels are in range [0.0, 1.0]
    
    Postconditions:
        - Returns shortest path considering congestion penalties
        - Path starts with start_node and ends with end_node
        - Path uses only valid edges in road network
        - Total path cost is minimal among all possible paths
        - If no path exists, returns empty list
    """
    # Precondition checks
    assert start_node in graph, f"Start node {start_node} must be in graph"
    assert end_node in graph, f"End node {end_node} must be in graph"
    
    # Handle trivial case
    if start_node == end_node:
        return [start_node]
    
    # Build adjacency list from roads
    adjacency = {}
    for road_id, road in roads.items():
        assert road.current_travel_time > 0.0, f"Road {road_id} must have positive travel time"
        assert 0.0 <= road.congestion_level <= 1.0, f"Road {road_id} congestion must be in [0.0, 1.0]"
        
        if road.from_node not in adjacency:
            adjacency[road.from_node] = []
        adjacency[road.from_node].append((road.to_node, road.current_travel_time))
    
    # Initialize distances and parent pointers
    distances = {node_id: float('inf') for node_id in graph.keys()}
    distances[start_node] = 0.0
    parents = {node_id: None for node_id in graph.keys()}
    
    # Priority queue: (distance, node_id)
    pq = [(0.0, start_node)]
    visited = set()
    
    # Main Dijkstra loop
    while pq:
        current_dist, current_node = heapq.heappop(pq)
        
        # Skip if already visited
        if current_node in visited:
            continue
        
        visited.add(current_node)
        
        # Early termination if we reached the destination
        if current_node == end_node:
            break
        
        # Explore neighbors
        if current_node not in adjacency:
            continue
        
        for neighbor, travel_time in adjacency[current_node]:
            # Skip visited neighbors
            if neighbor in visited:
                continue
            
            # Calculate new distance with congestion penalty
            new_distance = current_dist + travel_time
            
            # Relaxation step
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                parents[neighbor] = current_node
                heapq.heappush(pq, (new_distance, neighbor))
    
    # Check if destination is reachable
    if distances[end_node] == float('inf'):
        return []  # No path exists
    
    # Reconstruct path from parent pointers
    path = []
    current = end_node
    
    while current is not None:
        path.append(current)
        current = parents[current]
    
    # Reverse to get path from start to end
    path.reverse()
    
    # Postcondition checks
    assert len(path) > 0, "Path should not be empty if destination is reachable"
    assert path[0] == start_node, f"Path must start with {start_node}"
    assert path[-1] == end_node, f"Path must end with {end_node}"
    
    # Verify all consecutive nodes are connected by valid roads
    for i in range(len(path) - 1):
        from_node = path[i]
        to_node = path[i + 1]
        
        # Check if there's a road connecting these nodes
        road_exists = any(
            road.from_node == from_node and road.to_node == to_node
            for road in roads.values()
        )
        assert road_exists, f"No road exists from {from_node} to {to_node}"
    
    return path
