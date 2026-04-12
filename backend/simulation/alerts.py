"""
Alert generation system for critical conditions
"""
from models.schemas import Alert, RoadSegment, Vehicle, Node, CityState
from typing import List, Dict
from datetime import datetime
import uuid


def generateAlerts(
    roads: List[RoadSegment],
    vehicles: List[Vehicle],
    nodes_dict: Dict[str, Node],
    timestamp: datetime,
    previous_road_congestion: Dict[str, float] = None
) -> List[Alert]:
    """
    Generate alerts for critical conditions in the city.
    
    This function creates alerts for:
    - traffic_jam: When road congestion > 0.8
    - emergency_delay: When emergency vehicle delayed by congestion
    
    Args:
        roads: List of road segments with congestion levels
        vehicles: List of vehicles with current routes and status
        nodes_dict: Dictionary mapping node IDs to Node objects
        timestamp: Current simulation timestamp
        previous_road_congestion: Optional dict of previous congestion levels for change detection
    
    Returns:
        List of Alert objects for current tick
    
    Preconditions:
        - All roads have valid congestion_level [0.0, 1.0]
        - All vehicles have valid status and route information
    
    Postconditions:
        - Returns list of alerts (may be empty)
        - Each alert has unique ID
        - Severity levels assigned based on urgency
        - Countdown timers included for time-sensitive alerts
    """
    alerts: List[Alert] = []
    
    # ========================================================================
    # ALERT TYPE 1: Traffic Jam
    # Generate when road congestion > 0.8
    # Only generate on congestion increase to avoid spam
    # ========================================================================
    if previous_road_congestion is None:
        previous_road_congestion = {}
    
    for road in roads:
        # Check if congestion just crossed threshold (to avoid duplicate alerts)
        previous_congestion = previous_road_congestion.get(road.id, 0.0)
        current_congestion = road.congestion_level
        
        # Generate alert if congestion crossed 0.8 threshold
        if current_congestion > 0.8 and previous_congestion <= 0.8:
            # Determine severity based on congestion level
            if current_congestion >= 0.95:
                severity = "critical"
            elif current_congestion >= 0.9:
                severity = "high"
            else:
                severity = "medium"
            
            alert = Alert(
                id=f"alert_{uuid.uuid4().hex[:8]}",
                type="traffic_jam",
                severity=severity,
                message=f"Traffic jam on {road.from_node} to {road.to_node} ({current_congestion*100:.0f}% congestion)",
                entity_id=road.id,
                countdown=None,  # Traffic jams don't have countdown
                timestamp=timestamp
            )
            alerts.append(alert)
    
    # ========================================================================
    # ALERT TYPE 2: Emergency Delay
    # Generate when emergency vehicle delayed by congestion
    # ========================================================================
    for vehicle in vehicles:
        if vehicle.type == "emergency" and vehicle.status == "en_route":
            # Check if vehicle is on a congested road segment
            if len(vehicle.route) > vehicle.current_segment_index + 1:
                current_from = vehicle.route[vehicle.current_segment_index]
                current_to = vehicle.route[vehicle.current_segment_index + 1]
                
                # Find the road segment vehicle is on
                current_road = None
                for road in roads:
                    if road.from_node == current_from and road.to_node == current_to:
                        current_road = road
                        break
                
                # If on congested road (> 0.6), generate delay alert
                if current_road and current_road.congestion_level > 0.6:
                    # Calculate delay time based on congestion
                    # Formula: delay = base_time * congestion * 2
                    delay_minutes = current_road.base_travel_time * current_road.congestion_level * 2
                    
                    # Determine severity based on congestion level
                    if current_road.congestion_level >= 0.9:
                        severity = "critical"
                    elif current_road.congestion_level >= 0.8:
                        severity = "high"
                    elif current_road.congestion_level >= 0.7:
                        severity = "medium"
                    else:
                        severity = "low"
                    
                    alert = Alert(
                        id=f"alert_{uuid.uuid4().hex[:8]}",
                        type="emergency_delay",
                        severity=severity,
                        message=f"Emergency vehicle {vehicle.id} delayed by {delay_minutes:.1f} min due to congestion",
                        entity_id=vehicle.id,
                        countdown=delay_minutes,  # Countdown shows delay time
                        timestamp=timestamp
                    )
                    alerts.append(alert)
    
    return alerts


def limitAlertHistory(alerts: List[Alert], max_alerts: int = 50) -> List[Alert]:
    """
    Limit alert history to prevent memory exhaustion.
    
    Keeps only the most recent alerts up to max_alerts limit.
    
    Args:
        alerts: List of all alerts
        max_alerts: Maximum number of alerts to keep (default: 50)
    
    Returns:
        Trimmed list of most recent alerts
    
    Preconditions:
        - max_alerts > 0
    
    Postconditions:
        - Returns list with at most max_alerts items
        - Alerts are ordered by timestamp (most recent last)
    """
    if len(alerts) <= max_alerts:
        return alerts
    
    # Sort by timestamp and keep most recent
    sorted_alerts = sorted(alerts, key=lambda a: a.timestamp)
    return sorted_alerts[-max_alerts:]
