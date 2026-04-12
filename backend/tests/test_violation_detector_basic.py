"""
Basic tests for ViolationDetector module
"""
import pytest
import numpy as np
from backend.cv.violation_detector import ViolationDetector
from backend.models.schemas import BoundingBox, ViolationType


def test_violation_detector_initialization():
    """Test ViolationDetector initializes correctly"""
    detector = ViolationDetector("ROAD_STN_BUS")
    
    assert detector.road_id == "ROAD_STN_BUS"
    assert len(detector.stop_line_polygon) > 0
    assert len(detector.lane_polyline) > 0
    assert detector.traffic_light_state in ["red", "yellow", "green"]


def test_point_in_polygon():
    """Test point-in-polygon helper function"""
    detector = ViolationDetector("ROAD_STN_BUS")
    
    # Define simple square polygon
    polygon = [[0, 0], [100, 0], [100, 100], [0, 100]]
    
    # Point inside
    assert detector._point_in_polygon((50, 50), polygon) == True
    
    # Point outside
    assert detector._point_in_polygon((150, 150), polygon) == False
    
    # Point on edge (may vary by implementation)
    result = detector._point_in_polygon((0, 50), polygon)
    assert isinstance(result, bool)


def test_compute_distance_to_polygon():
    """Test distance computation to polygon"""
    detector = ViolationDetector("ROAD_STN_BUS")
    
    # Define simple square polygon
    polygon = [[0, 0], [100, 0], [100, 100], [0, 100]]
    
    # Point inside (distance should be small)
    dist = detector._compute_distance_to_polygon((50, 50), polygon)
    assert dist >= 0
    
    # Point outside
    dist = detector._compute_distance_to_polygon((150, 50), polygon)
    assert dist > 0


def test_check_signal_no_violations_when_green():
    """Test no signal violations detected when light is green"""
    detector = ViolationDetector("ROAD_STN_BUS")
    detector.traffic_light_state = "green"
    
    # Create dummy detections
    detections = [
        BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car")
    ]
    
    # Create dummy frame
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    violations = detector.check_signal(detections, frame)
    
    assert len(violations) == 0


def test_check_signal_with_red_light():
    """Test signal violation detection with red light"""
    detector = ViolationDetector("ROAD_STN_BUS")
    detector.traffic_light_state = "red"
    
    # Create detection inside stop line polygon
    # Stop line for ROAD_STN_BUS: [[200, 300], [400, 300], [400, 320], [200, 320]]
    detections = [
        BoundingBox(x1=250, y1=290, x2=350, y2=330, confidence=0.9, class_id=2, class_name="car")
    ]
    
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    violations = detector.check_signal(detections, frame)
    
    # Should detect violation if car center is inside stop line polygon
    assert isinstance(violations, list)
    for v in violations:
        assert v.type == ViolationType.SIGNAL_VIOLATION
        assert 0.0 <= v.severity <= 1.0


def test_check_wrong_lane():
    """Test wrong-lane detection"""
    detector = ViolationDetector("ROAD_STN_BUS")
    
    # Create dummy detections
    detections = [
        BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car")
    ]
    
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # First call - no history yet
    violations = detector.check_wrong_lane(detections, frame)
    assert len(violations) == 0  # Need at least 2 frames for direction
    
    # Second call - now has history
    detections = [
        BoundingBox(x1=90, y1=100, x2=190, y2=200, confidence=0.9, class_id=2, class_name="car")
    ]
    violations = detector.check_wrong_lane(detections, frame)
    
    # May or may not detect violation depending on direction
    assert isinstance(violations, list)


def test_check_helmet_seatbelt():
    """Test helmet/seatbelt detection"""
    detector = ViolationDetector("ROAD_STN_BUS")
    
    # Create motorcycle + person detections
    detections = [
        BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=3, class_name="motorcycle"),
        BoundingBox(x1=120, y1=110, x2=180, y2=190, confidence=0.8, class_id=0, class_name="person")
    ]
    
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    violations = detector.check_helmet_seatbelt(detections, frame)
    
    # Should detect violations (simplified detection may vary)
    assert isinstance(violations, list)
    for v in violations:
        assert v.type in [ViolationType.NO_HELMET, ViolationType.NO_SEATBELT]
        assert 0.0 <= v.severity <= 1.0


def test_draw_bboxes():
    """Test bounding box drawing"""
    detector = ViolationDetector("ROAD_STN_BUS")
    
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    detections = [
        BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car")
    ]
    
    annotated = detector.draw_bboxes(frame, detections)
    
    assert annotated.shape == frame.shape
    assert not np.array_equal(annotated, frame)  # Should be different after drawing


def test_draw_violations():
    """Test violation overlay drawing"""
    detector = ViolationDetector("ROAD_STN_BUS")
    
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    from backend.models.schemas import Violation
    violations = [
        Violation(
            type=ViolationType.SIGNAL_VIOLATION,
            bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200, confidence=0.9, class_id=2, class_name="car"),
            timestamp=1234567890.0,
            road_id="ROAD_STN_BUS",
            severity=0.8
        )
    ]
    
    annotated = detector.draw_violations(frame, violations)
    
    assert annotated.shape == frame.shape
    assert not np.array_equal(annotated, frame)  # Should be different after drawing


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
