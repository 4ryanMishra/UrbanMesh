"""
Comprehensive tests for CVEngine module
Tests initialization, frame processing, vehicle counting, queue management, and error handling
"""
import pytest
import numpy as np
import cv2
import time
import threading
from pathlib import Path
from queue import Queue, Empty
from unittest.mock import Mock, patch, MagicMock
import sys

# Mock ultralytics before importing cv_engine
sys.modules['ultralytics'] = MagicMock()

from backend.cv.cv_engine import CVEngine
from backend.models.schemas import CVFrame, BoundingBox


# Fixtures for mock video and YOLO model

@pytest.fixture
def mock_video_file(tmp_path):
    """Create a temporary mock video file for testing"""
    video_path = tmp_path / "test_video.mp4"
    
    # Create a simple video file with OpenCV
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(str(video_path), fourcc, 30.0, (640, 480))
    
    # Write 90 frames (3 seconds at 30 FPS)
    for i in range(90):
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        # Add some variation to frames
        cv2.putText(frame, f"Frame {i}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        out.write(frame)
    
    out.release()
    
    return str(video_path)


@pytest.fixture
def mock_yolo_model():
    """Create a mock YOLO model that returns predictable detections"""
    mock_model = MagicMock()
    
    # Mock predict method
    def mock_predict(frame, conf=0.45, verbose=False):
        # Create mock results
        mock_result = MagicMock()
        mock_result.names = {2: "car", 3: "motorcycle", 7: "truck", 5: "bus", 0: "person"}
        
        # Create mock boxes
        mock_boxes = MagicMock()
        
        # Create 3 mock detections (2 cars, 1 motorcycle)
        mock_box1 = MagicMock()
        mock_box1.xyxy = [np.array([100, 100, 200, 200])]
        mock_box1.conf = [np.array([0.9])]
        mock_box1.cls = [np.array([2])]  # car
        
        mock_box2 = MagicMock()
        mock_box2.xyxy = [np.array([300, 150, 400, 250])]
        mock_box2.conf = [np.array([0.85])]
        mock_box2.cls = [np.array([2])]  # car
        
        mock_box3 = MagicMock()
        mock_box3.xyxy = [np.array([150, 300, 250, 400])]
        mock_box3.conf = [np.array([0.8])]
        mock_box3.cls = [np.array([3])]  # motorcycle
        
        mock_boxes.__iter__ = Mock(return_value=iter([mock_box1, mock_box2, mock_box3]))
        mock_result.boxes = mock_boxes
        
        return [mock_result]
    
    mock_model.predict = mock_predict
    
    return mock_model


# Test 2.3.2: Test CVEngine initialization with valid video

def test_cv_engine_initialization_with_valid_video(mock_video_file, mock_yolo_model):
    """Test CVEngine initializes correctly with valid video file"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        engine = CVEngine(
            video_path=mock_video_file,
            road_id="ROAD_STN_BUS",
            frame_skip=3,
            conf_thresh=0.45
        )
        
        # Check initialization
        assert engine.video_path == mock_video_file
        assert engine.road_id == "ROAD_STN_BUS"
        assert engine.frame_skip == 3
        assert engine.conf_thresh == 0.45
        assert engine.cap is not None
        assert engine.cap.isOpened()
        assert engine.frame_queue.maxsize == 10
        assert engine.running == False
        assert engine.thread is None
        
        # Check video properties
        assert engine.fps > 0
        assert engine.total_frames > 0
        
        # Cleanup
        engine.stop()


def test_cv_engine_initialization_invalid_video():
    """Test CVEngine raises error with invalid video path"""
    with pytest.raises(AssertionError):
        engine = CVEngine(
            video_path="nonexistent_video.mp4",
            road_id="ROAD_STN_BUS",
            frame_skip=3,
            conf_thresh=0.45
        )


def test_cv_engine_initialization_invalid_frame_skip(mock_video_file, mock_yolo_model):
    """Test CVEngine raises error with invalid frame_skip"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        with pytest.raises(AssertionError):
            engine = CVEngine(
                video_path=mock_video_file,
                road_id="ROAD_STN_BUS",
                frame_skip=0,  # Invalid
                conf_thresh=0.45
            )


def test_cv_engine_initialization_invalid_conf_thresh(mock_video_file, mock_yolo_model):
    """Test CVEngine raises error with invalid confidence threshold"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        with pytest.raises(AssertionError):
            engine = CVEngine(
                video_path=mock_video_file,
                road_id="ROAD_STN_BUS",
                frame_skip=3,
                conf_thresh=1.5  # Invalid (> 1.0)
            )


# Test 2.3.3: Test frame processing with frame_skip=3

def test_frame_processing_with_frame_skip(mock_video_file, mock_yolo_model):
    """Test CVEngine processes every Nth frame correctly"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        engine = CVEngine(
            video_path=mock_video_file,
            road_id="ROAD_STN_BUS",
            frame_skip=3,
            conf_thresh=0.45
        )
        
        engine.start()
        
        # Wait for some frames to be processed
        time.sleep(1.0)
        
        # Check that frames are in queue
        assert not engine.frame_queue.empty()
        
        # Get a frame and check frame number is multiple of frame_skip
        cv_frame = engine.frame_queue.get(timeout=1.0)
        assert cv_frame.frame_number % 3 == 0
        
        # Cleanup
        engine.stop()


# Test 2.3.4: Test vehicle counting accuracy

def test_vehicle_counting_accuracy(mock_video_file, mock_yolo_model):
    """Test CVEngine counts vehicles correctly from detections"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        engine = CVEngine(
            video_path=mock_video_file,
            road_id="ROAD_STN_BUS",
            frame_skip=3,
            conf_thresh=0.45
        )
        
        engine.start()
        
        # Wait for frame to be processed
        time.sleep(0.5)
        
        # Get frame and check vehicle count
        cv_frame = engine.frame_queue.get(timeout=1.0)
        
        # Mock model returns 2 cars + 1 motorcycle = 3 vehicles
        assert cv_frame.vehicle_count == 3
        
        # Check detections
        assert len(cv_frame.detections) == 3
        
        # Verify vehicle classes
        vehicle_classes = [d.class_name for d in cv_frame.detections]
        assert "car" in vehicle_classes
        assert "motorcycle" in vehicle_classes
        
        # Cleanup
        engine.stop()


def test_vehicle_counting_excludes_non_vehicles(mock_video_file):
    """Test CVEngine only counts vehicle classes (car, motorcycle, truck, bus)"""
    # Create mock model that returns mixed detections
    mock_model = MagicMock()
    
    def mock_predict(frame, conf=0.45, verbose=False):
        mock_result = MagicMock()
        mock_result.names = {0: "person", 2: "car", 9: "traffic_light"}
        
        mock_boxes = MagicMock()
        
        # Person (should not count)
        mock_box1 = MagicMock()
        mock_box1.xyxy = [np.array([100, 100, 150, 200])]
        mock_box1.conf = [np.array([0.9])]
        mock_box1.cls = [np.array([0])]
        
        # Car (should count)
        mock_box2 = MagicMock()
        mock_box2.xyxy = [np.array([200, 100, 300, 200])]
        mock_box2.conf = [np.array([0.85])]
        mock_box2.cls = [np.array([2])]
        
        # Traffic light (should not count)
        mock_box3 = MagicMock()
        mock_box3.xyxy = [np.array([400, 50, 450, 100])]
        mock_box3.conf = [np.array([0.95])]
        mock_box3.cls = [np.array([9])]
        
        mock_boxes.__iter__ = Mock(return_value=iter([mock_box1, mock_box2, mock_box3]))
        mock_result.boxes = mock_boxes
        
        return [mock_result]
    
    mock_model.predict = mock_predict
    
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_model):
        engine = CVEngine(
            video_path=mock_video_file,
            road_id="ROAD_STN_BUS",
            frame_skip=3,
            conf_thresh=0.45
        )
        
        engine.start()
        time.sleep(0.5)
        
        cv_frame = engine.frame_queue.get(timeout=1.0)
        
        # Should only count the car (1 vehicle)
        assert cv_frame.vehicle_count == 1
        
        # But should have 3 total detections
        assert len(cv_frame.detections) == 3
        
        engine.stop()


# Test 2.3.5: Test queue blocking when full (maxsize=10)

def test_queue_blocking_when_full(mock_video_file, mock_yolo_model):
    """Test CVEngine queue blocks when full (maxsize=10)"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        engine = CVEngine(
            video_path=mock_video_file,
            road_id="ROAD_STN_BUS",
            frame_skip=1,  # Process every frame to fill queue quickly
            conf_thresh=0.45
        )
        
        # Verify queue maxsize
        assert engine.frame_queue.maxsize == 10
        
        engine.start()
        
        # Wait for queue to fill
        time.sleep(1.0)
        
        # Queue should be full or nearly full
        queue_size = engine.frame_queue.qsize()
        assert queue_size >= 8  # Allow some tolerance
        
        # Drain queue
        drained_count = 0
        while not engine.frame_queue.empty():
            try:
                engine.frame_queue.get_nowait()
                drained_count += 1
            except Empty:
                break
        
        assert drained_count > 0
        
        engine.stop()


# Test 2.3.6: Test get_latest_frame() returns JPEG bytes

def test_get_latest_frame_returns_jpeg_bytes(mock_video_file, mock_yolo_model):
    """Test get_latest_frame() returns JPEG-encoded bytes"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        engine = CVEngine(
            video_path=mock_video_file,
            road_id="ROAD_STN_BUS",
            frame_skip=3,
            conf_thresh=0.45
        )
        
        # Before starting, should return None
        assert engine.get_latest_frame() is None
        
        engine.start()
        
        # Wait for frame to be processed
        time.sleep(0.5)
        
        # Get latest frame
        frame_bytes = engine.get_latest_frame()
        
        # Should return bytes
        assert frame_bytes is not None
        assert isinstance(frame_bytes, bytes)
        assert len(frame_bytes) > 0
        
        # Verify it's valid JPEG (starts with JPEG magic bytes)
        assert frame_bytes[:2] == b'\xff\xd8'  # JPEG SOI marker
        
        engine.stop()


def test_get_latest_frame_non_blocking(mock_video_file, mock_yolo_model):
    """Test get_latest_frame() is non-blocking"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        engine = CVEngine(
            video_path=mock_video_file,
            road_id="ROAD_STN_BUS",
            frame_skip=3,
            conf_thresh=0.45
        )
        
        # Should return immediately even if no frame available
        start_time = time.time()
        result = engine.get_latest_frame()
        elapsed = time.time() - start_time
        
        assert result is None
        assert elapsed < 0.1  # Should be nearly instant
        
        engine.stop()


# Test 2.3.7: Test graceful shutdown on video end

def test_graceful_shutdown_on_video_end(mock_video_file, mock_yolo_model):
    """Test CVEngine handles video end gracefully (loops video)"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        engine = CVEngine(
            video_path=mock_video_file,
            road_id="ROAD_STN_BUS",
            frame_skip=1,  # Process every frame to reach end quickly
            conf_thresh=0.45
        )
        
        engine.start()
        
        # Wait for video to loop (90 frames at 30 FPS = 3 seconds)
        time.sleep(4.0)
        
        # Engine should still be running (looped)
        assert engine.running == True
        assert engine.thread.is_alive()
        
        # Should still be producing frames
        assert not engine.frame_queue.empty()
        
        engine.stop()


def test_stop_method_graceful_shutdown(mock_video_file, mock_yolo_model):
    """Test stop() method performs graceful shutdown"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        engine = CVEngine(
            video_path=mock_video_file,
            road_id="ROAD_STN_BUS",
            frame_skip=3,
            conf_thresh=0.45
        )
        
        engine.start()
        time.sleep(0.5)
        
        # Stop engine
        engine.stop()
        
        # Check cleanup
        assert engine.running == False
        
        # Thread should terminate
        if engine.thread:
            engine.thread.join(timeout=2.0)
            assert not engine.thread.is_alive()
        
        # Queue should be cleared
        assert engine.frame_queue.empty()


# Test 2.3.8: Test error handling for corrupted frames

def test_error_handling_for_corrupted_frames(mock_video_file, mock_yolo_model):
    """Test CVEngine handles corrupted frames without crashing"""
    # Create mock model that raises exception on some frames
    error_count = [0]
    
    def mock_predict_with_errors(frame, conf=0.45, verbose=False):
        error_count[0] += 1
        if error_count[0] % 5 == 0:  # Fail every 5th frame
            raise RuntimeError("Simulated frame corruption")
        
        # Normal prediction
        mock_result = MagicMock()
        mock_result.names = {2: "car"}
        mock_boxes = MagicMock()
        mock_boxes.__iter__ = Mock(return_value=iter([]))
        mock_result.boxes = mock_boxes
        return [mock_result]
    
    mock_model_with_errors = MagicMock()
    mock_model_with_errors.predict = mock_predict_with_errors
    
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_model_with_errors):
        engine = CVEngine(
            video_path=mock_video_file,
            road_id="ROAD_STN_BUS",
            frame_skip=1,
            conf_thresh=0.45
        )
        
        engine.start()
        
        # Wait for processing
        time.sleep(1.0)
        
        # Engine should still be running despite errors
        assert engine.running == True
        assert engine.thread.is_alive()
        
        # Should have processed some frames successfully
        assert not engine.frame_queue.empty()
        
        engine.stop()


def test_cv_frame_structure(mock_video_file, mock_yolo_model):
    """Test CVFrame has correct structure and data types"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        engine = CVEngine(
            video_path=mock_video_file,
            road_id="ROAD_STN_BUS",
            frame_skip=3,
            conf_thresh=0.45
        )
        
        engine.start()
        time.sleep(0.5)
        
        cv_frame = engine.frame_queue.get(timeout=1.0)
        
        # Check CVFrame structure
        assert isinstance(cv_frame, CVFrame)
        assert isinstance(cv_frame.frame_number, int)
        assert cv_frame.frame_number > 0
        assert isinstance(cv_frame.timestamp, float)
        assert cv_frame.timestamp > 0
        assert isinstance(cv_frame.annotated_frame, np.ndarray)
        assert cv_frame.annotated_frame.shape == (480, 640, 3)
        assert isinstance(cv_frame.detections, list)
        assert isinstance(cv_frame.violations, list)
        assert isinstance(cv_frame.vehicle_count, int)
        assert cv_frame.vehicle_count >= 0
        assert cv_frame.road_id == "ROAD_STN_BUS"
        
        # Check BoundingBox structure
        if len(cv_frame.detections) > 0:
            bbox = cv_frame.detections[0]
            assert isinstance(bbox, BoundingBox)
            assert isinstance(bbox.x1, int)
            assert isinstance(bbox.y1, int)
            assert isinstance(bbox.x2, int)
            assert isinstance(bbox.y2, int)
            assert isinstance(bbox.confidence, float)
            assert 0.0 <= bbox.confidence <= 1.0
            assert isinstance(bbox.class_id, int)
            assert isinstance(bbox.class_name, str)
        
        engine.stop()


def test_multiple_cv_engines_concurrent(mock_video_file, mock_yolo_model):
    """Test multiple CV engines can run concurrently (simulating multiple cameras)"""
    with patch('backend.cv.cv_engine.YOLO', return_value=mock_yolo_model):
        engines = []
        
        # Create 3 engines for different roads
        for i, road_id in enumerate(["ROAD_STN_BUS", "ROAD_BUS_MKT", "ROAD_MKT_RES"]):
            engine = CVEngine(
                video_path=mock_video_file,
                road_id=road_id,
                frame_skip=3,
                conf_thresh=0.45
            )
            engine.start()
            engines.append(engine)
        
        # Wait for processing
        time.sleep(1.0)
        
        # All engines should be running
        for engine in engines:
            assert engine.running == True
            assert engine.thread.is_alive()
            assert not engine.frame_queue.empty()
        
        # Cleanup
        for engine in engines:
            engine.stop()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
