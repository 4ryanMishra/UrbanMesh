"""
Event Overlay Pattern - Never Mutate Base Rates
Events are temporary overlays that modify effective values
"""
from models.schemas import CityState
from typing import Dict


def get_event_waste_multiplier(node_id: str, active_events: Dict[str, dict]) -> float:
    """
    Compound all active events affecting this node's waste generation.
    
    Returns multiplier to apply to base_fill_rate.
    Primary nodes get full multiplier, spillover nodes get reduced multiplier.
    """
    multiplier = 1.0
    
    for event in active_events.values():
        if node_id in event.get('primary_nodes', []):
            # Full multiplier for primary nodes
            multiplier *= event.get('waste_multiplier', 1.0)
        elif node_id in event.get('spillover_nodes', []):
            # Reduced multiplier for spillover nodes
            event_mult = event.get('waste_multiplier', 1.0)
            spillover_factor = event.get('spillover_factor', 0.5)
            # Apply spillover: 1.0 + (event_mult - 1.0) * spillover_factor
            multiplier *= 1.0 + (event_mult - 1.0) * spillover_factor
    
    return multiplier


def get_event_speed_factor(road_id: str, from_node: str, to_node: str, active_events: Dict[str, dict]) -> float:
    """
    Get minimum speed factor from all active events affecting this road.
    
    Returns factor to multiply with base_speed (≤1.0 means slower).
    Takes worst case (minimum) when multiple events affect same road.
    """
    factor = 1.0
    
    for event in active_events.values():
        event_type = event.get('event_type', '')
        
        # Rain affects ALL roads district-wide
        if event_type == 'RAIN':
            factor = min(factor, event.get('speed_factor', 1.0))
        else:
            # Other events affect roads adjacent to their nodes
            primary_nodes = event.get('primary_nodes', [])
            spillover_nodes = event.get('spillover_nodes', [])
            
            if from_node in primary_nodes or to_node in primary_nodes:
                factor = min(factor, event.get('speed_factor', 1.0))
            elif from_node in spillover_nodes or to_node in spillover_nodes:
                # Spillover: less severe speed reduction
                event_factor = event.get('speed_factor', 1.0)
                spillover_factor = event.get('spillover_factor', 0.5)
                reduced_factor = 1.0 - (1.0 - event_factor) * spillover_factor
                factor = min(factor, reduced_factor)
    
    return factor


def get_event_capacity_factor(road_id: str, from_node: str, to_node: str, active_events: Dict[str, dict]) -> float:
    """
    Get minimum capacity factor from all active events affecting this road.
    
    Returns factor to multiply with base_capacity (≤1.0 means reduced capacity).
    """
    factor = 1.0
    
    for event in active_events.values():
        event_type = event.get('event_type', '')
        
        # Rain affects ALL roads district-wide
        if event_type == 'RAIN':
            factor = min(factor, event.get('capacity_factor', 1.0))
        else:
            # Other events affect roads adjacent to their nodes
            primary_nodes = event.get('primary_nodes', [])
            spillover_nodes = event.get('spillover_nodes', [])
            
            if from_node in primary_nodes or to_node in primary_nodes:
                factor = min(factor, event.get('capacity_factor', 1.0))
            elif from_node in spillover_nodes or to_node in spillover_nodes:
                # Spillover: less severe capacity reduction
                event_factor = event.get('capacity_factor', 1.0)
                spillover_factor = event.get('spillover_factor', 0.5)
                reduced_factor = 1.0 - (1.0 - event_factor) * spillover_factor
                factor = min(factor, reduced_factor)
    
    return factor


def get_adjacent_nodes(primary_nodes: list[str], state: CityState) -> list[str]:
    """
    Get all nodes adjacent to primary nodes (for spillover effect).
    
    A node is adjacent if there's a direct road connection.
    """
    adjacent = set()
    
    for road in state.roads:
        if road.from_node in primary_nodes:
            adjacent.add(road.to_node)
        if road.to_node in primary_nodes:
            adjacent.add(road.from_node)
    
    # Remove primary nodes from adjacent set
    adjacent -= set(primary_nodes)
    
    return list(adjacent)
