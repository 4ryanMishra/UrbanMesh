# How to Add Your Own Traffic Video

## Quick Steps

1. **Place your video file**
   ```
   backend/videos/traffic.mp4
   ```
   (Any name works, but use `traffic.mp4` for simplicity)

2. **Install video processing libraries**
   ```bash
   cd backend
   pip install opencv-python ultralytics
   ```

3. **That's it!** The mock CV engine will automatically use your video if you implement the real CV engine (optional for MVP)

## For MVP (Current Setup)

The current mock CV engine generates synthetic data without needing a real video. This is perfect for rapid prototyping and testing the UI.

**If you want to see your actual video**:
- The mock engine just needs to read frames from your video
- No YOLO detection needed for MVP
- Just display the raw video frames

## Simple Video Display (No CV Detection)

If you just want to display your video without detection, here's the simplest approach:

1. Place video in `backend/videos/traffic.mp4`

2. Update `backend/cv/cv_engine.py` to read from video:

```python
import cv2

class CVEngine:
    def __init__(self, video_path: str, road_id: str, ...):
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        # ... rest of init
    
    def run(self):
        while not self.stop_event.is_set():
            ret, frame = self.cap.read()
            if not ret:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Loop video
                continue
            
            # Encode frame to JPEG
            _, buffer = cv2.imencode('.jpg', frame)
            self.latest_frame_bytes = buffer.tobytes()
            
            time.sleep(0.1)  # 10 FPS
```

3. Restart backend: `python main.py`

## Full CV Detection (Advanced)

For real traffic violation detection:

1. Install dependencies:
   ```bash
   pip install opencv-python ultralytics torch torchvision
   ```

2. Download YOLOv8 model (happens automatically on first run)

3. Implement real detection in `backend/cv/cv_engine.py`:

```python
from ultralytics import YOLO

class CVEngine:
    def __init__(self, video_path: str, road_id: str, ...):
        self.model = YOLO('yolov8n.pt')  # Nano model (fastest)
        self.cap = cv2.VideoCapture(video_path)
        # ... rest
    
    def run(self):
        while not self.stop_event.is_set():
            ret, frame = self.cap.read()
            if not ret:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            
            # Run YOLO detection
            results = self.model(frame, conf=0.45)
            
            # Extract detections
            detections = []
            for box in results[0].boxes:
                bbox = BoundingBox(
                    x1=int(box.xyxy[0][0]),
                    y1=int(box.xyxy[0][1]),
                    x2=int(box.xyxy[0][2]),
                    y2=int(box.xyxy[0][3]),
                    confidence=float(box.conf[0]),
                    class_id=int(box.cls[0]),
                    class_name=self.model.names[int(box.cls[0])]
                )
                detections.append(bbox)
            
            # Detect violations (your logic here)
            violations = self.detect_violations(detections, frame)
            
            # Draw boxes on frame
            annotated_frame = results[0].plot()
            
            # Encode to JPEG
            _, buffer = cv2.imencode('.jpg', annotated_frame)
            self.latest_frame_bytes = buffer.tobytes()
            
            # Create CVFrame and enqueue
            cv_frame = CVFrame(...)
            self.frame_queue.put(cv_frame)
            
            time.sleep(0.1)
```

4. Restart backend

## Video Requirements

- **Format**: MP4, AVI, or MOV
- **Resolution**: 640x480 to 1920x1080
- **FPS**: 15-30 FPS
- **Duration**: 30-60 seconds (will loop)
- **Content**: Traffic intersection or road with vehicles
- **File size**: < 50MB recommended

## Recommended Sample Videos

You can download free traffic videos from:
- Pexels: https://www.pexels.com/search/videos/traffic/
- Pixabay: https://pixabay.com/videos/search/traffic/
- YouTube (use youtube-dl): Search "traffic intersection"

## Testing Your Video

After adding your video:

1. Check backend logs for "CV engine started"
2. Open http://localhost:8000/api/video/frame in browser
3. Should see your video frame as JPEG
4. Frontend VideoFeed component will automatically display it

## Current MVP Status

Right now the system works with **synthetic data** (no real video needed):
- ✅ 24 vehicles moving on roads
- ✅ Realistic violation generation (2% rate)
- ✅ Mock video frames with bounding boxes
- ✅ All UI components working

Adding real video is **optional** for the MVP demo!
