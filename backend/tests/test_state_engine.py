"""
Comprehensive tests for StateEngine module
Tests CV queue processing, density computation, congestion propagation, and risk scoring
"""
import pytest
import time
import sys
import os
from queue import Queue
from unittest.mock import Mock, MagicMock
from pathlib import Path

# Add backend to path and import directly
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

# Import modules directly without triggering __init__.py
import importlib.util

# Load state_engine module directly
state_engine_path = backend_path / "simulation" / "state_engine.py"
spec = importlib.util.spec_from_file_location("state_engine", state_engine_path)
state_engine_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(state_engine_module)
StateEngine = state_engine_module.StateEngine

# Import schemas normally
from models.schemas import (
    CVFrame, RoadSegment, DensityLevel, Violation, ViolationType, BoundingBox
)


# Fixtures

@pytest.fixture
def road_graph():
    """Create sample road graph for testing"""
    return {
        "ROAD_A": ["ROAD_B", "ROAD_C"],
        "ROAD_B": ["ROAD_A", "ROAD_D"],
        "ROAD_C": ["ROAD_A"],
        "ROAD_D": ["ROAD_B"]
    }


@pytest.fixture
def state_engine(road_graph):
    """Create StateEngine instance for testing"""
    return StateEngine(road_graph)


@pytest.fixture
def sample_roads(road_graph):
    """Create sample road segments"""
    from models.schemas import Coordinates
    roads = {}
    for road_id in road_graph.keys():
        roads[road_id] = RoadSegment(
            id=road_id,
            from_node="NODE_A",
            to_node="NODE_B",
            coords=[Coordinates(lat=12.92, lon=80.10)],
            base_travel_time=5.0,
            current_travel_time=5.0,
            congestion_level=0.3,
            vehicle_count=0,
            cv_vehicle_count=None,
            has_cv_data=False,
            recent_violation_count=0,
            ml_congestion_prob=0.0,
            ml_violation_prob=0.0
        )
    return roads


@pytest.fixture
def sample_cv_frame():
    """Create sample CVFrame for testing"""
    import numpy as np
    return CVFrame(
        frame_number=1,
        timestamp=time.time(),
        annotated_frame=np.zeros((480, 640, 3), dtype=np.uint8),
        detections=[
            BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car")
        ],
        violations=[],
        vehicle_count=5,
        road_id="ROAD_A"
    )


# Test 3.2.2: Test process_cv_queue() drains all frames

def test_process_cv_queue_drains_all_frames(state_engine, sample_roads, sample_cv_frame):
    """Test process_cv_queue drains all frames from queue"""
    cv_queue = Queue(maxsize=10)
    
    # Enqueue multiple frames
    for i in range(5):
        frame = sample_cv_frame
        frame.frame_number = i + 1
        frame.vehicle_count = i + 3
        cv_queue.put(frame)
    
    # Process queue
    state_engine.process_cv_queue(cv_queue, sample_roads)
    
    # Queue should be empty
    assert cv_queue.empty()


def test_process_cv_queue_non_blocking(state_engine, sample_roads):
    """Test process_cv_queue is non-blocking when queue is empty"""
    cv_queue = Queue(maxsize=10)
    
    # Process empty queue (should not block)
    start_time = time.time()
    state_engine.process_cv_queue(cv_queue, sample_roads)
    elapsed = time.time() - start_time
    
    # Should return immediately
    assert elapsed < 0.1


def test_process_cv_queue_handles_multiple_roads(state_engine, sample_roads, sample_cv_frame):
    """Test process_cv_queue handles frames from multiple roads"""
    cv_queue = Queue(maxsize=10)
    
    # Enqueue frames for different roads
    for road_id in ["ROAD_A", "ROAD_B", "ROAD_C"]:
        import copy
        frame = copy.deepcopy(sample_cv_frame)
        frame.road_id = road_id
        frame.vehicle_count = 10
        cv_queue.put(frame)
    
    state_engine.process_cv_queue(cv_queue, sample_roads)
    
    # All roads should have CV data
    assert sample_roads["ROAD_A"].has_cv_data == True
    assert sample_roads["ROAD_B"].has_cv_data == True
    assert sample_roads["ROAD_C"].has_cv_data == True


# Test 3.2.3: Test cv_vehicle_count updates correctly

def test_cv_vehicle_count_updates_correctly(state_engine, sample_roads, sample_cv_frame):
    """Test cv_vehicle_count updates with latest frame data"""
    cv_queue = Queue(maxsize=10)
    
    # Enqueue frame with vehicle count
    frame = sample_cv_frame
    frame.vehicle_count = 15
    cv_queue.put(frame)
    
    state_engine.process_cv_queue(cv_queue, sample_roads)
    
    # Road should have updated vehicle count
    assert sample_roads["ROAD_A"].cv_vehicle_count == 15
    assert sample_roads["ROAD_A"].has_cv_data == True


def test_cv_vehicle_count_uses_latest_frame(state_engine, sample_roads, sample_cv_frame):
    """Test cv_vehicle_count uses latest frame when multiple frames enqueued"""
    cv_queue = Queue(maxsize=10)
    
    # Enqueue multiple frames with different counts
    for count in [5, 10, 15, 8]:
        frame = sample_cv_frame
        frame.vehicle_count = count
        cv_queue.put(frame)
    
    state_engine.process_cv_queue(cv_queue, sample_roads)
    
    # Should use latest frame (count=8)
    assert sample_roads["ROAD_A"].cv_vehicle_count == 8


def test_cv_vehicle_count_zero_vehicles(state_engine, sample_roads, sample_cv_frame):
    """Test cv_vehicle_count handles zero vehicles correctly"""
    cv_queue = Queue(maxsize=10)
    
    frame = sample_cv_frame
    frame.vehicle_count = 0
    cv_queue.put(frame)
    
    state_engine.process_cv_queue(cv_queue, sample_roads)
    
    assert sample_roads["ROAD_A"].cv_vehicle_count == 0
    assert sample_roads["ROAD_A"].has_cv_data == True


# Test 3.2.4: Test violation history pruning after 60 seconds

def test_violation_history_pruning_after_60_seconds(state_engine, sample_roads):
    """Test violations older than 60 seconds are pruned"""
    cv_queue = Queue(maxsize=10)
    
    current_time = time.time()
    
    # Create violations with different timestamps
    old_violation = Violation(
        type=ViolationType.SIGNAL_VIOLATION,
        bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car"),
        timestamp=current_time - 70.0,  # 70 seconds ago (should be pruned)
        road_id="ROAD_A",
        severity=0.8
    )
    
    recent_violation = Violation(
        type=ViolationType.SIGNAL_VIOLATION,
        bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car"),
        timestamp=current_time - 30.0,  # 30 seconds ago (should be kept)
        road_id="ROAD_A",
        severity=0.8
    )
    
    # Add violations to history
    state_engine.violation_history["ROAD_A"] = [old_violation, recent_violation]
    
    # Prune violations
    state_engine._prune_violation_history(sample_roads)
    
    # Only recent violation should remain
    assert len(state_engine.violation_history["ROAD_A"]) == 1
    assert state_engine.violation_history["ROAD_A"][0].timestamp == recent_violation.timestamp
    assert sample_roads["ROAD_A"].recent_violation_count == 1


def test_violation_history_keeps_recent_violations(state_engine, sample_roads):
    """Test violations within 60 seconds are kept"""
    current_time = time.time()
    
    # Create recent violations
    violations = []
    for i in range(5):
        violation = Violation(
            type=ViolationType.SIGNAL_VIOLATION,
            bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car"),
            timestamp=current_time - (i * 10.0),  # 0, 10, 20, 30, 40 seconds ago
            road_id="ROAD_A",
            severity=0.8
        )
        violations.append(violation)
    
    state_engine.violation_history["ROAD_A"] = violations
    
    state_engine._prune_violation_history(sample_roads)
    
    # All violations should remain (all within 60 seconds)
    assert len(state_engine.violation_history["ROAD_A"]) == 5
    assert sample_roads["ROAD_A"].recent_violation_count == 5


def test_violation_history_updates_road_count(state_engine, sample_roads):
    """Test violation history pruning updates road.recent_violation_count"""
    current_time = time.time()
    
    # Mix of old and recent violations
    violations = [
        Violation(
            type=ViolationType.SIGNAL_VIOLATION,
            bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car"),
            timestamp=current_time - 70.0,
            road_id="ROAD_A",
            severity=0.8
        ),
        Violation(
            type=ViolationType.SIGNAL_VIOLATION,
            bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car"),
            timestamp=current_time - 30.0,
            road_id="ROAD_A",
            severity=0.8
        ),
        Violation(
            type=ViolationType.SIGNAL_VIOLATION,
            bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car"),
            timestamp=current_time - 10.0,
            road_id="ROAD_A",
            severity=0.8
        )
    ]
    
    state_engine.violation_history["ROAD_A"] = violations
    
    state_engine._prune_violation_history(sample_roads)
    
    # Should have 2 recent violations
    assert sample_roads["ROAD_A"].recent_violation_count == 2


# Test 3.2.5: Test compute_density_override() with 0, 10, 20+ vehicles

def test_compute_density_override_zero_vehicles(state_engine, sample_roads):
    """Test compute_density_override returns 0.0 for zero vehicles"""
    road = sample_roads["ROAD_A"]
    
    congestion = state_engine.compute_density_override(road, 0)
    
    assert congestion == 0.0


def test_compute_density_override_ten_vehicles(state_engine, sample_roads):
    """Test compute_density_override returns 0.5 for 10 vehicles"""
    road = sample_roads["ROAD_A"]
    
    congestion = state_engine.compute_density_override(road, 10)
    
    # 10 vehicles → 10/20 = 0.5
    assert congestion == 0.5


def test_compute_density_override_twenty_plus_vehicles(state_engine, sample_roads):
    """Test compute_density_override returns 1.0 for 20+ vehicles"""
    road = sample_roads["ROAD_A"]
    
    # Test 20 vehicles
    congestion_20 = state_engine.compute_density_override(road, 20)
    assert congestion_20 == 1.0
    
    # Test 30 vehicles (should cap at 1.0)
    congestion_30 = state_engine.compute_density_override(road, 30)
    assert congestion_30 == 1.0


def test_compute_density_override_linear_interpolation(state_engine, sample_roads):
    """Test compute_density_override uses linear interpolation"""
    road = sample_roads["ROAD_A"]
    
    # Test various vehicle counts
    test_cases = [
        (0, 0.0),
        (5, 0.25),
        (10, 0.5),
        (15, 0.75),
        (20, 1.0)
    ]
    
    for vehicle_count, expected_congestion in test_cases:
        congestion = state_engine.compute_density_override(road, vehicle_count)
        assert abs(congestion - expected_congestion) < 0.01


# Test 3.2.6: Test classify_density() thresholds (0.3, 0.7)

def test_classify_density_low(state_engine):
    """Test classify_density returns LOW for congestion < 0.3"""
    result = state_engine.classify_density(0.0)
    assert result.value == "low"
    result = state_engine.classify_density(0.1)
    assert result.value == "low"
    result = state_engine.classify_density(0.29)
    assert result.value == "low"


def test_classify_density_medium(state_engine):
    """Test classify_density returns MEDIUM for 0.3 <= congestion < 0.7"""
    result = state_engine.classify_density(0.3)
    assert result.value == "medium"
    result = state_engine.classify_density(0.5)
    assert result.value == "medium"
    result = state_engine.classify_density(0.69)
    assert result.value == "medium"


def test_classify_density_high(state_engine):
    """Test classify_density returns HIGH for congestion >= 0.7"""
    result = state_engine.classify_density(0.7)
    assert result.value == "high"
    result = state_engine.classify_density(0.85)
    assert result.value == "high"
    result = state_engine.classify_density(1.0)
    assert result.value == "high"


def test_classify_density_boundary_values(state_engine):
    """Test classify_density at exact boundary values"""
    # Test exact boundaries
    result = state_engine.classify_density(0.3)
    assert result.value == "medium"
    result = state_engine.classify_density(0.7)
    assert result.value == "high"
    
    # Test just below boundaries
    result = state_engine.classify_density(0.299)
    assert result.value == "low"
    result = state_engine.classify_density(0.699)
    assert result.value == "medium"


# Test 3.2.7: Test propagate_congestion() with HIGH congestion

def test_propagate_congestion_with_high_congestion(state_engine, sample_roads):
    """Test congestion propagates to adjacent roads when source >= 0.7"""
    # Set ROAD_A to HIGH congestion
    sample_roads["ROAD_A"].congestion_level = 0.8
    
    # Set adjacent roads to LOW congestion
    sample_roads["ROAD_B"].congestion_level = 0.2
    sample_roads["ROAD_C"].congestion_level = 0.2
    
    state_engine.propagate_congestion(sample_roads)
    
    # Adjacent roads should have increased congestion
    assert sample_roads["ROAD_B"].congestion_level > 0.2
    assert sample_roads["ROAD_C"].congestion_level > 0.2


def test_propagate_congestion_spillover_multiplier(state_engine, sample_roads):
    """Test congestion propagation uses 1.2× spillover multiplier"""
    # Set ROAD_A to HIGH congestion (0.8)
    sample_roads["ROAD_A"].congestion_level = 0.8
    sample_roads["ROAD_B"].congestion_level = 0.0
    
    state_engine.propagate_congestion(sample_roads)
    
    # Spillover = 0.8 * 1.2 = 0.96
    # Additional congestion = 0.96 * 0.5 = 0.48
    # New congestion = 0.0 + 0.48 = 0.48
    expected_congestion = 0.48
    assert abs(sample_roads["ROAD_B"].congestion_level - expected_congestion) < 0.01


def test_propagate_congestion_multiple_sources(state_engine, sample_roads):
    """Test congestion propagation from multiple high-congestion roads"""
    # Set multiple roads to HIGH congestion
    sample_roads["ROAD_A"].congestion_level = 0.8
    sample_roads["ROAD_D"].congestion_level = 0.9
    
    # ROAD_B is adjacent to both ROAD_A and ROAD_D
    sample_roads["ROAD_B"].congestion_level = 0.0
    
    state_engine.propagate_congestion(sample_roads)
    
    # ROAD_B should receive spillover from both sources
    # Should be higher than single source
    assert sample_roads["ROAD_B"].congestion_level > 0.48


# Test 3.2.8: Test no propagation with LOW/MEDIUM congestion

def test_no_propagation_with_low_congestion(state_engine, sample_roads):
    """Test no congestion propagation when source < 0.7 (LOW)"""
    # Set ROAD_A to LOW congestion
    sample_roads["ROAD_A"].congestion_level = 0.2
    
    # Set adjacent roads
    initial_congestion_b = 0.3
    initial_congestion_c = 0.4
    sample_roads["ROAD_B"].congestion_level = initial_congestion_b
    sample_roads["ROAD_C"].congestion_level = initial_congestion_c
    
    state_engine.propagate_congestion(sample_roads)
    
    # Adjacent roads should NOT have changed
    assert sample_roads["ROAD_B"].congestion_level == initial_congestion_b
    assert sample_roads["ROAD_C"].congestion_level == initial_congestion_c


def test_no_propagation_with_medium_congestion(state_engine, sample_roads):
    """Test no congestion propagation when source < 0.7 (MEDIUM)"""
    # Set ROAD_A to MEDIUM congestion
    sample_roads["ROAD_A"].congestion_level = 0.5
    
    # Set adjacent roads
    initial_congestion_b = 0.3
    initial_congestion_c = 0.4
    sample_roads["ROAD_B"].congestion_level = initial_congestion_b
    sample_roads["ROAD_C"].congestion_level = initial_congestion_c
    
    state_engine.propagate_congestion(sample_roads)
    
    # Adjacent roads should NOT have changed
    assert sample_roads["ROAD_B"].congestion_level == initial_congestion_b
    assert sample_roads["ROAD_C"].congestion_level == initial_congestion_c


def test_no_propagation_at_threshold_boundary(state_engine, sample_roads):
    """Test no propagation at exactly 0.69 (just below threshold)"""
    sample_roads["ROAD_A"].congestion_level = 0.69
    
    initial_congestion_b = 0.3
    sample_roads["ROAD_B"].congestion_level = initial_congestion_b
    
    state_engine.propagate_congestion(sample_roads)
    
    # Should NOT propagate (< 0.7)
    assert sample_roads["ROAD_B"].congestion_level == initial_congestion_b


def test_propagation_at_threshold_boundary(state_engine, sample_roads):
    """Test propagation at exactly 0.7 (at threshold)"""
    sample_roads["ROAD_A"].congestion_level = 0.7
    sample_roads["ROAD_B"].congestion_level = 0.0
    
    state_engine.propagate_congestion(sample_roads)
    
    # Should propagate (>= 0.7)
    assert sample_roads["ROAD_B"].congestion_level > 0.0


# Test 3.2.9: Test congestion capping at 1.0

def test_congestion_capping_at_one(state_engine, sample_roads):
    """Test congestion is capped at 1.0 after propagation"""
    # Set ROAD_A to HIGH congestion
    sample_roads["ROAD_A"].congestion_level = 1.0
    
    # Set ROAD_B to already high congestion
    sample_roads["ROAD_B"].congestion_level = 0.8
    
    state_engine.propagate_congestion(sample_roads)
    
    # ROAD_B should be capped at 1.0 (not exceed)
    assert sample_roads["ROAD_B"].congestion_level <= 1.0
    assert sample_roads["ROAD_B"].congestion_level == 1.0


def test_congestion_capping_prevents_overflow(state_engine, sample_roads):
    """Test congestion capping prevents values > 1.0"""
    # Set extreme congestion scenario
    sample_roads["ROAD_A"].congestion_level = 1.0
    sample_roads["ROAD_D"].congestion_level = 1.0
    
    # ROAD_B receives spillover from both
    sample_roads["ROAD_B"].congestion_level = 0.9
    
    state_engine.propagate_congestion(sample_roads)
    
    # Should be capped at 1.0 despite multiple sources
    assert sample_roads["ROAD_B"].congestion_level == 1.0


def test_congestion_remains_in_valid_range(state_engine, sample_roads):
    """Test all congestion levels remain in [0.0, 1.0] after propagation"""
    # Set various congestion levels
    sample_roads["ROAD_A"].congestion_level = 0.9
    sample_roads["ROAD_B"].congestion_level = 0.5
    sample_roads["ROAD_C"].congestion_level = 0.8
    sample_roads["ROAD_D"].congestion_level = 0.3
    
    state_engine.propagate_congestion(sample_roads)
    
    # All roads should remain in valid range
    for road in sample_roads.values():
        assert 0.0 <= road.congestion_level <= 1.0


# Test 3.2.10: Test compute_risk_score() with various inputs

def test_compute_risk_score_zero_density_zero_violations(state_engine, sample_roads):
    """Test risk score is 0.0 with zero density and zero violations"""
    road = sample_roads["ROAD_A"]
    road.congestion_level = 0.0
    road.recent_violation_count = 0
    
    risk_score = state_engine.compute_risk_score(road)
    
    assert risk_score == 0.0


def test_compute_risk_score_high_density_zero_violations(state_engine, sample_roads):
    """Test risk score with high density but zero violations"""
    road = sample_roads["ROAD_A"]
    road.congestion_level = 1.0
    road.recent_violation_count = 0
    
    risk_score = state_engine.compute_risk_score(road)
    
    # Risk = (1.0 * 0.5 + 0.0 * 0.5) * 100 = 50.0
    assert risk_score == 50.0


def test_compute_risk_score_zero_density_high_violations(state_engine, sample_roads):
    """Test risk score with zero density but high violations"""
    road = sample_roads["ROAD_A"]
    road.congestion_level = 0.0
    road.recent_violation_count = 10
    
    risk_score = state_engine.compute_risk_score(road)
    
    # Violation pressure = min(10 / 10.0, 1.0) = 1.0
    # Risk = (0.0 * 0.5 + 1.0 * 0.5) * 100 = 50.0
    assert risk_score == 50.0


def test_compute_risk_score_high_density_high_violations(state_engine, sample_roads):
    """Test risk score with high density and high violations"""
    road = sample_roads["ROAD_A"]
    road.congestion_level = 1.0
    road.recent_violation_count = 10
    
    risk_score = state_engine.compute_risk_score(road)
    
    # Risk = (1.0 * 0.5 + 1.0 * 0.5) * 100 = 100.0
    assert risk_score == 100.0


def test_compute_risk_score_medium_values(state_engine, sample_roads):
    """Test risk score with medium density and violations"""
    road = sample_roads["ROAD_A"]
    road.congestion_level = 0.5
    road.recent_violation_count = 5
    
    risk_score = state_engine.compute_risk_score(road)
    
    # Violation pressure = min(5 / 10.0, 1.0) = 0.5
    # Risk = (0.5 * 0.5 + 0.5 * 0.5) * 100 = 50.0
    assert risk_score == 50.0


def test_compute_risk_score_violation_pressure_capped(state_engine, sample_roads):
    """Test violation pressure is capped at 1.0"""
    road = sample_roads["ROAD_A"]
    road.congestion_level = 0.0
    road.recent_violation_count = 50  # Very high (should cap at 1.0)
    
    risk_score = state_engine.compute_risk_score(road)
    
    # Violation pressure = min(50 / 10.0, 1.0) = 1.0
    # Risk = (0.0 * 0.5 + 1.0 * 0.5) * 100 = 50.0
    assert risk_score == 50.0


def test_compute_risk_score_equal_weighting(state_engine, sample_roads):
    """Test risk score uses equal weighting (50% density, 50% violations)"""
    road = sample_roads["ROAD_A"]
    
    # Test case 1: High density, low violations
    road.congestion_level = 1.0
    road.recent_violation_count = 0
    risk_high_density = state_engine.compute_risk_score(road)
    
    # Test case 2: Low density, high violations
    road.congestion_level = 0.0
    road.recent_violation_count = 10
    risk_high_violations = state_engine.compute_risk_score(road)
    
    # Both should have same risk score (50.0) due to equal weighting
    assert risk_high_density == risk_high_violations == 50.0


# Test 3.2.11: Test risk_score bounds [0.0, 100.0]

def test_risk_score_minimum_bound(state_engine, sample_roads):
    """Test risk score minimum is 0.0"""
    road = sample_roads["ROAD_A"]
    road.congestion_level = 0.0
    road.recent_violation_count = 0
    
    risk_score = state_engine.compute_risk_score(road)
    
    assert risk_score >= 0.0
    assert risk_score == 0.0


def test_risk_score_maximum_bound(state_engine, sample_roads):
    """Test risk score maximum is 100.0"""
    road = sample_roads["ROAD_A"]
    road.congestion_level = 1.0
    road.recent_violation_count = 100  # Very high
    
    risk_score = state_engine.compute_risk_score(road)
    
    assert risk_score <= 100.0
    assert risk_score == 100.0


def test_risk_score_always_in_valid_range(state_engine, sample_roads):
    """Test risk score always in [0.0, 100.0] for various inputs"""
    road = sample_roads["ROAD_A"]
    
    # Test various combinations
    test_cases = [
        (0.0, 0),
        (0.3, 3),
        (0.5, 5),
        (0.7, 7),
        (1.0, 10),
        (0.8, 15),
        (0.2, 20)
    ]
    
    for congestion, violations in test_cases:
        road.congestion_level = congestion
        road.recent_violation_count = violations
        
        risk_score = state_engine.compute_risk_score(road)
        
        assert 0.0 <= risk_score <= 100.0


def test_risk_score_monotonic_with_density(state_engine, sample_roads):
    """Test risk score increases monotonically with density (violations constant)"""
    road = sample_roads["ROAD_A"]
    road.recent_violation_count = 5
    
    prev_risk = 0.0
    for congestion in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
        road.congestion_level = congestion
        risk_score = state_engine.compute_risk_score(road)
        
        # Risk should increase or stay same
        assert risk_score >= prev_risk
        prev_risk = risk_score


def test_risk_score_monotonic_with_violations(state_engine, sample_roads):
    """Test risk score increases monotonically with violations (density constant)"""
    road = sample_roads["ROAD_A"]
    road.congestion_level = 0.5
    
    prev_risk = 0.0
    for violations in [0, 2, 4, 6, 8, 10]:
        road.recent_violation_count = violations
        risk_score = state_engine.compute_risk_score(road)
        
        # Risk should increase or stay same
        assert risk_score >= prev_risk
        prev_risk = risk_score


# Integration tests

def test_full_state_engine_workflow(state_engine, sample_roads, sample_cv_frame):
    """Test complete state engine workflow: queue → density → propagation → risk"""
    cv_queue = Queue(maxsize=10)
    
    # Enqueue CV frames with violations
    for i in range(3):
        frame = sample_cv_frame
        frame.road_id = "ROAD_A"
        frame.vehicle_count = 15
        frame.violations = [
            Violation(
                type=ViolationType.SIGNAL_VIOLATION,
                bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car"),
                timestamp=time.time(),
                road_id="ROAD_A",
                severity=0.8
            )
        ]
        cv_queue.put(frame)
    
    # Process queue
    state_engine.process_cv_queue(cv_queue, sample_roads)
    
    # Compute density override
    road_a = sample_roads["ROAD_A"]
    road_a.congestion_level = state_engine.compute_density_override(road_a, road_a.cv_vehicle_count)
    
    # Classify density
    density_level = state_engine.classify_density(road_a.congestion_level)
    
    # Propagate congestion
    state_engine.propagate_congestion(sample_roads)
    
    # Compute risk scores
    for road in sample_roads.values():
        risk_score = state_engine.compute_risk_score(road)
        assert 0.0 <= risk_score <= 100.0
    
    # Verify results
    assert road_a.has_cv_data == True
    assert road_a.cv_vehicle_count == 15
    assert road_a.recent_violation_count == 3
    assert 0.0 <= road_a.congestion_level <= 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
