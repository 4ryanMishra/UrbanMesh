"""
Property Test: Alert History Limit
Validates: Requirement 8.6

Property 12: Alert History Limit
- Alert history must never exceed 50 most recent alerts
"""

import pytest
from hypothesis import given, strategies as st
from datetime import datetime
from models.schemas import Alert, Coordinates
from simulation.alerts import limitAlertHistory

@given(
    num_alerts=st.integers(min_value=51, max_value=200)
)
def test_alert_history_never_exceeds_50(num_alerts):
    """
    Property: Alert history must never exceed 50 alerts
    """
    # Generate many alerts
    alerts = [
        Alert(
            id=f"ALERT_{i}",
            type="overflow_warning",
            severity="medium",
            message=f"Test alert {i}",
            entity_id="BIN_01",
            timestamp=datetime.fromtimestamp(i)
        )
        for i in range(num_alerts)
    ]
    
    # Apply limit
    limited = limitAlertHistory(alerts)
    
    # Assert never exceeds 50
    assert len(limited) <= 50, \
        f"Alert history has {len(limited)} alerts, exceeds limit of 50"


def test_most_recent_alerts_kept():
    """Most recent 50 alerts should be kept, older ones discarded"""
    # Create 100 alerts with increasing timestamps
    alerts = [
        Alert(
            id=f"ALERT_{i}",
            type="overflow_warning",
            severity="medium",
            message=f"Test alert {i}",
            entity_id="BIN_01",
            timestamp=datetime.fromtimestamp(1000000 + i)
        )
        for i in range(100)
    ]
    
    limited = limitAlertHistory(alerts)
    
    # Should have exactly 50
    assert len(limited) == 50
    
    # Should be the most recent (timestamps 50-99)
    timestamps = [a.timestamp.timestamp() for a in limited]
    assert min(timestamps) >= 1000050.0
    assert max(timestamps) == 1000099.0


def test_alert_history_preserves_order():
    """Alert history should preserve chronological order"""
    alerts = [
        Alert(
            id=f"ALERT_{i}",
            type="overflow_warning",
            severity="medium",
            message=f"Test alert {i}",
            entity_id="BIN_01",
            timestamp=datetime.fromtimestamp(1000000 + i)
        )
        for i in range(75)
    ]
    
    limited = limitAlertHistory(alerts)
    
    # Check timestamps are in ascending order
    timestamps = [a.timestamp for a in limited]
    assert timestamps == sorted(timestamps), \
        "Alert history not in chronological order"


def test_alert_history_under_limit_unchanged():
    """If alert count < 50, all alerts should be kept"""
    alerts = [
        Alert(
            id=f"ALERT_{i}",
            type="overflow_warning",
            severity="medium",
            message=f"Test alert {i}",
            entity_id="BIN_01",
            timestamp=datetime.fromtimestamp(1000000 + i)
        )
        for i in range(30)
    ]
    
    limited = limitAlertHistory(alerts)
    
    # All 30 should be kept
    assert len(limited) == 30
    assert limited == alerts


def test_alert_history_exactly_50():
    """If exactly 50 alerts, all should be kept"""
    alerts = [
        Alert(
            id=f"ALERT_{i}",
            type="overflow_warning",
            severity="medium",
            message=f"Test alert {i}",
            entity_id="BIN_01",
            timestamp=datetime.fromtimestamp(1000000 + i)
        )
        for i in range(50)
    ]
    
    limited = limitAlertHistory(alerts)
    
    assert len(limited) == 50
    assert limited == alerts


def test_alert_history_with_mixed_types():
    """Test limit with different alert types"""
    alerts = []
    alert_types = ["overflow_warning", "traffic_jam", "emergency_delay"]
    
    for i in range(100):
        alerts.append(Alert(
            id=f"ALERT_{i}",
            type=alert_types[i % 3],
            severity="medium",
            message=f"Test alert {i}",
            entity_id="BIN_01",
            timestamp=datetime.fromtimestamp(1000000 + i)
        ))
    
    limited = limitAlertHistory(alerts)
    
    # Should have 50 most recent
    assert len(limited) == 50
    
    # Should include mix of types (from most recent 50)
    types_in_limited = set(a.type for a in limited)
    assert len(types_in_limited) > 1, "Should have multiple alert types"


@given(
    batch_size=st.integers(min_value=10, max_value=30)
)
def test_incremental_alert_generation(batch_size):
    """Test that limit works when alerts are added incrementally"""
    all_alerts = []
    
    # Add alerts in batches
    for batch in range(5):
        new_alerts = [
            Alert(
                id=f"ALERT_{batch}_{i}",
                type="overflow_warning",
                severity="medium",
                message=f"Batch {batch} alert {i}",
                entity_id="BIN_01",
                timestamp=datetime.fromtimestamp(1000000 + batch * 100 + i)
            )
            for i in range(batch_size)
        ]
        
        all_alerts.extend(new_alerts)
        all_alerts = limitAlertHistory(all_alerts)
        
        # After each batch, should never exceed 50
        assert len(all_alerts) <= 50
