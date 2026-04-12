@echo off
echo ========================================
echo  UrbanMesh Digital Twin Platform
echo  Starting Backend and Frontend...
echo ========================================
echo.

REM Start backend in new window
echo Starting Backend (Python FastAPI)...
start "UrbanMesh Backend" cmd /k "cd backend && python main.py"

REM Wait 3 seconds for backend to start
timeout /t 3 /nobreak > nul

REM Start frontend in new window
echo Starting Frontend (React + Vite)...
start "UrbanMesh Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================
echo  UrbanMesh is starting...
echo  Backend: http://localhost:8000
echo  Frontend: http://localhost:5173
echo ========================================
echo.
echo Press any key to exit this window...
pause > nul
