# Troubleshooting Guide

## Black/Blank Screen Issues

### Quick Fixes (Try in order):

1. **Hard refresh the browser**
   - Press `Ctrl + Shift + R` (Windows/Linux)
   - Or `Cmd + Shift + R` (Mac)
   - This clears the cache and reloads everything

2. **Check browser console**
   - Press `F12` to open DevTools
   - Click "Console" tab
   - Look for red error messages
   - Share the error with me if you see one

3. **Verify both servers are running**
   ```bash
   # Check if backend is running
   curl http://localhost:8000/api/state
   
   # Check if frontend is running
   # Open http://localhost:5175 in browser
   ```

4. **Restart both servers**
   ```bash
   # Stop both (Ctrl+C in their terminals)
   
   # Start backend
   cd backend
   python main.py
   
   # Start frontend (new terminal)
   cd frontend
   npm run dev
   ```

## Control Panel Issues

### If clicking control panel causes blank screen:

1. **Check if it's a z-index issue**
   - The control panel should be draggable
   - Try dragging it to a different position
   - It might be hidden behind another element

2. **Check browser console for errors**
   - Press F12
   - Look for JavaScript errors when you click
   - Common errors:
     - "Cannot read property 'length' of undefined" → Data structure mismatch
     - "fetch failed" → Backend not responding
     - "WebSocket connection failed" → WebSocket issue

3. **Verify API endpoints work**
   ```bash
   # Test speed change
   curl -X POST http://localhost:8000/api/simulation/speed -H "Content-Type: application/json" -d "{\"speed\": 10}"
   
   # Test time travel
   curl -X POST http://localhost:8000/api/simulation/time-travel -H "Content-Type: application/json" -d "{\"offset_minutes\": 30}"
   ```

## Event Operator (Concert) Issues

### If clicking Events button causes blank screen:

1. **The panel slides in from the right**
   - It should show a semi-transparent backdrop
   - The panel slides in from the right side
   - Click the backdrop or X button to close

2. **If you see blank screen:**
   - Press `Escape` key to try closing the panel
   - Or refresh the page (Ctrl+R)

3. **Test event activation**
   ```bash
   curl -X POST http://localhost:8000/api/events/activate -H "Content-Type: application/json" -d "{\"preset\": \"CONCERT\", \"target_nodes\": [\"NODE_MKT\"]}"
   ```

## Vehicle Movement Issues

### If vehicles aren't moving:

1. **Check simulation speed**
   - Look at top-left info panel
   - Should show "Speed: 5x" or similar
   - If it shows "Speed: 0.001x", click Resume button

2. **Verify vehicles exist**
   ```bash
   curl http://localhost:8000/api/state | jq '.vehicles | length'
   # Should show: 24
   ```

3. **Check if vehicles are visible**
   - Look for colored dots on the map:
     - 🔴 Red pulsing = Emergency (2 vehicles)
     - 🔵 Blue = Cars (12 vehicles)
     - 🟢 Green = Bikes (10 vehicles)
   - Zoom in if needed (scroll wheel)

## Video Feed Issues

### If video feed shows "Loading..." forever:

1. **Check video endpoint**
   ```bash
   curl http://localhost:8000/api/video/frame -o test.jpg
   # Should download a JPEG file
   ```

2. **Check backend logs**
   - Look for CV engine errors
   - Should see "CV engine started for ROAD_XXX"

3. **Verify PIL is installed**
   ```bash
   cd backend
   pip install pillow
   ```

## Violation Feed Issues

### If no violations appear:

1. **Wait 30-60 seconds**
   - Violations are generated at 2% rate (realistic)
   - You should see 1-2 violations per minute

2. **Check violations in API**
   ```bash
   curl http://localhost:8000/api/violations
   # Should return JSON array of violations
   ```

3. **Increase violation rate temporarily** (for testing)
   - Edit `backend/cv/cv_engine.py` line ~85
   - Change `if random.random() < 0.02` to `if random.random() < 0.2`
   - Restart backend

## WebSocket Issues

### If "DISCONNECTED" shows in top-right:

1. **Check WebSocket connection**
   - Open browser console (F12)
   - Look for WebSocket connection messages
   - Should see "[WebSocket] ✓ WebSocket connected"

2. **Verify backend WebSocket is running**
   - Backend should show "📡 WebSocket ready for connections"
   - Check backend logs for WebSocket errors

3. **Check proxy configuration**
   - File: `frontend/vite.config.ts`
   - Should have `/socket.io` proxy to `http://localhost:8000`

## Port Conflicts

### If "Port already in use" errors:

**Backend (port 8000)**:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Then restart
cd backend
python main.py
```

**Frontend (port 5173/5174/5175)**:
```bash
# Vite will automatically try next available port
# Just note which port it uses and open that in browser
```

## Still Having Issues?

1. **Check all dependencies are installed**
   ```bash
   cd backend
   pip install -r requirements.txt
   
   cd ../frontend
   npm install
   ```

2. **Clear all caches**
   ```bash
   # Frontend
   cd frontend
   rm -rf node_modules/.vite
   npm run dev
   ```

3. **Check Python version**
   ```bash
   python --version
   # Should be Python 3.9 or higher
   ```

4. **Check Node version**
   ```bash
   node --version
   # Should be Node 18 or higher
   ```

## Getting Help

If none of these work, share:
1. Browser console errors (F12 → Console tab)
2. Backend terminal output
3. Frontend terminal output
4. What you clicked before the blank screen appeared
