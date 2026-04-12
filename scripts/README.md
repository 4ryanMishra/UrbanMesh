# UrbanMesh Scripts

Utility scripts for running and managing UrbanMesh.

## Quick Start Scripts

### Demo Mode (Recommended)
```bash
# Windows
./start_demo.bat

# Linux/Mac
./start_demo.sh

# PowerShell
./start_demo.ps1
```

### Manual Start
```bash
# Windows - Start both backend and frontend
./start.bat

# Linux/Mac
./start.sh
```

### Individual Components
```bash
# Backend only
./START_BACKEND.bat

# Frontend only
./START_FRONTEND.bat
```

## Verification Scripts

### GitHub Readiness Check
Run before pushing to GitHub:

```bash
# Windows PowerShell
./verify_github_ready.ps1

# Linux/Mac
./verify_github_ready.sh
```

## Usage

All scripts should be run from the project root directory:

```bash
cd /path/to/UrbanMesh1.0
./scripts/start_demo.sh
```
