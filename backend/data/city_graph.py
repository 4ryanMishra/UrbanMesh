"""
Tambaram City Graph - Real GPS Data
8 nodes, road network with real coordinates
"""
from models.schemas import Node, RoadSegment, Vehicle, Coordinates
from datetime import datetime

# ============================================================================
# NODES - Real Tambaram GPS Coordinates
# ============================================================================

NODES = {
    "NODE_STN": Node(
        id="NODE_STN",
        name="Tambaram Railway Station",
        coords=Coordinates(lat=12.9309, lon=80.0973),
        type="station",
        time_multiplier={7: 2.5, 8: 2.5, 18: 2.5, 19: 2.5}  # Rush hours
    ),
    "NODE_BUS": Node(
        id="NODE_BUS",
        name="Tambaram Bus Stand",
        coords=Coordinates(lat=12.9255, lon=80.0983),
        type="bus_stand",
        time_multiplier={7: 2.0, 8: 2.0, 9: 2.0, 17: 2.0, 18: 2.0, 19: 2.0}
    ),
    "NODE_MKT": Node(
        id="NODE_MKT",
        name="Market Road",
        coords=Coordinates(lat=12.9241, lon=80.0965),
        type="market",
        time_multiplier={11: 3.0, 12: 3.0, 13: 3.0}  # Peak market hours
    ),
    "NODE_RES": Node(
        id="NODE_RES",
        name="Residential Area",
        coords=Coordinates(lat=12.9220, lon=80.0990),
        type="residential",
        time_multiplier={19: 1.5, 20: 1.5, 21: 1.5}  # Evening
    ),
    "NODE_COM": Node(
        id="NODE_COM",
        name="Commercial Street",
        coords=Coordinates(lat=12.9248, lon=80.1010),
        type="commercial",
        time_multiplier={10: 2.0, 11: 2.0, 12: 2.0, 14: 2.0, 15: 2.0}
    ),
    "NODE_JCT": Node(
        id="NODE_JCT",
        name="Junction",
        coords=Coordinates(lat=12.9270, lon=80.0970),
        type="junction",
        time_multiplier={7: 2.0, 8: 2.0, 17: 2.0, 18: 2.0}  # Rush hour junction
    ),
    "NODE_HOSP": Node(
        id="NODE_HOSP",
        name="Hospital",
        coords=Coordinates(lat=12.9230, lon=80.0950),
        type="hospital",
        time_multiplier={9: 1.5, 10: 1.5, 11: 1.5, 14: 1.5, 15: 1.5}  # Visiting hours
    ),
    "NODE_TCC": Node(
        id="NODE_TCC",
        name="Traffic Control Center",
        coords=Coordinates(lat=12.9195, lon=80.0950),
        type="traffic_control",
        time_multiplier={}  # No multipliers
    )
}

# ============================================================================
# ROAD NETWORK - Connecting all nodes
# ============================================================================

ROADS = {
    "ROAD_STN_BUS": RoadSegment(
        id="ROAD_STN_BUS",
        from_node="NODE_STN",
        to_node="NODE_BUS",
        coords=[
            Coordinates(lat=12.9309, lon=80.0973),
            Coordinates(lat=12.9255, lon=80.0983)
        ],
        base_travel_time=3.0,
        current_travel_time=4.5,  # Start with some congestion
        congestion_level=0.5,  # 50% congested for demo
        vehicle_count=5
    ),
    "ROAD_BUS_STN": RoadSegment(
        id="ROAD_BUS_STN",
        from_node="NODE_BUS",
        to_node="NODE_STN",
        coords=[
            Coordinates(lat=12.9255, lon=80.0983),
            Coordinates(lat=12.9309, lon=80.0973)
        ],
        base_travel_time=3.0,
        current_travel_time=5.4,  # Heavy congestion
        congestion_level=0.8,  # 80% congested - will show red!
        vehicle_count=8
    ),
    "ROAD_BUS_MKT": RoadSegment(
        id="ROAD_BUS_MKT",
        from_node="NODE_BUS",
        to_node="NODE_MKT",
        coords=[
            Coordinates(lat=12.9255, lon=80.0983),
            Coordinates(lat=12.9241, lon=80.0965)
        ],
        base_travel_time=2.5,
        current_travel_time=4.0,  # Moderate congestion
        congestion_level=0.6,  # 60% - will show orange
        vehicle_count=6
    ),
    "ROAD_MKT_BUS": RoadSegment(
        id="ROAD_MKT_BUS",
        from_node="NODE_MKT",
        to_node="NODE_BUS",
        coords=[
            Coordinates(lat=12.9241, lon=80.0965),
            Coordinates(lat=12.9255, lon=80.0983)
        ],
        base_travel_time=2.5,
        current_travel_time=2.5,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_MKT_RES": RoadSegment(
        id="ROAD_MKT_RES",
        from_node="NODE_MKT",
        to_node="NODE_RES",
        coords=[
            Coordinates(lat=12.9241, lon=80.0965),
            Coordinates(lat=12.9220, lon=80.0990)
        ],
        base_travel_time=3.5,
        current_travel_time=3.5,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_RES_MKT": RoadSegment(
        id="ROAD_RES_MKT",
        from_node="NODE_RES",
        to_node="NODE_MKT",
        coords=[
            Coordinates(lat=12.9220, lon=80.0990),
            Coordinates(lat=12.9241, lon=80.0965)
        ],
        base_travel_time=3.5,
        current_travel_time=3.5,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_BUS_COM": RoadSegment(
        id="ROAD_BUS_COM",
        from_node="NODE_BUS",
        to_node="NODE_COM",
        coords=[
            Coordinates(lat=12.9255, lon=80.0983),
            Coordinates(lat=12.9248, lon=80.1010)
        ],
        base_travel_time=2.0,
        current_travel_time=2.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_COM_BUS": RoadSegment(
        id="ROAD_COM_BUS",
        from_node="NODE_COM",
        to_node="NODE_BUS",
        coords=[
            Coordinates(lat=12.9248, lon=80.1010),
            Coordinates(lat=12.9255, lon=80.0983)
        ],
        base_travel_time=2.0,
        current_travel_time=2.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_MKT_TCC": RoadSegment(
        id="ROAD_MKT_TCC",
        from_node="NODE_MKT",
        to_node="NODE_TCC",
        coords=[
            Coordinates(lat=12.9241, lon=80.0965),
            Coordinates(lat=12.9195, lon=80.0950)
        ],
        base_travel_time=4.0,
        current_travel_time=4.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_TCC_MKT": RoadSegment(
        id="ROAD_TCC_MKT",
        from_node="NODE_TCC",
        to_node="NODE_MKT",
        coords=[
            Coordinates(lat=12.9195, lon=80.0950),
            Coordinates(lat=12.9241, lon=80.0965)
        ],
        base_travel_time=4.0,
        current_travel_time=4.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_RES_TCC": RoadSegment(
        id="ROAD_RES_TCC",
        from_node="NODE_RES",
        to_node="NODE_TCC",
        coords=[
            Coordinates(lat=12.9220, lon=80.0990),
            Coordinates(lat=12.9195, lon=80.0950)
        ],
        base_travel_time=3.0,
        current_travel_time=3.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_TCC_RES": RoadSegment(
        id="ROAD_TCC_RES",
        from_node="NODE_TCC",
        to_node="NODE_RES",
        coords=[
            Coordinates(lat=12.9195, lon=80.0950),
            Coordinates(lat=12.9220, lon=80.0990)
        ],
        base_travel_time=3.0,
        current_travel_time=3.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
    # New roads connecting NODE_JCT (Junction)
    "ROAD_STN_JCT": RoadSegment(
        id="ROAD_STN_JCT",
        from_node="NODE_STN",
        to_node="NODE_JCT",
        coords=[
            Coordinates(lat=12.9309, lon=80.0973),
            Coordinates(lat=12.9270, lon=80.0970)
        ],
        base_travel_time=2.5,
        current_travel_time=2.5,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_JCT_STN": RoadSegment(
        id="ROAD_JCT_STN",
        from_node="NODE_JCT",
        to_node="NODE_STN",
        coords=[
            Coordinates(lat=12.9270, lon=80.0970),
            Coordinates(lat=12.9309, lon=80.0973)
        ],
        base_travel_time=2.5,
        current_travel_time=2.5,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_JCT_BUS": RoadSegment(
        id="ROAD_JCT_BUS",
        from_node="NODE_JCT",
        to_node="NODE_BUS",
        coords=[
            Coordinates(lat=12.9270, lon=80.0970),
            Coordinates(lat=12.9255, lon=80.0983)
        ],
        base_travel_time=2.0,
        current_travel_time=2.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_BUS_JCT": RoadSegment(
        id="ROAD_BUS_JCT",
        from_node="NODE_BUS",
        to_node="NODE_JCT",
        coords=[
            Coordinates(lat=12.9255, lon=80.0983),
            Coordinates(lat=12.9270, lon=80.0970)
        ],
        base_travel_time=2.0,
        current_travel_time=2.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_JCT_MKT": RoadSegment(
        id="ROAD_JCT_MKT",
        from_node="NODE_JCT",
        to_node="NODE_MKT",
        coords=[
            Coordinates(lat=12.9270, lon=80.0970),
            Coordinates(lat=12.9241, lon=80.0965)
        ],
        base_travel_time=2.5,
        current_travel_time=2.5,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_MKT_JCT": RoadSegment(
        id="ROAD_MKT_JCT",
        from_node="NODE_MKT",
        to_node="NODE_JCT",
        coords=[
            Coordinates(lat=12.9241, lon=80.0965),
            Coordinates(lat=12.9270, lon=80.0970)
        ],
        base_travel_time=2.5,
        current_travel_time=2.5,
        congestion_level=0.0,
        vehicle_count=0
    ),
    # New roads connecting NODE_HOSP (Hospital)
    "ROAD_MKT_HOSP": RoadSegment(
        id="ROAD_MKT_HOSP",
        from_node="NODE_MKT",
        to_node="NODE_HOSP",
        coords=[
            Coordinates(lat=12.9241, lon=80.0965),
            Coordinates(lat=12.9230, lon=80.0950)
        ],
        base_travel_time=2.0,
        current_travel_time=2.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_HOSP_MKT": RoadSegment(
        id="ROAD_HOSP_MKT",
        from_node="NODE_HOSP",
        to_node="NODE_MKT",
        coords=[
            Coordinates(lat=12.9230, lon=80.0950),
            Coordinates(lat=12.9241, lon=80.0965)
        ],
        base_travel_time=2.0,
        current_travel_time=2.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_HOSP_TCC": RoadSegment(
        id="ROAD_HOSP_TCC",
        from_node="NODE_HOSP",
        to_node="NODE_TCC",
        coords=[
            Coordinates(lat=12.9230, lon=80.0950),
            Coordinates(lat=12.9195, lon=80.0950)
        ],
        base_travel_time=2.5,
        current_travel_time=2.5,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_TCC_HOSP": RoadSegment(
        id="ROAD_TCC_HOSP",
        from_node="NODE_TCC",
        to_node="NODE_HOSP",
        coords=[
            Coordinates(lat=12.9195, lon=80.0950),
            Coordinates(lat=12.9230, lon=80.0950)
        ],
        base_travel_time=2.5,
        current_travel_time=2.5,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_HOSP_RES": RoadSegment(
        id="ROAD_HOSP_RES",
        from_node="NODE_HOSP",
        to_node="NODE_RES",
        coords=[
            Coordinates(lat=12.9230, lon=80.0950),
            Coordinates(lat=12.9220, lon=80.0990)
        ],
        base_travel_time=3.0,
        current_travel_time=3.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
    "ROAD_RES_HOSP": RoadSegment(
        id="ROAD_RES_HOSP",
        from_node="NODE_RES",
        to_node="NODE_HOSP",
        coords=[
            Coordinates(lat=12.9220, lon=80.0990),
            Coordinates(lat=12.9230, lon=80.0950)
        ],
        base_travel_time=3.0,
        current_travel_time=3.0,
        congestion_level=0.0,
        vehicle_count=0
    ),
}

# ============================================================================
# VEHICLES - 2 emergency vehicles with COMPLEX PATROL ROUTES
# ============================================================================

VEHICLES = {
    # === EMERGENCY VEHICLES ===
    "EMERGENCY_01": Vehicle(
        id="EMERGENCY_01",
        type="emergency",
        coords=Coordinates(lat=12.9255, lon=80.0983),  # Start at bus stand
        status="en_route",
        route=["NODE_BUS", "NODE_STN", "NODE_COM", "NODE_BUS"],  # Emergency patrol
        current_segment_index=0,
        progress=0.0
    ),
    "EMERGENCY_02": Vehicle(
        id="EMERGENCY_02",
        type="emergency",
        coords=Coordinates(lat=12.9309, lon=80.0973),  # Start at station
        status="en_route",
        route=["NODE_STN", "NODE_BUS", "NODE_MKT", "NODE_RES", "NODE_STN"],  # Full coverage
        current_segment_index=0,
        progress=0.0
    ),
    
    # === BIKES (Fast, nimble) - 10 bikes with varied routes ===
    "BIKE_01": Vehicle(
        id="BIKE_01",
        type="bike",
        coords=Coordinates(lat=12.9241, lon=80.0965),
        status="en_route",
        route=["NODE_MKT", "NODE_BUS", "NODE_STN", "NODE_MKT"],
        current_segment_index=0,
        progress=0.0
    ),
    "BIKE_02": Vehicle(
        id="BIKE_02",
        type="bike",
        coords=Coordinates(lat=12.9220, lon=80.0990),
        status="en_route",
        route=["NODE_RES", "NODE_MKT", "NODE_COM", "NODE_RES"],
        current_segment_index=0,
        progress=0.0
    ),
    "BIKE_03": Vehicle(
        id="BIKE_03",
        type="bike",
        coords=Coordinates(lat=12.9248, lon=80.1010),
        status="en_route",
        route=["NODE_COM", "NODE_BUS", "NODE_MKT", "NODE_COM"],
        current_segment_index=0,
        progress=0.0
    ),
    "BIKE_04": Vehicle(
        id="BIKE_04",
        type="bike",
        coords=Coordinates(lat=12.9309, lon=80.0973),
        status="en_route",
        route=["NODE_STN", "NODE_COM", "NODE_RES", "NODE_STN"],
        current_segment_index=0,
        progress=0.0
    ),
    "BIKE_05": Vehicle(
        id="BIKE_05",
        type="bike",
        coords=Coordinates(lat=12.9255, lon=80.0983),
        status="en_route",
        route=["NODE_BUS", "NODE_RES", "NODE_TCC", "NODE_BUS"],
        current_segment_index=0,
        progress=0.0
    ),
    "BIKE_06": Vehicle(
        id="BIKE_06",
        type="bike",
        coords=Coordinates(lat=12.9195, lon=80.0950),
        status="en_route",
        route=["NODE_TCC", "NODE_RES", "NODE_MKT", "NODE_TCC"],
        current_segment_index=0,
        progress=0.0
    ),
    "BIKE_07": Vehicle(
        id="BIKE_07",
        type="bike",
        coords=Coordinates(lat=12.9241, lon=80.0965),
        status="en_route",
        route=["NODE_MKT", "NODE_COM", "NODE_STN", "NODE_MKT"],
        current_segment_index=0,
        progress=0.0
    ),
    "BIKE_08": Vehicle(
        id="BIKE_08",
        type="bike",
        coords=Coordinates(lat=12.9220, lon=80.0990),
        status="en_route",
        route=["NODE_RES", "NODE_TCC", "NODE_MKT", "NODE_RES"],
        current_segment_index=0,
        progress=0.0
    ),
    "BIKE_09": Vehicle(
        id="BIKE_09",
        type="bike",
        coords=Coordinates(lat=12.9248, lon=80.1010),
        status="en_route",
        route=["NODE_COM", "NODE_STN", "NODE_BUS", "NODE_COM"],
        current_segment_index=0,
        progress=0.0
    ),
    "BIKE_10": Vehicle(
        id="BIKE_10",
        type="bike",
        coords=Coordinates(lat=12.9309, lon=80.0973),
        status="en_route",
        route=["NODE_STN", "NODE_MKT", "NODE_RES", "NODE_STN"],
        current_segment_index=0,
        progress=0.0
    ),
    
    # === CARS (Regular traffic) - 12 cars with varied routes ===
    "CAR_01": Vehicle(
        id="CAR_01",
        type="car",
        coords=Coordinates(lat=12.9309, lon=80.0973),
        status="en_route",
        route=["NODE_STN", "NODE_BUS", "NODE_COM", "NODE_STN"],
        current_segment_index=0,
        progress=0.0
    ),
    "CAR_02": Vehicle(
        id="CAR_02",
        type="car",
        coords=Coordinates(lat=12.9255, lon=80.0983),
        status="en_route",
        route=["NODE_BUS", "NODE_MKT", "NODE_RES", "NODE_BUS"],
        current_segment_index=0,
        progress=0.0
    ),
    "CAR_03": Vehicle(
        id="CAR_03",
        type="car",
        coords=Coordinates(lat=12.9220, lon=80.0990),
        status="en_route",
        route=["NODE_RES", "NODE_COM", "NODE_BUS", "NODE_RES"],
        current_segment_index=0,
        progress=0.0
    ),
    "CAR_04": Vehicle(
        id="CAR_04",
        type="car",
        coords=Coordinates(lat=12.9241, lon=80.0965),
        status="en_route",
        route=["NODE_MKT", "NODE_TCC", "NODE_RES", "NODE_MKT"],
        current_segment_index=0,
        progress=0.0
    ),
    "CAR_05": Vehicle(
        id="CAR_05",
        type="car",
        coords=Coordinates(lat=12.9248, lon=80.1010),
        status="en_route",
        route=["NODE_COM", "NODE_MKT", "NODE_BUS", "NODE_COM"],
        current_segment_index=0,
        progress=0.0
    ),
    "CAR_06": Vehicle(
        id="CAR_06",
        type="car",
        coords=Coordinates(lat=12.9195, lon=80.0950),
        status="en_route",
        route=["NODE_TCC", "NODE_MKT", "NODE_STN", "NODE_TCC"],
        current_segment_index=0,
        progress=0.0
    ),
    "CAR_07": Vehicle(
        id="CAR_07",
        type="car",
        coords=Coordinates(lat=12.9309, lon=80.0973),
        status="en_route",
        route=["NODE_STN", "NODE_RES", "NODE_COM", "NODE_STN"],
        current_segment_index=0,
        progress=0.0
    ),
    "CAR_08": Vehicle(
        id="CAR_08",
        type="car",
        coords=Coordinates(lat=12.9255, lon=80.0983),
        status="en_route",
        route=["NODE_BUS", "NODE_COM", "NODE_STN", "NODE_BUS"],
        current_segment_index=0,
        progress=0.0
    ),
    "CAR_09": Vehicle(
        id="CAR_09",
        type="car",
        coords=Coordinates(lat=12.9220, lon=80.0990),
        status="en_route",
        route=["NODE_RES", "NODE_MKT", "NODE_TCC", "NODE_RES"],
        current_segment_index=0,
        progress=0.0
    ),
    "CAR_10": Vehicle(
        id="CAR_10",
        type="car",
        coords=Coordinates(lat=12.9241, lon=80.0965),
        status="en_route",
        route=["NODE_MKT", "NODE_BUS", "NODE_STN", "NODE_MKT"],
        current_segment_index=0,
        progress=0.0
    ),
    "CAR_11": Vehicle(
        id="CAR_11",
        type="car",
        coords=Coordinates(lat=12.9248, lon=80.1010),
        status="en_route",
        route=["NODE_COM", "NODE_RES", "NODE_TCC", "NODE_COM"],
        current_segment_index=0,
        progress=0.0
    ),
    "CAR_12": Vehicle(
        id="CAR_12",
        type="car",
        coords=Coordinates(lat=12.9195, lon=80.0950),
        status="en_route",
        route=["NODE_TCC", "NODE_RES", "NODE_COM", "NODE_TCC"],
        current_segment_index=0,
        progress=0.0
    ),
}
