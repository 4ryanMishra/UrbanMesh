"""
Property Test: Alert Threshold Consistency
Validates: Requirement 3.5

Property 6: Alert Threshold Consistency
- Bins with time_to_overflow < 15 minutes must have corresponding overflow_warning alerts
- Alert severity must match condition criticality
"""

import pytest
from hypothesis import given, strategies as st, assume
from models.schemas import WasteBin, Alert, Coordinates
from simulation.alerts import generateAlerts

@given(
    fill_level=st.floats(min_value=70.0, max_value=99.9),
    fill_rate=st.floats(min_value=0.1, max_value=10.0)
)
def test_bins_near_overflow_always_have_alerts(fill_level, fill_rate):
    """
    Property: Bins with time_to_overflow < 15 min must have overflow_warning alerts
    """
    # Calculate time to overflow
    time_to_overflow = (100.0 - fill_level) / fill_rate
    
    # Only test cases where overflow is imminent
    assume(time_to_overflow < 15.0)
    
    # Create bin with calculated values
    bin_obj = WasteBin(
        id="TEST_BIN",
        node_id="NODE_TEST",
        coords=Coordinates(lat=12.92, lon=80.10),
        fill_level=fill_level,
        base_fill_rate=fill_rate,
        current_fill_rate=fill_rate,
        time_to_overflow=time_to_overflow,
        status="critical" if fill_level > 85 else "warning"
    )
    
    # Generate alerts
    alerts = generateAlerts([bin_obj], [], [], 100.0)
    
    # Find overflow warning alerts for this bin
    overflow_alerts = [
        a for a in alerts 
        if a.type == "overflow_warning" and bin_obj.id in a.message
    ]
    
    # Assert alert exists
    assert len(overflow_alerts) > 0, \
        f"No overflow alert for bin with time_to_overflow={time_to_overflow:.1f} min"
    
    # Verify alert has countdown
    alert = overflow_alerts[0]
    assert alert.countdown is not None
    assert alert.countdown <= 15.0


@given(
    fill_level=st.floats(min_value=85.0, max_value=99.9),
    fill_rate=st.floats(min_value=0.5, max_value=10.0)
)
def test_alert_severity_matches_criticality(fill_level, fill_rate):
    """
    Property: Alert severity must match condition criticality
    - Critical: time_to_overflow < 5 min
    - High: 5-10 min
    - Medium: 10-15 min
    """
    time_to_overflow = (100.0 - fill_level) / fill_rate
    assume(time_to_overflow < 15.0)
    
    bin_obj = WasteBin(
        id="TEST_BIN",
        node_id="NODE_TEST",
        coords=Coordinates(lat=12.92, lon=80.10),
        fill_level=fill_level,
        base_fill_rate=fill_rate,
        current_fill_rate=fill_rate,
        time_to_overflow=time_to_overflow,
        status="critical"
    )
    
    alerts = generateAlerts([bin_obj], [], [], 100.0)
    overflow_alerts = [
        a for a in alerts 
        if a.type == "overflow_warning" and bin_obj.id in a.message
    ]
    
    assert len(overflow_alerts) > 0
    alert = overflow_alerts[0]
    
    # Verify severity matches time to overflow
    if time_to_overflow < 5.0:
        assert alert.severity == "critical", \
            f"Expected CRITICAL for {time_to_overflow:.1f} min, got {alert.severity}"
    elif time_to_overflow < 10.0:
        assert alert.severity == "high", \
            f"Expected HIGH for {time_to_overflow:.1f} min, got {alert.severity}"
    else:  # 10-15 min
        assert alert.severity == "medium", \
            f"Expected MEDIUM for {time_to_overflow:.1f} min, got {alert.severity}"


def test_no_alert_when_overflow_not_imminent():
    """Bins with time_to_overflow > 15 min should not have overflow alerts"""
    bin_obj = WasteBin(
        id="TEST_BIN",
        node_id="NODE_TEST",
        coords=Coordinates(lat=12.92, lon=80.10),
        fill_level=50.0,
        base_fill_rate=1.0,
        current_fill_rate=1.0,  # 50 minutes to overflow
        time_to_overflow=50.0,
        status="normal"
    )
    
    alerts = generateAlerts([bin_obj], [], [], 100.0)
    overflow_alerts = [
        a for a in alerts 
        if a.type == "overflow_warning" and bin_obj.id in a.message
    ]
    
    assert len(overflow_alerts) == 0, \
        "Should not generate alert when overflow > 15 min away"


def test_multiple_bins_all_get_alerts():
    """Multiple critical bins should all get alerts"""
    bins = [
        WasteBin(
            id=f"BIN_{i}",
            node_id="NODE_TEST",
            coords=Coordinates(lat=12.92, lon=80.10),
            fill_level=90.0,
            base_fill_rate=2.0,
            current_fill_rate=2.0,  # 5 minutes to overflow
            time_to_overflow=5.0,
            status="critical"
        )
        for i in range(5)
    ]
    
    alerts = generateAlerts(bins, [], [], 100.0)
    overflow_alerts = [a for a in alerts if a.type == "overflow_warning"]
    
    # Should have one alert per bin
    assert len(overflow_alerts) == 5, \
        f"Expected 5 alerts for 5 critical bins, got {len(overflow_alerts)}"
    
    # All should be critical severity
    for alert in overflow_alerts:
        assert alert.severity == "critical"


def test_alert_countdown_accuracy():
    """Alert countdown should match bin's time_to_overflow"""
    test_cases = [
        (95.0, 5.0, 1.0),   # 1 min to overflow
        (90.0, 2.0, 5.0),   # 5 min to overflow
        (85.0, 1.5, 10.0),  # 10 min to overflow
        (80.0, 2.0, 10.0),  # 10 min to overflow
    ]
    
    for fill_level, fill_rate, expected_time in test_cases:
        bin_obj = WasteBin(
            id="TEST_BIN",
            node_id="NODE_TEST",
            coords=Coordinates(lat=12.92, lon=80.10),
            fill_level=fill_level,
            base_fill_rate=fill_rate,
            current_fill_rate=fill_rate,
            time_to_overflow=expected_time,
            status="critical"
        )
        
        alerts = generateAlerts([bin_obj], [], [], 100.0)
        overflow_alerts = [
            a for a in alerts 
            if a.type == "overflow_warning" and bin_obj.id in a.message
        ]
        
        assert len(overflow_alerts) > 0
        alert = overflow_alerts[0]
        
        # Countdown should be close to expected time (within 0.1 min tolerance)
        assert abs(alert.countdown - expected_time) < 0.1, \
            f"Expected countdown ~{expected_time} min, got {alert.countdown}"
