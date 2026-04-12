# UrbanMesh Traffic Intelligence - Quick Start

## 🚀 Your MVP is Running!

- **Frontend**: http://localhost:5175
- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## ✅ What's Working

1. **Live Traffic Map** - 24 vehicles (cars, bikes, emergency) moving on roads
   - 🔴 Red pulsing dots = Emergency vehicles
   - 🔵 Blue dots = Cars
   - 🟢 Green dots = Bikes

2. **Live Video Feed** - Mock CV engine showing traffic with bounding boxes
   - Updates at 10 FPS
   - Shows vehicle detections
   - Highlights violations in red

3. **Violation Feed** - Real-time traffic violations (reduced to 2% rate for realism)
   - Signal violations 🚦
   - Wrong lane ⚠️
   - No helmet 🏍️
   - No seatbelt 🚗

4. **Road Risk Panel** - ML predictions for congestion and violations

5. **Control Panel** - Simulation speed, pause/resume, time travel

6. **Event Operator** - Activate concerts, rain, sports events

## 🎥 Using Your Own Video

To use real traffic video instead of mock data:

1. Place your video in `backend/videos/` (e.g., `traffic.mp4`)

2. Install OpenCV and YOLO:
   ```bash
   cd backend
   pip install opencv-python ultralytics
   ```

3. Update `backend/main.py` line ~80:
   ```python
   # Replace mock engine with real CV engine
   from cv.real_cv_engine import RealCVEngine
   
   cv_engines["ROAD_STN_BUS"] = RealCVEngine(
       video_path="videos/traffic.mp4",
       road_id="ROAD_STN_BUS"
   )
   ```

4. Restart backend: `python main.py`

## 🎮 Controls

- **Speed buttons** (1x, 5x, 10x, 60x) - Change simulation speed
- **Pause/Resume** - Stop/start simulation
- **Events button** - Open event panel to trigger concerts, rain, etc.
- **Time Travel slider** - Project future state (0-60 minutes)
- **Layer toggles** (left side) - Show/hide traffic, emergency vehicles, routes

## 🐛 Troubleshooting

**Blank screen?**
- Check browser console (F12) for errors
- Verify both servers are running
- Try refreshing the page (Ctrl+R)

**No violations showing?**
- Violations are generated at 2% rate (realistic)
- Wait 30-60 seconds for violations to appear
- Check backend logs for CV engine activity

**Video feed not loading?**
- Check `/api/video/frame` endpoint in browser
- Verify backend CV engines are running
- Check backend logs for errors

## 📊 Current Stats

- **Vehicles**: 24 (2 emergency, 10 bikes, 12 cars)
- **Roads**: 24 road segments with live congestion
- **CV Cameras**: 4 roads monitored (STN-BUS, BUS-MKT, MKT-RES, BUS-COM)
- **Violation Rate**: 2% per frame (realistic)
- **Frame Rate**: 10 FPS per camera
