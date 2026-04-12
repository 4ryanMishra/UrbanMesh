"""
Computer Vision Engine for Traffic Intelligence
Mock implementation for MVP - generates fake CV data without video/YOLO dependencies
"""
from cv.cv_engine import CVEngine
from cv.violation_detector import ViolationDetector

__all__ = ["CVEngine", "ViolationDetector"]
