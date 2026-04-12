"""
Violation Detector - STUB Implementation for MVP
Returns empty lists for all detection methods
"""
import logging
from typing import List
import numpy as np
from models.schemas import BoundingBox, Violation

logger = logging.getLogger(__name__)


class ViolationDetector:
    """
    STUB Violation Detector for MVP
    
    All detection methods return empty lists.
    This allows the system to run without complex CV logic.
    """
    
    def __init__(self, road_id: str):
        """
        Initialize violation detector
        
        Args:
            road_id: Road identifier
        """
        self.road_id = road_id
        logger.info(f"STUB Violation Detector initialized for road {road_id}")
    
    def check_signal(self, detections: List[BoundingBox], frame: np.ndarray) -> List[Violation]:
        """
        STUB: Detect signal violations
        
        Args:
            detections: List of bounding boxes
            frame: BGR image
        
        Returns:
            Empty list (stub implementation)
        """
        return []
    
    def check_wrong_lane(self, detections: List[BoundingBox], frame: np.ndarray) -> List[Violation]:
        """
        STUB: Detect wrong-lane violations
        
        Args:
            detections: List of bounding boxes
            frame: BGR image
        
        Returns:
            Empty list (stub implementation)
        """
        return []
    
    def check_helmet_seatbelt(self, detections: List[BoundingBox], frame: np.ndarray) -> List[Violation]:
        """
        STUB: Detect helmet/seatbelt violations
        
        Args:
            detections: List of bounding boxes
            frame: BGR image
        
        Returns:
            Empty list (stub implementation)
        """
        return []
