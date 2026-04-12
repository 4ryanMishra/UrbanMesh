@echo off
REM UrbanMesh Demo Launcher (Windows)
REM Starts the backend with demo scenario enabled

echo ╔══════════════════════════════════════════════════════════════════════╗
echo ║           URBANMESH DIGITAL TWIN - DEMO MODE                         ║
echo ╚══════════════════════════════════════════════════════════════════════╝
echo.
echo 🎬 Starting demo scenario with pre-configured state...
echo.

REM Set demo mode
set DEMO_MODE=1

REM Start backend
cd backend
python main.py
