"""
Unit tests for alert generation system
"""
import pytest
from datetime import datetime
from models.schemas import WasteBin, RoadSegment, Vehicle, Node, Coordinates, Alert
from simulation.alerts import generateAlerts, limitAlertHistory


def test_overflow_warning_alert_generation():
    """Test that overflow warning alerts are generated when time_to_overflow < 15 minutes"""
    # Create bins with different time_to_overflow values
    bins = [
        WasteBin(
            id="BIN_01",
            node_id="NODE_STN",
            coords=Coordinates(lat=12.93, lon=80.09),
            capacity=100.0,
            fill_level=90.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0,
            time_to_overflow=10.0,  # Should generate alert
            status="critical",
            last_collection=datetime.now()
        ),
        WasteBin(
            id="BIN_02",
            node_id="NODE_BUS",
            coords=Coordinates(lat=12.92, lon=80.09),
            capacity=100.0,
            fill_level=50.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0,
            time_to_overflow=30.0,  # Should NOT generate alert
            status="normal",
            last_collection=datetime.now()
        ),
        WasteBin(
            id="BIN_03",
            node_id="NODE_MKT",
            coords=Coordinates(lat=12.92, lon=80.10),
            capacity=100.0,
            fill_level=95.0,
            base_fill_rate=2.0,
            current_fill_rate=2.0,
            time_to_overflow=2.5,  # Should generate critical alert
            status="critical",
            last_collection=datetime.now()
        )
    ]
    
    nodes_dict = {
        "NODE_STN": Node(id="NODE_STN", name="Railway Station", coords=Coordinates(lat=12.93, lon=80.09), type="station", time_multiplier={}),
        "NODE_BUS": Node(id="NODE_BUS", name="Bus Stand", coords=Coordinates(lat=12.92, lon=80.09), type="bus_stand", time_multiplier={}),
        "NODE_MKT": Node(id="NODE_MKT", name="Market", coords=Coordinates(lat=12.92, lon=80.10), type="market", time_multiplier={})
    }
    
    alerts = generateAlerts(
        bins=bins,
        roads=[],
        vehicles=[],
        nodes_dict=nodes_dict,
        timestamp=datetime.now()
    )
    
    # Should generate 2 alerts (BIN_01 and BIN_03)
    overflow_alerts = [a for a in alerts if a.type == "overflow_warning"]
    assert len(overflow_alerts) == 2
    
    # Check that alerts have correct entity_ids
    alert_bin_ids = {a.entity_id for a in overflow_alerts}
    assert "BIN_01" in alert_bin_ids
    assert "BIN_03" in alert_bin_ids
    assert "BIN_02" not in alert_bin_ids
    
    # Check severity levels
    bin_03_alert = next(a for a in overflow_alerts if a.entity_id == "BIN_03")
    assert bin_03_alert.severity == "critical"  # < 5 minutes
    
    bin_01_alert = next(a for a in overflow_alerts if a.entity_id == "BIN_01")
    assert bin_01_alert.severity == "high"  # < 10 minutes


def test_traffic_jam_alert_generation():
    """Test that traffic jam alerts are generated when congestion > 0.8"""
    roads = [
        RoadSegment(
            id="ROAD_01",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[Coordinates(lat=12.93, lon=80.09), Coordinates(lat=12.92, lon=80.09)],
            base_travel_time=5.0,
            congestion_level=0.85,  # Should generate alert
            current_travel_time=12.5,
            vehicle_count=8
        ),
        RoadSegment(
            id="ROAD_02",
            from_node="NODE_B",
            to_node="NODE_C",
            coords=[Coordinates(lat=12.92, lon=80.09), Coordinates(lat=12.91, lon=80.09)],
            base_travel_time=5.0,
            congestion_level=0.5,  # Should NOT generate alert
            current_travel_time=7.5,
            vehicle_count=3
        ),
        RoadSegment(
            id="ROAD_03",
            from_node="NODE_C",
            to_node="NODE_D",
            coords=[Coordinates(lat=12.91, lon=80.09), Coordinates(lat=12.91, lon=80.10)],
            base_travel_time=5.0,
            congestion_level=0.95,  # Should generate critical alert
            current_travel_time=14.5,
            vehicle_count=10
        )
    ]
    
    # Previous congestion levels (all below threshold)
    previous_congestion = {
        "ROAD_01": 0.7,  # Crossed threshold
        "ROAD_02": 0.4,  # Did not cross
        "ROAD_03": 0.75  # Crossed threshold
    }
    
    alerts = generateAlerts(
        bins=[],
        roads=roads,
        vehicles=[],
        nodes_dict={},
        timestamp=datetime.now(),
        previous_road_congestion=previous_congestion
    )
    
    # Should generate 2 alerts (ROAD_01 and ROAD_03)
    traffic_alerts = [a for a in alerts if a.type == "traffic_jam"]
    assert len(traffic_alerts) == 2
    
    # Check that alerts have correct entity_ids
    alert_road_ids = {a.entity_id for a in traffic_alerts}
    assert "ROAD_01" in alert_road_ids
    assert "ROAD_03" in alert_road_ids
    assert "ROAD_02" not in alert_road_ids
    
    # Check severity levels
    road_03_alert = next(a for a in traffic_alerts if a.entity_id == "ROAD_03")
    assert road_03_alert.severity == "critical"  # >= 0.95


def test_emergency_delay_alert_generation():
    """Test that emergency delay alerts are generated when emergency vehicle delayed by congestion"""
    roads = [
        RoadSegment(
            id="ROAD_01",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[Coordinates(lat=12.93, lon=80.09), Coordinates(lat=12.92, lon=80.09)],
            base_travel_time=5.0,
            congestion_level=0.85,  # High congestion
            current_travel_time=12.5,
            vehicle_count=8
        ),
        RoadSegment(
            id="ROAD_02",
            from_node="NODE_B",
            to_node="NODE_C",
            coords=[Coordinates(lat=12.92, lon=80.09), Coordinates(lat=12.91, lon=80.09)],
            base_travel_time=5.0,
            congestion_level=0.3,  # Low congestion
            current_travel_time=6.5,
            vehicle_count=2
        )
    ]
    
    vehicles = [
        Vehicle(
            id="EMG_01",
            type="emergency",
            coords=Coordinates(lat=12.93, lon=80.09),
            status="en_route",
            route=["NODE_A", "NODE_B", "NODE_C"],
            current_segment_index=0,  # On ROAD_01 (congested)
            progress=0.5,
            target_bins=None,
            eta=10.0
        ),
        Vehicle(
            id="TRUCK_01",
            type="waste_truck",
            coords=Coordinates(lat=12.92, lon=80.09),
            status="en_route",
            route=["NODE_B", "NODE_C"],
            current_segment_index=0,  # On ROAD_02 (not congested)
            progress=0.3,
            target_bins=["BIN_01"],
            eta=5.0
        )
    ]
    
    alerts = generateAlerts(
        bins=[],
        roads=roads,
        vehicles=vehicles,
        nodes_dict={},
        timestamp=datetime.now()
    )
    
    # Should generate 1 alert (EMG_01 on congested road)
    emergency_alerts = [a for a in alerts if a.type == "emergency_delay"]
    assert len(emergency_alerts) == 1
    
    # Check alert details
    alert = emergency_alerts[0]
    assert alert.entity_id == "EMG_01"
    assert alert.severity == "high"  # congestion 0.85
    assert alert.countdown is not None
    assert alert.countdown > 0


def test_no_alerts_when_conditions_not_met():
    """Test that no alerts are generated when conditions are not met"""
    bins = [
        WasteBin(
            id="BIN_01",
            node_id="NODE_STN",
            coords=Coordinates(lat=12.93, lon=80.09),
            capacity=100.0,
            fill_level=50.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0,
            time_to_overflow=50.0,  # > 15 minutes
            status="normal",
            last_collection=datetime.now()
        )
    ]
    
    roads = [
        RoadSegment(
            id="ROAD_01",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[Coordinates(lat=12.93, lon=80.09), Coordinates(lat=12.92, lon=80.09)],
            base_travel_time=5.0,
            congestion_level=0.5,  # < 0.8
            current_travel_time=7.5,
            vehicle_count=3
        )
    ]
    
    vehicles = [
        Vehicle(
            id="TRUCK_01",
            type="waste_truck",
            coords=Coordinates(lat=12.92, lon=80.09),
            status="idle",
            route=[],
            current_segment_index=0,
            progress=0.0,
            target_bins=None,
            eta=None
        )
    ]
    
    nodes_dict = {
        "NODE_STN": Node(id="NODE_STN", name="Railway Station", coords=Coordinates(lat=12.93, lon=80.09), type="station", time_multiplier={})
    }
    
    alerts = generateAlerts(
        bins=bins,
        roads=roads,
        vehicles=vehicles,
        nodes_dict=nodes_dict,
        timestamp=datetime.now()
    )
    
    # Should generate no alerts
    assert len(alerts) == 0


def test_limit_alert_history():
    """Test that alert history is limited to 50 most recent alerts"""
    # Create 60 alerts with different timestamps
    alerts = []
    base_time = datetime(2024, 1, 1, 10, 0, 0)
    
    for i in range(60):
        alert = Alert(
            id=f"alert_{i}",
            type="overflow_warning",
            severity="medium",
            message=f"Alert {i}",
            entity_id=f"BIN_{i}",
            countdown=10.0,
            timestamp=datetime(2024, 1, 1, 10, i, 0)  # Each alert 1 minute apart
        )
        alerts.append(alert)
    
    # Limit to 50
    limited = limitAlertHistory(alerts, max_alerts=50)
    
    # Should have exactly 50 alerts
    assert len(limited) == 50
    
    # Should keep the most recent 50 (alerts 10-59)
    alert_ids = [a.id for a in limited]
    assert "alert_10" in alert_ids
    assert "alert_59" in alert_ids
    assert "alert_0" not in alert_ids
    assert "alert_9" not in alert_ids


def test_alert_severity_levels():
    """Test that correct severity levels are assigned based on urgency"""
    bins = [
        WasteBin(
            id="BIN_CRITICAL",
            node_id="NODE_STN",
            coords=Coordinates(lat=12.93, lon=80.09),
            capacity=100.0,
            fill_level=98.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0,
            time_to_overflow=2.0,  # < 5 minutes -> critical
            status="critical",
            last_collection=datetime.now()
        ),
        WasteBin(
            id="BIN_HIGH",
            node_id="NODE_BUS",
            coords=Coordinates(lat=12.92, lon=80.09),
            capacity=100.0,
            fill_level=92.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0,
            time_to_overflow=8.0,  # 5-10 minutes -> high
            status="critical",
            last_collection=datetime.now()
        ),
        WasteBin(
            id="BIN_MEDIUM",
            node_id="NODE_MKT",
            coords=Coordinates(lat=12.92, lon=80.10),
            capacity=100.0,
            fill_level=87.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0,
            time_to_overflow=13.0,  # 10-15 minutes -> medium
            status="critical",
            last_collection=datetime.now()
        )
    ]
    
    nodes_dict = {
        "NODE_STN": Node(id="NODE_STN", name="Railway Station", coords=Coordinates(lat=12.93, lon=80.09), type="station", time_multiplier={}),
        "NODE_BUS": Node(id="NODE_BUS", name="Bus Stand", coords=Coordinates(lat=12.92, lon=80.09), type="bus_stand", time_multiplier={}),
        "NODE_MKT": Node(id="NODE_MKT", name="Market", coords=Coordinates(lat=12.92, lon=80.10), type="market", time_multiplier={})
    }
    
    alerts = generateAlerts(
        bins=bins,
        roads=[],
        vehicles=[],
        nodes_dict=nodes_dict,
        timestamp=datetime.now()
    )
    
    # Find each alert
    critical_alert = next(a for a in alerts if a.entity_id == "BIN_CRITICAL")
    high_alert = next(a for a in alerts if a.entity_id == "BIN_HIGH")
    medium_alert = next(a for a in alerts if a.entity_id == "BIN_MEDIUM")
    
    # Check severity levels
    assert critical_alert.severity == "critical"
    assert high_alert.severity == "high"
    assert medium_alert.severity == "medium"


def test_alert_countdown_values():
    """Test that countdown values are correctly set for time-sensitive alerts"""
    bins = [
        WasteBin(
            id="BIN_01",
            node_id="NODE_STN",
            coords=Coordinates(lat=12.93, lon=80.09),
            capacity=100.0,
            fill_level=90.0,
            base_fill_rate=1.0,
            current_fill_rate=1.0,
            time_to_overflow=12.5,
            status="critical",
            last_collection=datetime.now()
        )
    ]
    
    nodes_dict = {
        "NODE_STN": Node(id="NODE_STN", name="Railway Station", coords=Coordinates(lat=12.93, lon=80.09), type="station", time_multiplier={})
    }
    
    alerts = generateAlerts(
        bins=bins,
        roads=[],
        vehicles=[],
        nodes_dict=nodes_dict,
        timestamp=datetime.now()
    )
    
    # Check countdown value
    assert len(alerts) == 1
    alert = alerts[0]
    assert alert.countdown == 12.5
    assert alert.type == "overflow_warning"


def test_traffic_jam_no_duplicate_alerts():
    """Test that traffic jam alerts are only generated when crossing threshold"""
    roads = [
        RoadSegment(
            id="ROAD_01",
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[Coordinates(lat=12.93, lon=80.09), Coordinates(lat=12.92, lon=80.09)],
            base_travel_time=5.0,
            congestion_level=0.85,
            current_travel_time=12.5,
            vehicle_count=8
        )
    ]
    
    # Previous congestion already above threshold
    previous_congestion = {
        "ROAD_01": 0.82  # Already above 0.8
    }
    
    alerts = generateAlerts(
        bins=[],
        roads=roads,
        vehicles=[],
        nodes_dict={},
        timestamp=datetime.now(),
        previous_road_congestion=previous_congestion
    )
    
    # Should NOT generate alert (already above threshold)
    traffic_alerts = [a for a in alerts if a.type == "traffic_jam"]
    assert len(traffic_alerts) == 0
