# UrbanMesh Digital Twin Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node.js 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5+-3178C6.svg)](https://www.typescriptlang.org/)

**Real-time predictive digital twin for urban infrastructure management in Tambaram, Chennai**

UrbanMesh is a cyber-physical infrastructure system that simulates, predicts, and optimizes waste collection and emergency routing in real-time. The platform demonstrates the power of digital twins by preventing infrastructure failures before they occur.

## 🎯 The "Wow Moment"

Watch as UrbanMesh:
1. **Predicts** bin overflow 7 minutes before it happens
2. **Dispatches** waste trucks automatically with optimized routes
3. **Reroutes** emergency vehicles around traffic congestion
4. **Prevents** failures that haven't occurred yet

**Demo Duration**: 20-30 seconds at 60x simulation speed

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React + TypeScript)             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Leaflet    │  │  WebSocket   │  │  Controls    │      │
│  │   Map View   │  │   Client     │  │   & Alerts   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            ↕ WebSocket
┌─────────────────────────────────────────────────────────────┐
│                Backend (Python + FastAPI)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Simulation  │  │ Optimization │  │  WebSocket   │      │
│  │    Engine    │  │  (VRP/Dijkstra)│ │   Server     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or yarn

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python main.py
```

Backend runs on `http://localhost:8000`

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:5173`

### Demo Mode
```bash
# Windows
./scripts/start_demo.bat

# Linux/Mac
./scripts/start_demo.sh
```

## 🎮 Features

### Core Capabilities
- **Real-time Simulation**: 5-second ticks, 60x speed multiplier
- **Overflow Prediction**: Forecasts bin overflow 15+ minutes in advance
- **Auto-Dispatch**: Triggers waste truck routing when 3+ bins critical
- **Traffic Rerouting**: Emergency vehicles avoid congestion dynamically
- **Time Travel**: Project future state up to 60 minutes ahead
- **Scenario Events**: Inject concerts, rain, road closures to stress-test

### Visualization
- **Dark Theme Map**: CartoDB tiles with Tambaram district
- **Animated Markers**: Bins pulse when critical, vehicles interpolate smoothly
- **Alert Feed**: Real-time notifications with countdown timers
- **Event Zones**: Pulsing circles show active scenario events
- **Stress Gauge**: District-wide stress score (0-100)

## 📊 Key Metrics

- **22 Waste Bins** across 6 nodes
- **2 Waste Trucks** + 1 Emergency Vehicle
- **Tambaram Coverage**: 5-7 km² (12.91-12.94 lat, 80.09-80.11 lon)
- **Simulation Speed**: 1x to 60x real-time
- **Update Frequency**: 1 state broadcast per second

## 🧪 Testing

### Run All Tests
```bash
cd backend
pytest -v
```

### Property-Based Tests
```bash
pytest tests/test_*_properties.py -v
```

### Integration Tests
```bash
pytest tests/test_*_integration.py -v
```

## 📡 API Endpoints

### REST API
- `GET /health` - Health check
- `GET /api/state` - Current city state
- `POST /api/simulation/speed` - Change simulation speed
- `POST /api/simulation/time-travel` - Project future state
- `POST /api/events/activate` - Activate scenario event
- `GET /api/stress` - Get district stress score

### WebSocket Events
- `connect` - Client connects, receives initial state
- `state_update` - Broadcast every tick (1/sec)
- `event:activated` - Scenario event starts
- `stress:update` - Stress score changes

## 📚 Documentation

All documentation has been organized in the `docs/` folder:

- **[Quick Start Guide](docs/QUICK_START.md)** - Get up and running in 5 minutes
- **[Demo Guide](docs/DEMO_GUIDE.md)** - Complete demo walkthrough
- **[Deployment Guide](docs/DEPLOYMENT.md)** - Production deployment instructions
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** - Common issues and solutions
- **[Technical Highlights](docs/TECHNICAL_HIGHLIGHTS.md)** - Architecture deep dive

See [docs/README.md](docs/README.md) for the complete documentation index.

## 🎯 Demo Script

See [demo/DEMO_SCRIPT.md](demo/DEMO_SCRIPT.md) for complete walkthrough.

### Quick Demo Flow
1. **Start demo mode** - Pre-configured critical bins
2. **Wait 5 seconds** - Overflow prediction appears
3. **Wait 10 seconds** - Truck dispatches automatically
4. **Wait 15 seconds** - Emergency vehicle reroutes
5. **Wait 20 seconds** - Truck reaches bin, overflow prevented

## 🔧 Configuration

### Simulation Parameters
- `TICK_INTERVAL`: 5 seconds (real-time)
- `SPEED_MULTIPLIER`: 1x, 5x, 10x, 60x
- `ALERT_THRESHOLD`: 15 minutes to overflow
- `DISPATCH_THRESHOLD`: 3 critical bins
- `REROUTE_THRESHOLD`: 0.6 congestion level

### Map Settings
- **Center**: [12.9255, 80.0983] (Tambaram)
- **Zoom**: 14
- **Tiles**: CartoDB Dark Matter
- **Bounds**: [12.91-12.94, 80.09-80.11]

## 📁 Project Structure

```
urbanmesh/
├── backend/
│   ├── main.py                 # FastAPI entry point
│   ├── models/schemas.py       # Pydantic models
│   ├── simulation/
│   │   ├── engine.py           # Main simulation loop
│   │   ├── bin_updates.py      # Bin fill logic
│   │   ├── traffic.py          # Congestion propagation
│   │   ├── alerts.py           # Alert generation
│   │   └── vehicle_updates.py  # Vehicle movement
│   ├── optimization/
│   │   ├── vrp.py              # Greedy VRP for waste trucks
│   │   └── dijkstra.py         # Emergency routing
│   ├── data/city_graph.py      # Tambaram city graph
│   ├── demo/scenario.py        # Pre-configured demo state
│   └── tests/                  # Unit & property tests
├── frontend/
│   ├── src/
│   │   ├── App.tsx             # Main app component
│   │   ├── components/
│   │   │   ├── MapView.tsx     # Leaflet map
│   │   │   ├── BinMarker.tsx   # Bin visualization
│   │   │   ├── VehicleMarker.tsx
│   │   │   ├── RoadPolyline.tsx
│   │   │   ├── AlertFeed.tsx
│   │   │   ├── ControlPanel.tsx
│   │   │   ├── EventZone.tsx
│   │   │   ├── EventTimeline.tsx
│   │   │   └── StressGauge.tsx
│   │   ├── hooks/useWebSocket.ts
│   │   ├── types/cityState.ts
│   │   └── styles/animations.css
│   └── package.json
├── demo/
│   ├── DEMO_SCRIPT.md          # Complete demo walkthrough
│   └── scenario.py             # Demo configuration
└── README.md
```

## 🎓 Technical Highlights

### Algorithms
- **Greedy VRP**: Nearest-neighbor heuristic for waste collection
- **Dijkstra with Penalties**: Congestion-aware emergency routing
- **EMA Smoothing**: Alpha=0.3 for smooth fill rate transitions
- **Downstream Propagation**: 50% congestion spillover to adjacent roads

### Performance
- **Tick Execution**: <100ms per simulation step
- **Rendering**: 60 FPS at 60x speed
- **WebSocket Throttling**: Max 1 update/sec per client
- **Bundle Size**: <500KB (code-split)

### Correctness Properties (Property-Based Testing)
1. Bin fill level always [0, 100]
2. Congestion level always [0, 1]
3. Vehicle coordinates within Tambaram bounds
4. Overflow prediction accuracy ±1 minute
5. Route validity (all nodes connected)
6. Alert threshold consistency
7. Simulation time monotonicity

## 🐛 Known Limitations

- **Single District**: Currently Tambaram only (expandable to multi-district)
- **Simplified Traffic**: No vehicle-to-vehicle interaction
- **Static Road Network**: No dynamic road closures (except via events)
- **No Historical Data**: Starts from initial state (no persistence)

## 🚧 Future Improvements

- Multi-district support with inter-district routing
- Machine learning for demand forecasting
- Real-time data integration (IoT sensors)
- Mobile app for field workers
- Historical analytics dashboard
- Multi-agent reinforcement learning for optimization

## 📜 License

MIT License - See LICENSE file for details

## 👥 Team

Built for hackathon demonstration of cyber-physical infrastructure systems.

## 🙏 Acknowledgments

- OpenStreetMap for Tambaram road network data
- CartoDB for dark theme map tiles
- Leaflet for map rendering
- FastAPI for backend framework
- React + TypeScript for frontend

---

**UrbanMesh: Preventing failures that haven't occurred yet.**
