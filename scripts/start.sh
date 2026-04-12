#!/bin/bash

echo "========================================"
echo " UrbanMesh Digital Twin Platform"
echo " Starting Backend and Frontend..."
echo "========================================"
echo ""

# Start backend in background
echo "Starting Backend (Python FastAPI)..."
cd backend
python main.py &
BACKEND_PID=$!
cd ..

# Wait 3 seconds for backend to start
sleep 3

# Start frontend in background
echo "Starting Frontend (React + Vite)..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "========================================"
echo " UrbanMesh is running!"
echo " Backend: http://localhost:8000"
echo " Frontend: http://localhost:5173"
echo "========================================"
echo ""
echo "Press Ctrl+C to stop all services..."

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
