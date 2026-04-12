# 🎮 Backend Control Guide

## 🚀 Starting the Backend

### Method 1: Using the batch file (Easiest)
1. Double-click `START_BACKEND.bat`
2. A black window will open
3. Wait for "🌐 Server ready at http://localhost:8000"
4. **Keep this window OPEN!**

### Method 2: Manual (Command Line)
1. Open Command Prompt or PowerShell
2. Navigate to project folder: `cd D:\UrbanMesh1.0`
3. Go to backend: `cd backend`
4. Run: `python main.py`
5. **Keep this window OPEN!**

## 🛑 Stopping the Backend

### Quick Stop:
- Press `Ctrl + C` in the terminal window
- You'll see "🛑 Shutting down..."

### Force Stop:
- Just close the terminal window (X button)

## 🔄 Restarting the Backend

**When to restart:**
- After changing any Python code in `backend/` folder
- If simulation seems stuck
- If you see errors

**How to restart:**
1. Stop it: Press `Ctrl + C`
2. Start it again: `python main.py`
3. Or just close and double-click `START_BACKEND.bat` again

## ✅ How to Know It's Working

You should see:
```
========================================
🏙️  UrbanMesh Digital Twin - Starting
========================================
✓ City state initialized: 22 bins, 12 roads, 3 vehicles
✓ Simulation loop started
========================================
🌐 Server ready at http://localhost:8000
📡 WebSocket ready for connections
📚 API docs at http://localhost:8000/docs
========================================
⏱️  Tick 12 | Speed: 60.0x | Time: 14:23:15
```

## 🎯 Frontend Control

**Frontend DOES NOT need restart** when you change backend code!

Just keep it running. It will automatically reconnect to the backend.

## 🐛 Troubleshooting

### "Port 8000 already in use"
- Backend is already running somewhere
- Close all terminal windows
- Try again

### "Module not found"
- Run: `pip install -r requirements.txt`
- Then start backend again

### "Nothing is changing on the map"
- Check backend terminal - is it showing tick updates?
- If not, restart backend
- Check frontend console (F12) - is WebSocket connected?

## 📊 Monitoring

**Backend terminal shows:**
- Tick counter (increases every 5 seconds)
- Simulation speed (60x = fast demo mode)
- Current simulation time

**Frontend shows:**
- Green "● LIVE" = Connected ✅
- Red "○ DISCONNECTED" = Problem ❌

## 🎬 Demo Mode

**Current settings:**
- Speed: 60x (1 real second = 1 simulated minute)
- Tick interval: 5 seconds
- Bins fill FAST for demo impact

**To slow down:** (not recommended for demo)
- Edit `backend/main.py`
- Change `simulation_speed=60.0` to `simulation_speed=1.0`
- Restart backend
