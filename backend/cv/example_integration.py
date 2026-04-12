"""
Example integration of CVEngine with ViolationDetector
Demonstrates how to use both modules together
"""
from backend.cv.cv_engine import CVEngine
from backend.cv.violation_detector import ViolationDetector
from queue import Queue
import time


def example_cv_with_violations():
    """
    Example: Process video with violation detection
    """
    # Initialize CV engine
    cv_engine = CVEngine(
        video_path="backend/data/traffic_demo.mp4",
        road_id="ROAD_STN_BUS",
        frame_skip=3,
        conf_thresh=0.45
    )
    
    # Initialize violation detector
    violation_detector = ViolationDetector(road_id="ROAD_STN_BUS")
    
    # Start CV engine
    cv_engine.start()
    
    print("CV Engine started, processing frames...")
    
    # Process frames for 10 seconds
    start_time = time.time()
    frame_count = 0
    violation_count = 0
    
    while time.time() - start_time < 10.0:
        try:
            # Get frame from queue (non-blocking)
            cv_frame = cv_engine.frame_queue.get(timeout=1.0)
            frame_count += 1
            
            # Run violation detection
            signal_violations = violation_detector.check_signal(
                cv_frame.detections,
                cv_frame.annotated_frame
            )
            
            lane_violations = violation_detector.check_wrong_lane(
                cv_frame.detections,
                cv_frame.annotated_frame
            )
            
            safety_violations = violation_detector.check_helmet_seatbelt(
                cv_frame.detections,
                cv_frame.annotated_frame
            )
            
            # Combine all violations
            all_violations = signal_violations + lane_violations + safety_violations
            
            if all_violations:
                violation_count += len(all_violations)
                print(f"Frame {cv_frame.frame_number}: Detected {len(all_violations)} violations")
                for v in all_violations:
                    print(f"  - {v.type.value}: severity={v.severity:.2f}")
            
            # Update cv_frame with violations
            cv_frame.violations = all_violations
            
            # Draw violations on frame
            annotated = violation_detector.draw_violations(
                cv_frame.annotated_frame,
                all_violations
            )
            
        except Exception as e:
            print(f"Error processing frame: {e}")
            continue
    
    # Stop CV engine
    cv_engine.stop()
    
    print(f"\nProcessed {frame_count} frames")
    print(f"Detected {violation_count} total violations")
    print(f"Average: {violation_count / frame_count:.2f} violations per frame")


if __name__ == "__main__":
    # Note: This example requires traffic_demo.mp4 to exist
    # Run only if video file is available
    import os
    if os.path.exists("backend/data/traffic_demo.mp4"):
        example_cv_with_violations()
    else:
        print("Video file not found: backend/data/traffic_demo.mp4")
        print("This is an example integration script.")
        print("To use it, place a traffic video at the specified path.")
