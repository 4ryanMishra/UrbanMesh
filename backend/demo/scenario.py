"""
Demo Scenario Configuration for Traffic Intelligence Demo

This scenario creates a pre-configured city state designed to showcase
the UrbanMesh Digital Twin's traffic intelligence capabilities.

Demo Narrative:
1. Stage 1: City is alive (vehicles moving, traffic flowing)
2. Stage 2: Traffic congestion emerges
3. Stage 3: Emergency vehicle reroutes around congestion
4. Stage 4: System stabilization

Requirements: Traffic intelligence features
"""
import sys
from pathlib import Path

# Add backend to path for imports
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from models.schemas import RoadSegment, Vehicle, Coordinates
from data.city_graph import NODES, ROADS, VEHICLES
from typing import Dict
import copy


def create_demo_scenario() -> Dict:
    """
    Create pre-configured demo scenario with strategic initial conditions.
    
    Returns:
        Dict with modified roads and vehicles for demo
    """
    # Deep copy to avoid modifying original data
    demo_roads = copy.deepcopy(ROADS)
    demo_vehicles = copy.deepcopy(VEHICLES)
    
    # ========================================================================
    # TRAFFIC CONGESTION - Bus Stand area heavily congested
    # ========================================================================
    # Create traffic jam at Bus Stand to demonstrate emergency rerouting
    
    # ROAD_BUS_STN: Already at 0.8 (red) - keep it
    demo_roads["ROAD_BUS_STN"].congestion_level = 0.85
    demo_roads["ROAD_BUS_STN"].current_travel_time = 3.0 * (1 + 0.85 * 2)  # 8.1 min
    demo_roads["ROAD_BUS_STN"].vehicle_count = 10
    
    # ROAD_BUS_MKT: Increase to 0.75 (orange/red border)
    demo_roads["ROAD_BUS_MKT"].congestion_level = 0.75
    demo_roads["ROAD_BUS_MKT"].current_travel_time = 2.5 * (1 + 0.75 * 2)  # 6.25 min
    demo_roads["ROAD_BUS_MKT"].vehicle_count = 8
    
    # ROAD_STN_BUS: Increase to 0.7 (orange)
    demo_roads["ROAD_STN_BUS"].congestion_level = 0.7
    demo_roads["ROAD_STN_BUS"].current_travel_time = 3.0 * (1 + 0.7 * 2)  # 7.2 min
    demo_roads["ROAD_STN_BUS"].vehicle_count = 7
    
    # ROAD_BUS_COM: Add some congestion
    demo_roads["ROAD_BUS_COM"].congestion_level = 0.5
    demo_roads["ROAD_BUS_COM"].current_travel_time = 2.0 * (1 + 0.5 * 2)  # 4.0 min
    demo_roads["ROAD_BUS_COM"].vehicle_count = 5
    
    # Keep other roads clear for contrast
    demo_roads["ROAD_MKT_RES"].congestion_level = 0.1
    demo_roads["ROAD_MKT_RES"].current_travel_time = 3.5 * (1 + 0.1 * 2)  # 4.2 min
    
    demo_roads["ROAD_RES_TCC"].congestion_level = 0.0
    demo_roads["ROAD_RES_TCC"].current_travel_time = 3.0
    
    # ========================================================================
    # EMERGENCY VEHICLE POSITIONING - Ready for rerouting demo
    # ========================================================================
    # Position emergency vehicles to demonstrate congestion avoidance
    
    # EMERGENCY_01: Position to go through congested Bus Stand area
    # Will need to reroute when it detects congestion
    demo_vehicles["EMERGENCY_01"].coords = Coordinates(lat=12.9309, lon=80.0973)
    demo_vehicles["EMERGENCY_01"].status = "en_route"
    demo_vehicles["EMERGENCY_01"].route = ["NODE_STN", "NODE_BUS", "NODE_MKT", "NODE_RES"]
    demo_vehicles["EMERGENCY_01"].current_segment_index = 0
    demo_vehicles["EMERGENCY_01"].progress = 0.0
    
    # EMERGENCY_02: Patrolling clear areas
    demo_vehicles["EMERGENCY_02"].coords = Coordinates(lat=12.9220, lon=80.0990)
    demo_vehicles["EMERGENCY_02"].status = "en_route"
    demo_vehicles["EMERGENCY_02"].route = ["NODE_RES", "NODE_MKT", "NODE_TCC", "NODE_RES"]
    demo_vehicles["EMERGENCY_02"].current_segment_index = 0
    demo_vehicles["EMERGENCY_02"].progress = 0.2
    
    return {
        "roads": demo_roads,
        "vehicles": demo_vehicles,
        "nodes": NODES  # Nodes don't change
    }


def get_demo_description() -> str:
    """
    Get human-readable description of the demo scenario.
    
    Returns:
        Formatted description string
    """
    return """
    ╔══════════════════════════════════════════════════════════════════════╗
    ║           URBANMESH DEMO SCENARIO - TRAFFIC INTELLIGENCE             ║
    ╚══════════════════════════════════════════════════════════════════════╝
    
    📍 INITIAL CONDITIONS:
    
    🚦 TRAFFIC CONGESTION:
       • Bus Stand → Station: HEAVY (85% - RED)
       • Bus Stand → Market: HEAVY (75% - ORANGE/RED)
       • Station → Bus Stand: MODERATE (70% - ORANGE)
       • Bus Stand → Commercial: MODERATE (50% - AMBER)
       • Other roads: CLEAR (0-10% - GREEN)
    
    🚑 EMERGENCY VEHICLES:
       • EMERGENCY_01: Starting route through congested Bus Stand
       • EMERGENCY_02: Patrolling clear residential areas
    
    ⏱️  EXPECTED DEMO FLOW:
    
    [0-5s]   Stage 1: City alive - vehicles moving
    [5-10s]  Stage 2: Traffic congestion visible
    [10-15s] Stage 3: Emergency vehicle reroutes around congestion
    [15-20s] Stage 4: System stabilization
    
    🎯 KEY DEMO HIGHLIGHTS:
       ✓ Traffic congestion visualization
       ✓ Emergency vehicle congestion avoidance (Dijkstra rerouting)
       ✓ Traffic propagation visualization (Bus Stand bottleneck)
       ✓ Real-time system adaptation (autonomous decision-making)
    
    🎨 VISUAL IMPACT:
       ✓ Bus Stand roads glowing red (heavy congestion)
       ✓ Emergency vehicle route glowing blue
       ✓ Alert feed showing traffic alerts
       ✓ Smooth vehicle interpolation along roads
    
    ═══════════════════════════════════════════════════════════════════════
    """
