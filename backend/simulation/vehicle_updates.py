"""
Vehicle position updates and route following logic.

This module handles vehicle movement along routes, including:
- Progress calculation based on travel time
- Segment advancement when progress >= 1.0
- Position interpolation between nodes
- Route completion handling
- Geographic bounds validation
"""
from models.schemas import Vehicle, Node, RoadSegment, Coordinates
from typing import Dict, List
from datetime import datetime


def updateVehiclePosition(
    vehicle: Vehicle,
    nodes_dict: Dict[str, Node],
    roads_dict: Dict[str, RoadSegment],
    delta_time: float
) -> Vehicle:
    """
    Update vehicle position along its route.
    
    This function advances a vehicle along its assigned route by:
    1. Calculating progress increment based on travel time and delta_time
    2. Advancing to next segment when progress >= 1.0
    3. Interpolating position between current and next node
    4. Setting vehicle to idle when route completes
    5. Ensuring coordinates stay within Tambaram bounds
    
    Args:
        vehicle: Vehicle to update
        nodes_dict: Dictionary of all nodes (id -> Node)
        roads_dict: Dictionary of all roads (id -> RoadSegment)
        delta_time: Time elapsed since last update (seconds)
    
    Returns:
        Updated vehicle with new position and progress
    
    Preconditions:
        - vehicle.status == "en_route"
        - len(vehicle.route) > 1
        - vehicle.current_segment_index >= 0
        - vehicle.progress >= 0.0 and vehicle.progress <= 1.0
        - delta_time > 0.0
        - All nodes in route exist in nodes_dict
        - Road segment exists for current route segment
    
    Postconditions:
        - result.progress >= vehicle.progress (progress advances)
        - result.coords are valid lat/lon within Tambaram bounds
        - If progress >= 1.0, vehicle advances to next segment
        - If route completes, vehicle.status == "idle"
        - result.coords lie between current and next node on route
    
    Requirements:
        - 7.1: Update vehicle progress along current road segment
        - 7.2: Calculate progress using (delta_time / 60) / travel_time
        - 7.3: Advance to next segment when progress >= 1.0
        - 7.4: Set status to idle when route completes
        - 7.6: Ensure coordinates stay within Tambaram bounds
        - 23.2: Latitude bounds [12.91, 12.94]
        - 23.3: Longitude bounds [80.09, 80.11]
    """
    # Only update vehicles that are en_route with a valid route
    if vehicle.status != "en_route" or len(vehicle.route) <= 1:
        return vehicle
    
    # Check if we've reached the end of the route
    if vehicle.current_segment_index >= len(vehicle.route) - 1:
        # Route complete
        updated_vehicle = vehicle.model_copy(deep=True)
        
        # ONLY waste trucks stop when route completes
        # Bikes and cars loop continuously
        if vehicle.type == "waste_truck":
            # Waste truck completes collection - set to idle
            updated_vehicle.status = "idle"
            updated_vehicle.route = []
            updated_vehicle.current_segment_index = 0
            updated_vehicle.progress = 0.0
            
            # Set position to final node
            if len(vehicle.route) > 0:
                final_node = nodes_dict[vehicle.route[-1]]
                updated_vehicle.coords = final_node.coords
        else:
            # Bikes and cars loop back to start of route
            updated_vehicle.current_segment_index = 0
            updated_vehicle.progress = 0.0
            updated_vehicle.status = "en_route"  # Ensure status stays en_route
            # Keep the route intact
            
            # Set position to first node to restart loop
            if len(vehicle.route) > 0:
                first_node = nodes_dict[vehicle.route[0]]
                updated_vehicle.coords = first_node.coords
        
        return updated_vehicle
    
    # Get current and next node
    current_node_id = vehicle.route[vehicle.current_segment_index]
    next_node_id = vehicle.route[vehicle.current_segment_index + 1]
    
    # Find the road segment
    # Road IDs follow pattern: ROAD_{from_node_suffix}_{to_node_suffix}
    # e.g., NODE_STN -> NODE_BUS becomes ROAD_STN_BUS
    from_suffix = current_node_id.split('_', 1)[1] if '_' in current_node_id else current_node_id
    to_suffix = next_node_id.split('_', 1)[1] if '_' in next_node_id else next_node_id
    road_key = f"ROAD_{from_suffix}_{to_suffix}"
    road = roads_dict.get(road_key)
    
    if not road:
        # No road found - vehicle stays at current position
        return vehicle
    
    # Calculate progress increment
    # Formula: (delta_time / 60) / travel_time
    # delta_time is in seconds, travel_time is in minutes
    # Convert delta_time to minutes: delta_time / 60
    # Then divide by travel_time to get progress [0.0, 1.0]
    travel_time_minutes = road.current_travel_time
    progress_increment = (delta_time / 60.0) / travel_time_minutes
    new_progress = vehicle.progress + progress_increment
    
    # Create updated vehicle
    updated_vehicle = vehicle.model_copy(deep=True)
    
    if new_progress >= 1.0:
        # Advance to next segment
        new_segment_index = vehicle.current_segment_index + 1
        
        if new_segment_index >= len(vehicle.route) - 1:
            # Reached end of route
            if vehicle.type == "waste_truck":
                # Waste truck completes - set to idle
                updated_vehicle.status = "idle"
                updated_vehicle.route = []
                updated_vehicle.current_segment_index = 0
                updated_vehicle.progress = 0.0
                
                # Set position to final node
                if len(vehicle.route) > 0:
                    final_node = nodes_dict[vehicle.route[-1]]
                    updated_vehicle.coords = final_node.coords
            else:
                # Bikes and cars loop back to start
                updated_vehicle.current_segment_index = 0
                updated_vehicle.progress = new_progress - 1.0
                updated_vehicle.status = "en_route"  # Ensure status stays en_route
                
                # Set position to first node
                if len(vehicle.route) > 0:
                    first_node = nodes_dict[vehicle.route[0]]
                    updated_vehicle.coords = first_node.coords
        else:
            # Move to next segment, carry over excess progress
            updated_vehicle.current_segment_index = new_segment_index
            updated_vehicle.progress = new_progress - 1.0
            
            # Update coordinates to next node
            next_node = nodes_dict[vehicle.route[new_segment_index]]
            updated_vehicle.coords = next_node.coords
    else:
        # Interpolate position along current segment
        current_node = nodes_dict[current_node_id]
        next_node = nodes_dict[next_node_id]
        
        # Linear interpolation (lerp)
        # position = start + (end - start) * progress
        lat = current_node.coords.lat + (next_node.coords.lat - current_node.coords.lat) * new_progress
        lon = current_node.coords.lon + (next_node.coords.lon - current_node.coords.lon) * new_progress
        
        # Ensure coordinates stay within Tambaram bounds
        # Latitude: [12.91, 12.94]
        # Longitude: [80.09, 80.11]
        lat = max(12.91, min(12.94, lat))
        lon = max(80.09, min(80.11, lon))
        
        updated_vehicle.progress = new_progress
        updated_vehicle.coords = Coordinates(lat=lat, lon=lon)
    
    return updated_vehicle
