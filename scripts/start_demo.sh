#!/bin/bash
# UrbanMesh Demo Launcher (Linux/Mac)
# Starts the backend with demo scenario enabled

echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║           URBANMESH DIGITAL TWIN - DEMO MODE                         ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo ""
echo "🎬 Starting demo scenario with pre-configured state..."
echo ""

# Set demo mode
export DEMO_MODE=1

# Start backend
cd backend
python main.py
