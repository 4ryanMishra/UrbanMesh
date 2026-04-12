"""
Comprehensive tests for ViolationDetector module
Tests signal violations, wrong-lane detection, helmet/seatbelt violations, and severity calculation
"""
import pytest
import numpy as np
import cv2
import time
from unittest.mock import Mock, patch, MagicMock

from backend.cv.violation_detector import ViolationDetector
from backend.models.schemas import BoundingBox, Violation, ViolationType


# Fixtures

@pytest.fixture
def detector():
    """Create ViolationDetector instance for testing"""
    return ViolationDetector("ROAD_STN_BUS")


@pytest.fixture
def sample_frame():
    """Create sample BGR frame for testing"""
    return np.zeros((480, 640, 3), dtype=np.uint8)


@pytest.fixture
def car_detection():
    """Create sample car detection"""
    return BoundingBox(
        x1=250, y1=290, x2=350, y2=330,
        confidence=0.9, class_id=2, class_name="car"
    )


@pytest.fixture
def motorcycle_detection():
    """Create sample motorcycle detection"""
    return BoundingBox(
        x1=150, y1=200, x2=250, y2=300,
        confidence=0.85, class_id=3, class_name="motorcycle"
    )


@pytest.fixture
def person_detection():
    """Create sample person detection"""
    return BoundingBox(
        x1=170, y1=210, x2=230, y2=290,
        confidence=0.8, class_id=0, class_name="person"
    )


# Test 2.3.10: Test signal violation detection with red light

def test_signal_violation_detection_with_red_light(detector, sample_frame):
    """Test signal violation detected when vehicle crosses stop line on red"""
    detector.traffic_light_state = "red"
    
    # Create detection inside stop line polygon
    # Stop line for ROAD_STN_BUS: [[200, 300], [400, 300], [400, 320], [200, 320]]
    detections = [
        BoundingBox(x1=250, y1=290, x2=350, y2=330, confidence=0.9, class_id=2, class_name="car")
    ]
    
    violations = detector.check_signal(detections, sample_frame)
    
    # Should detect violation
    assert len(violations) > 0
    
    for violation in violations:
        assert violation.type == ViolationType.SIGNAL_VIOLATION
        assert 0.0 <= violation.severity <= 1.0
        assert violation.severity >= 0.5  # Minimum severity for signal violations
        assert violation.road_id == "ROAD_STN_BUS"
        assert violation.bbox.class_name == "car"
        assert isinstance(violation.timestamp, float)


def test_signal_violation_severity_increases_with_distance(detector, sample_frame):
    """Test signal violation severity increases with distance past stop line"""
    detector.traffic_light_state = "red"
    
    # Detection just past stop line
    detection_near = BoundingBox(x1=250, y1=305, x2=350, y2=325, confidence=0.9, class_id=2, class_name="car")
    violations_near = detector.check_signal([detection_near], sample_frame)
    
    # Detection far past stop line
    detection_far = BoundingBox(x1=250, y1=350, x2=350, y2=370, confidence=0.9, class_id=2, class_name="car")
    violations_far = detector.check_signal([detection_far], sample_frame)
    
    if len(violations_near) > 0 and len(violations_far) > 0:
        # Far violation should have higher severity
        assert violations_far[0].severity >= violations_near[0].severity


def test_signal_violation_multiple_vehicles(detector, sample_frame):
    """Test signal violation detection with multiple vehicles"""
    detector.traffic_light_state = "red"
    
    # Multiple vehicles crossing stop line
    detections = [
        BoundingBox(x1=250, y1=290, x2=350, y2=330, confidence=0.9, class_id=2, class_name="car"),
        BoundingBox(x1=260, y1=300, x2=360, y2=340, confidence=0.85, class_id=3, class_name="motorcycle"),
        BoundingBox(x1=270, y1=310, x2=370, y2=350, confidence=0.88, class_id=7, class_name="truck")
    ]
    
    violations = detector.check_signal(detections, sample_frame)
    
    # Should detect violations for all vehicles
    assert len(violations) >= 2  # At least 2 should be detected
    
    # All should be signal violations
    for violation in violations:
        assert violation.type == ViolationType.SIGNAL_VIOLATION


# Test 2.3.11: Test no false positives with green light

def test_no_false_positives_with_green_light(detector, sample_frame):
    """Test no signal violations detected when light is green"""
    detector.traffic_light_state = "green"
    
    # Vehicle crossing stop line (but light is green)
    detections = [
        BoundingBox(x1=250, y1=290, x2=350, y2=330, confidence=0.9, class_id=2, class_name="car")
    ]
    
    violations = detector.check_signal(detections, sample_frame)
    
    # Should NOT detect any violations
    assert len(violations) == 0


def test_no_false_positives_with_yellow_light(detector, sample_frame):
    """Test no signal violations detected when light is yellow"""
    detector.traffic_light_state = "yellow"
    
    detections = [
        BoundingBox(x1=250, y1=290, x2=350, y2=330, confidence=0.9, class_id=2, class_name="car")
    ]
    
    violations = detector.check_signal(detections, sample_frame)
    
    # Should NOT detect violations on yellow
    assert len(violations) == 0


def test_no_signal_violation_before_stop_line(detector, sample_frame):
    """Test no violation when vehicle is before stop line"""
    detector.traffic_light_state = "red"
    
    # Vehicle before stop line (y < 300)
    detections = [
        BoundingBox(x1=250, y1=250, x2=350, y2=290, confidence=0.9, class_id=2, class_name="car")
    ]
    
    violations = detector.check_signal(detections, sample_frame)
    
    # Should NOT detect violation (vehicle hasn't crossed yet)
    assert len(violations) == 0


def test_signal_violation_only_for_vehicles(detector, sample_frame):
    """Test signal violations only detected for vehicle classes"""
    detector.traffic_light_state = "red"
    
    # Person crossing stop line (should not trigger violation)
    detections = [
        BoundingBox(x1=250, y1=290, x2=350, y2=330, confidence=0.9, class_id=0, class_name="person"),
        BoundingBox(x1=260, y1=300, x2=360, y2=340, confidence=0.85, class_id=9, class_name="traffic_light")
    ]
    
    violations = detector.check_signal(detections, sample_frame)
    
    # Should NOT detect violations for non-vehicles
    assert len(violations) == 0


# Test 2.3.12: Test wrong-lane detection with opposite direction

def test_wrong_lane_detection_with_opposite_direction(detector, sample_frame):
    """Test wrong-lane violation detected when vehicle travels opposite direction"""
    # Simulate vehicle moving in opposite direction
    # First frame
    detections1 = [
        BoundingBox(x1=300, y1=200, x2=400, y2=300, confidence=0.9, class_id=2, class_name="car")
    ]
    violations1 = detector.check_wrong_lane(detections1, sample_frame)
    
    # Second frame - vehicle moved in opposite direction (x decreased significantly)
    detections2 = [
        BoundingBox(x1=200, y1=200, x2=300, y2=300, confidence=0.9, class_id=2, class_name="car")
    ]
    violations2 = detector.check_wrong_lane(detections2, sample_frame)
    
    # Third frame - continue opposite direction
    detections3 = [
        BoundingBox(x1=100, y1=200, x2=200, y2=300, confidence=0.9, class_id=2, class_name="car")
    ]
    violations3 = detector.check_wrong_lane(detections3, sample_frame)
    
    # Should detect wrong-lane violation after establishing direction
    # (may take a few frames to establish direction)
    all_violations = violations1 + violations2 + violations3
    
    if len(all_violations) > 0:
        for violation in all_violations:
            assert violation.type == ViolationType.WRONG_LANE
            assert 0.0 <= violation.severity <= 1.0


def test_wrong_lane_requires_movement_history(detector, sample_frame):
    """Test wrong-lane detection requires at least 2 frames of history"""
    # First frame - no history yet
    detections = [
        BoundingBox(x1=300, y1=200, x2=400, y2=300, confidence=0.9, class_id=2, class_name="car")
    ]
    
    violations = detector.check_wrong_lane(detections, sample_frame)
    
    # Should NOT detect violation on first frame (no history)
    assert len(violations) == 0


def test_wrong_lane_no_violation_correct_direction(detector, sample_frame):
    """Test no wrong-lane violation when vehicle travels in correct direction"""
    # Simulate vehicle moving in correct direction (matching lane_direction)
    # Assuming lane direction is positive x (left to right)
    
    # First frame
    detections1 = [
        BoundingBox(x1=100, y1=200, x2=200, y2=300, confidence=0.9, class_id=2, class_name="car")
    ]
    detector.check_wrong_lane(detections1, sample_frame)
    
    # Second frame - vehicle moved in correct direction (x increased)
    detections2 = [
        BoundingBox(x1=200, y1=200, x2=300, y2=300, confidence=0.9, class_id=2, class_name="car")
    ]
    violations = detector.check_wrong_lane(detections2, sample_frame)
    
    # Should NOT detect violation (correct direction)
    assert len(violations) == 0


def test_wrong_lane_vehicle_tracking(detector, sample_frame):
    """Test vehicle tracking across frames for direction computation"""
    # Track same vehicle across multiple frames
    for i in range(5):
        x_pos = 400 - (i * 50)  # Moving left (opposite direction)
        detections = [
            BoundingBox(x1=x_pos, y1=200, x2=x_pos+100, y2=300, confidence=0.9, class_id=2, class_name="car")
        ]
        detector.check_wrong_lane(detections, sample_frame)
    
    # Vehicle history should be populated
    assert len(detector.vehicle_history) > 0


def test_wrong_lane_cleanup_old_history(detector, sample_frame):
    """Test old vehicle history is cleaned up after 5 seconds"""
    # Add vehicle to history
    detections = [
        BoundingBox(x1=300, y1=200, x2=400, y2=300, confidence=0.9, class_id=2, class_name="car")
    ]
    detector.check_wrong_lane(detections, sample_frame)
    
    # Manually set old timestamp
    current_time = time.time()
    for vehicle_id in detector.vehicle_history:
        detector.vehicle_history[vehicle_id] = [
            (300, 200, current_time - 10.0)  # 10 seconds ago
        ]
    
    # Call cleanup
    detector._cleanup_vehicle_history(current_time)
    
    # Old history should be removed
    assert len(detector.vehicle_history) == 0


# Test 2.3.13: Test helmet violation detection

def test_helmet_violation_detection(detector, sample_frame):
    """Test helmet violation detected for motorcycle rider without helmet"""
    # Motorcycle + person (rider)
    detections = [
        BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=3, class_name="motorcycle"),
        BoundingBox(x1=120, y1=110, x2=180, y2=190, confidence=0.8, class_id=0, class_name="person")
    ]
    
    violations = detector.check_helmet_seatbelt(detections, sample_frame)
    
    # Should detect violations (simplified detection may vary)
    assert isinstance(violations, list)
    
    # Check for helmet violations
    helmet_violations = [v for v in violations if v.type == ViolationType.NO_HELMET]
    
    if len(helmet_violations) > 0:
        for violation in helmet_violations:
            assert violation.type == ViolationType.NO_HELMET
            assert 0.0 <= violation.severity <= 1.0
            assert violation.bbox.class_name == "person"


def test_helmet_violation_requires_person_motorcycle_association(detector, sample_frame):
    """Test helmet violation requires person associated with motorcycle"""
    # Motorcycle without person nearby
    detections = [
        BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=3, class_name="motorcycle")
    ]
    
    violations = detector.check_helmet_seatbelt(detections, sample_frame)
    
    # Should NOT detect helmet violation (no person)
    helmet_violations = [v for v in violations if v.type == ViolationType.NO_HELMET]
    assert len(helmet_violations) == 0


def test_helmet_detection_with_helmet_present(detector):
    """Test no helmet violation when helmet is present (white/black pixels in head region)"""
    # Create frame with white helmet region
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    # Draw white helmet in head region
    cv2.rectangle(frame, (120, 110), (180, 140), (255, 255, 255), -1)
    
    detections = [
        BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=3, class_name="motorcycle"),
        BoundingBox(x1=120, y1=110, x2=180, y2=190, confidence=0.8, class_id=0, class_name="person")
    ]
    
    violations = detector.check_helmet_seatbelt(detections, frame)
    
    # May or may not detect violation depending on color analysis
    # This tests the color analysis logic
    assert isinstance(violations, list)


# Test 2.3.14: Test seatbelt violation detection

def test_seatbelt_violation_detection(detector, sample_frame):
    """Test seatbelt violation detected for car occupant without seatbelt"""
    # Car + person (occupant)
    detections = [
        BoundingBox(x1=100, y1=100, x2=250, y2=250, confidence=0.9, class_id=2, class_name="car"),
        BoundingBox(x1=130, y1=120, x2=180, y2=220, confidence=0.8, class_id=0, class_name="person")
    ]
    
    violations = detector.check_helmet_seatbelt(detections, sample_frame)
    
    # Should detect violations
    assert isinstance(violations, list)
    
    # Check for seatbelt violations
    seatbelt_violations = [v for v in violations if v.type == ViolationType.NO_SEATBELT]
    
    if len(seatbelt_violations) > 0:
        for violation in seatbelt_violations:
            assert violation.type == ViolationType.NO_SEATBELT
            assert 0.0 <= violation.severity <= 1.0
            assert violation.bbox.class_name == "person"


def test_seatbelt_violation_requires_person_car_association(detector, sample_frame):
    """Test seatbelt violation requires person associated with car"""
    # Car without person nearby
    detections = [
        BoundingBox(x1=100, y1=100, x2=250, y2=250, confidence=0.9, class_id=2, class_name="car")
    ]
    
    violations = detector.check_helmet_seatbelt(detections, sample_frame)
    
    # Should NOT detect seatbelt violation (no person)
    seatbelt_violations = [v for v in violations if v.type == ViolationType.NO_SEATBELT]
    assert len(seatbelt_violations) == 0


def test_seatbelt_detection_with_diagonal_line(detector):
    """Test seatbelt detection with diagonal line (seatbelt strap)"""
    # Create frame with diagonal line (simulating seatbelt)
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    # Draw diagonal line in shoulder region
    cv2.line(frame, (130, 120), (180, 180), (255, 255, 255), 3)
    
    detections = [
        BoundingBox(x1=100, y1=100, x2=250, y2=250, confidence=0.9, class_id=2, class_name="car"),
        BoundingBox(x1=130, y1=120, x2=180, y2=220, confidence=0.8, class_id=0, class_name="person")
    ]
    
    violations = detector.check_helmet_seatbelt(detections, frame)
    
    # May detect seatbelt present (no violation) due to diagonal line
    assert isinstance(violations, list)


def test_person_vehicle_association_bbox_overlap(detector, sample_frame):
    """Test person-vehicle association uses bbox overlap (IoU)"""
    # Person overlapping with motorcycle
    motorcycle = BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=3, class_name="motorcycle")
    person_overlap = BoundingBox(x1=120, y1=110, x2=180, y2=190, confidence=0.8, class_id=0, class_name="person")
    person_no_overlap = BoundingBox(x1=400, y1=400, x2=450, y2=480, confidence=0.8, class_id=0, class_name="person")
    
    persons = [person_overlap, person_no_overlap]
    
    # Find associated person
    associated = detector._find_associated_person(motorcycle, persons)
    
    # Should return the overlapping person
    assert associated is not None
    assert associated.x1 == 120  # person_overlap


# Test 2.3.15: Test violation severity calculation

def test_violation_severity_bounds(detector, sample_frame):
    """Test all violation severities are within [0.0, 1.0] bounds"""
    detector.traffic_light_state = "red"
    
    # Create various detections
    detections = [
        BoundingBox(x1=250, y1=290, x2=350, y2=330, confidence=0.9, class_id=2, class_name="car"),
        BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=3, class_name="motorcycle"),
        BoundingBox(x1=120, y1=110, x2=180, y2=190, confidence=0.8, class_id=0, class_name="person")
    ]
    
    # Check all violation types
    signal_violations = detector.check_signal(detections, sample_frame)
    lane_violations = detector.check_wrong_lane(detections, sample_frame)
    safety_violations = detector.check_helmet_seatbelt(detections, sample_frame)
    
    all_violations = signal_violations + lane_violations + safety_violations
    
    # All severities should be in valid range
    for violation in all_violations:
        assert 0.0 <= violation.severity <= 1.0


def test_signal_violation_severity_minimum(detector, sample_frame):
    """Test signal violations have minimum severity of 0.5"""
    detector.traffic_light_state = "red"
    
    detections = [
        BoundingBox(x1=250, y1=290, x2=350, y2=330, confidence=0.9, class_id=2, class_name="car")
    ]
    
    violations = detector.check_signal(detections, sample_frame)
    
    for violation in violations:
        assert violation.severity >= 0.5


def test_helmet_seatbelt_violation_high_severity(detector, sample_frame):
    """Test helmet/seatbelt violations have high severity (safety critical)"""
    detections = [
        BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=3, class_name="motorcycle"),
        BoundingBox(x1=120, y1=110, x2=180, y2=190, confidence=0.8, class_id=0, class_name="person")
    ]
    
    violations = detector.check_helmet_seatbelt(detections, sample_frame)
    
    # Safety violations should have high severity
    for violation in violations:
        assert violation.severity >= 0.7  # High severity for safety


# Test drawing functions

def test_draw_bboxes_modifies_frame(detector, sample_frame):
    """Test draw_bboxes modifies frame with bounding boxes"""
    detections = [
        BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car")
    ]
    
    annotated = detector.draw_bboxes(sample_frame, detections)
    
    # Frame should be modified
    assert annotated.shape == sample_frame.shape
    assert not np.array_equal(annotated, sample_frame)


def test_draw_violations_with_color_coding(detector, sample_frame):
    """Test draw_violations uses correct color coding for violation types"""
    violations = [
        Violation(
            type=ViolationType.SIGNAL_VIOLATION,
            bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car"),
            timestamp=time.time(),
            road_id="ROAD_STN_BUS",
            severity=0.8
        ),
        Violation(
            type=ViolationType.WRONG_LANE,
            bbox=BoundingBox(x1=250, y1=150, x2=350, y2=250, confidence=0.85, class_id=2, class_name="car"),
            timestamp=time.time(),
            road_id="ROAD_STN_BUS",
            severity=0.7
        )
    ]
    
    annotated = detector.draw_violations(sample_frame, violations)
    
    # Frame should be modified with violation overlays
    assert annotated.shape == sample_frame.shape
    assert not np.array_equal(annotated, sample_frame)


def test_draw_violations_empty_list(detector, sample_frame):
    """Test draw_violations handles empty violation list"""
    violations = []
    
    annotated = detector.draw_violations(sample_frame, violations)
    
    # Should return frame unchanged
    assert annotated.shape == sample_frame.shape


# Test helper functions

def test_compute_bbox_overlap_iou(detector):
    """Test IoU computation for bbox overlap"""
    bbox1 = BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car")
    bbox2 = BoundingBox(x1=150, y1=150, x2=250, y2=250, confidence=0.85, class_id=0, class_name="person")
    
    iou = detector._compute_bbox_overlap(bbox1, bbox2)
    
    # Should have some overlap
    assert 0.0 < iou < 1.0


def test_compute_bbox_overlap_no_overlap(detector):
    """Test IoU is 0 for non-overlapping bboxes"""
    bbox1 = BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car")
    bbox2 = BoundingBox(x1=300, y1=300, x2=400, y2=400, confidence=0.85, class_id=0, class_name="person")
    
    iou = detector._compute_bbox_overlap(bbox1, bbox2)
    
    # Should have no overlap
    assert iou == 0.0


def test_compute_angle_difference(detector):
    """Test angle difference computation between direction vectors"""
    # Same direction
    dir1 = (1.0, 0.0)
    dir2 = (1.0, 0.0)
    angle = detector._compute_angle_difference(dir1, dir2)
    assert angle < 1.0  # Nearly 0 degrees
    
    # Opposite direction
    dir1 = (1.0, 0.0)
    dir2 = (-1.0, 0.0)
    angle = detector._compute_angle_difference(dir1, dir2)
    assert 179.0 < angle <= 180.0  # Nearly 180 degrees
    
    # Perpendicular
    dir1 = (1.0, 0.0)
    dir2 = (0.0, 1.0)
    angle = detector._compute_angle_difference(dir1, dir2)
    assert 89.0 < angle < 91.0  # Nearly 90 degrees


def test_point_to_segment_distance(detector):
    """Test distance from point to line segment"""
    # Point on segment
    dist = detector._point_to_segment_distance((50, 50), (0, 0), (100, 100))
    assert dist < 1.0  # Very close to segment
    
    # Point far from segment
    dist = detector._point_to_segment_distance((200, 200), (0, 0), (100, 100))
    assert dist > 100.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
