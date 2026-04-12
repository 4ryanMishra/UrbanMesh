"""
CV Engine - MOCK Implementation for MVP
Generates fake CV data without video/YOLO dependencies for rapid prototyping
"""
import logging
import time
import random
import numpy as np
from queue import Queue
from threading import Thread, Event
from typing import Optional
from models.schemas import CVFrame, BoundingBox, Violation, ViolationType

logger = logging.getLogger(__name__)


class CVEngine:
    """
    MOCK CV Engine for MVP - generates fake traffic data
    
    This is a simplified implementation that generates synthetic CV data
    without requiring video files or YOLO models. Perfect for MVP testing.
    """
    
    def __init__(self, video_path: str, road_id: str, frame_skip: int = 3, conf_thresh: float = 0.45, cv_queue: Optional[Queue] = None):
        """
        Initialize MOCK CV engine
        
        Args:
            video_path: Ignored in mock implementation
            road_id: Road identifier for generated data
            frame_skip: Ignored in mock implementation
            conf_thresh: Ignored in mock implementation
            cv_queue: Optional shared queue for CV frames (if not provided, creates own queue)
        """
        self.road_id = road_id
        self.frame_queue: Queue[CVFrame] = cv_queue if cv_queue is not None else Queue(maxsize=10)
        self.stop_event = Event()
        self.thread: Optional[Thread] = None
        self.frame_number = 0
        self.latest_frame_bytes: Optional[bytes] = None
        
        logger.info(f"MOCK CV Engine initialized for road {road_id}")
    
    def start(self):
        """Start daemon thread for CV processing"""
        if self.thread is not None and self.thread.is_alive():
            logger.warning("CV engine already running")
            return
        
        self.stop_event.clear()
        self.thread = Thread(target=self.run, daemon=True)
        self.thread.start()
        logger.info(f"MOCK CV Engine started for {self.road_id}")
    
    def run(self):
        """
        Main CV loop - generates fake frames at ~10 FPS
        
        Generates synthetic traffic data:
        - Random vehicle counts (0-25)
        - Occasional violations (10% chance per frame)
        - Fake bounding boxes
        """
        logger.info(f"MOCK CV Engine running for {self.road_id}")
        
        while not self.stop_event.is_set():
            try:
                # Generate frame at ~10 FPS
                time.sleep(0.1)
                
                self.frame_number += 1
                timestamp = time.time()
                
                # Generate random vehicle count (0-25 vehicles)
                vehicle_count = random.randint(0, 25)
                
                # Generate fake detections
                detections = []
                for i in range(vehicle_count):
                    bbox = BoundingBox(
                        x1=random.randint(0, 1200),
                        y1=random.randint(0, 600),
                        x2=random.randint(0, 1200),
                        y2=random.randint(0, 600),
                        confidence=random.uniform(0.5, 0.95),
                        class_id=random.choice([2, 3, 5, 7]),  # car, motorcycle, bus, truck
                        class_name=random.choice(["car", "motorcycle", "bus", "truck"])
                    )
                    detections.append(bbox)
                
                # Generate occasional violations (2% chance - realistic rate)
                violations = []
                if random.random() < 0.02 and vehicle_count > 0:
                    violation_type = random.choice(list(ViolationType))
                    violation = Violation(
                        type=violation_type,
                        bbox=detections[0] if detections else BoundingBox(
                            x1=100, y1=100, x2=200, y2=200,
                            confidence=0.8, class_id=2, class_name="car"
                        ),
                        timestamp=timestamp,
                        road_id=self.road_id,
                        severity=random.uniform(0.5, 1.0)
                    )
                    violations.append(violation)
                
                # Create fake annotated frame with traffic visualization
                # Generate a simple but realistic looking frame
                annotated_frame = np.ones((480, 640, 3), dtype=np.uint8) * 70  # Gray background
                
                # Draw fake road (darker gray strip)
                annotated_frame[200:280, :] = [90, 90, 90]
                
                # Draw simple vehicle boxes (max 5 visible)
                for i in range(min(5, vehicle_count)):
                    x1 = 50 + (i * 120)
                    y1 = 220
                    x2, y2 = x1 + 70, y1 + 40
                    
                    # Green boxes normally, red if violation
                    color = [0, 0, 255] if violations else [0, 255, 0]
                    
                    # Draw box
                    annotated_frame[y1:y1+2, x1:x2] = color
                    annotated_frame[y2-2:y2, x1:x2] = color
                    annotated_frame[y1:y2, x1:x1+2] = color
                    annotated_frame[y1:y2, x2-2:x2] = color
                
                # Create CVFrame
                cv_frame = CVFrame(
                    frame_number=self.frame_number,
                    timestamp=timestamp,
                    annotated_frame=annotated_frame,
                    detections=detections,
                    violations=violations,
                    vehicle_count=vehicle_count,
                    road_id=self.road_id
                )
                
                # Enqueue (blocks if full)
                self.frame_queue.put(cv_frame, timeout=1.0)
                
                # Store latest frame as JPEG bytes (mock)
                self.latest_frame_bytes = self._encode_frame_to_jpeg(annotated_frame)
                
            except Exception as e:
                logger.error(f"Error in MOCK CV engine: {e}")
                time.sleep(1.0)
        
        logger.info(f"MOCK CV Engine stopped for {self.road_id}")
    
    def _encode_frame_to_jpeg(self, frame: np.ndarray) -> bytes:
        """
        Encode frame to JPEG bytes
        
        Uses PIL for encoding since cv2 is not available in mock implementation
        """
        try:
            from PIL import Image
            import io
            
            # Convert BGR to RGB (numpy array is in BGR format)
            rgb_frame = frame[:, :, ::-1]
            
            # Create PIL Image
            img = Image.fromarray(rgb_frame)
            
            # Encode to JPEG
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=85)
            return buffer.getvalue()
        except ImportError:
            # Fallback to minimal JPEG if PIL not available
            return b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xc4\x00\xb5\x10\x00\x02\x01\x03\x03\x02\x04\x03\x05\x05\x04\x04\x00\x00\x01}\x01\x02\x03\x00\x04\x11\x05\x12!1A\x06\x13Qa\x07"q\x142\x81\x91\xa1\x08#B\xb1\xc1\x15R\xd1\xf0$3br\x82\t\n\x16\x17\x18\x19\x1a%&\'()*456789:CDEFGHIJSTUVWXYZcdefghijstuvwxyz\x83\x84\x85\x86\x87\x88\x89\x8a\x92\x93\x94\x95\x96\x97\x98\x99\x9a\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xaa\xb2\xb3\xb4\xb5\xb6\xb7\xb8\xb9\xba\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9\xca\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xe1\xe2\xe3\xe4\xe5\xe6\xe7\xe8\xe9\xea\xf1\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa\xff\xda\x00\x08\x01\x01\x00\x00?\x00\xfe\xfe\xa2\x8a(\xff\xd9'
    
    def get_latest_frame(self) -> Optional[bytes]:
        """
        Get latest annotated frame as JPEG bytes
        
        Returns:
            JPEG-encoded frame bytes or None if no frame available
        """
        return self.latest_frame_bytes
    
    def stop(self):
        """Stop CV engine gracefully"""
        logger.info(f"Stopping MOCK CV Engine for {self.road_id}")
        self.stop_event.set()
        if self.thread is not None:
            self.thread.join(timeout=2.0)
        logger.info(f"MOCK CV Engine stopped for {self.road_id}")
