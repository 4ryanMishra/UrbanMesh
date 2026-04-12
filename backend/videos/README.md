# Sample Traffic Videos

This directory contains sample traffic videos for CV engine testing.

## Using Your Own Video

To use your own traffic video:

1. Place your video file in this directory (e.g., `traffic.mp4`)
2. Update `backend/main.py` to point to your video:
   ```python
   cv_engines["ROAD_STN_BUS"] = CVEngine(
       video_path="videos/traffic.mp4",
       road_id="ROAD_STN_BUS"
   )
   ```

## Sample Video

For MVP testing, we're using a mock CV engine that generates synthetic data.
To use real video with YOLO detection, you'll need to:

1. Install OpenCV and YOLOv8: `pip install opencv-python ultralytics`
2. Replace the mock CVEngine with the real implementation
3. Provide a traffic video file

## Recommended Video Format

- Format: MP4 (H.264)
- Resolution: 1280x720 or 1920x1080
- FPS: 30
- Duration: 30-60 seconds (loops automatically)
- Content: Traffic intersection or road with multiple vehicles
