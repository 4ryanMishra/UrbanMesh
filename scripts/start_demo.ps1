# UrbanMesh Demo Launcher (PowerShell)
# Starts the backend with demo scenario enabled

Write-Host "╔══════════════════════════════════════════════════════════════════════╗"
Write-Host "║           URBANMESH DIGITAL TWIN - DEMO MODE                         ║"
Write-Host "╚══════════════════════════════════════════════════════════════════════╝"
Write-Host ""
Write-Host "🎬 Starting demo scenario with pre-configured state..."
Write-Host ""

# Set demo mode
$env:DEMO_MODE=1

# Start backend
Set-Location backend
python main.py
