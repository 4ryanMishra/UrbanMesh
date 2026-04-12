"""
UrbanMesh Digital Twin - Main FastAPI Application
Real-time predictive digital twin for urban infrastructure in Tambaram, Chennai
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import socketio

# Import components
from api.routes import router as api_router, set_city_state, set_cv_engines
from api.events import router as events_router, set_state_and_sio
from websocket.server import sio, broadcast_state_update, broadcast_stress_update
from models.schemas import CityState
from data.city_graph import NODES, ROADS, VEHICLES
from demo.scenario import create_demo_scenario, get_demo_description
from simulation.engine import run_simulation_tick
from cv.cv_engine import CVEngine
from queue import Queue
from datetime import datetime
import os


# ============================================================================
# Global State
# ============================================================================
_city_state: CityState = None
_simulation_task: asyncio.Task = None
_cv_engines: dict = {}  # Maps road_id -> CVEngine
_cv_queue: Queue = None  # Shared CV queue


def initialize_city_state() -> CityState:
    """
    Initialize city state from static data or demo scenario.
    
    Set environment variable DEMO_MODE=1 to use pre-configured demo scenario.
    """
    # Check if demo mode is enabled
    use_demo = os.environ.get("DEMO_MODE", "0") == "1"
    
    if use_demo:
        print("\n" + "=" * 70)
        print("🎬 DEMO MODE ENABLED - Loading pre-configured scenario")
        print("=" * 70)
        print(get_demo_description())
        
        # Load demo scenario
        demo_data = create_demo_scenario()
        
        return CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=list(demo_data["nodes"].values()),
            roads=list(demo_data["roads"].values()),
            vehicles=list(demo_data["vehicles"].values()),
            alerts=[],
            simulation_speed=60.0  # 60x speed for demo
        )
    else:
        # Standard initialization
        return CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=list(NODES.values()),
            roads=list(ROADS.values()),
            vehicles=list(VEHICLES.values()),
            alerts=[],
            simulation_speed=5.0  # 5x speed - realistic but visible
        )


async def simulation_loop():
    """
    Main simulation loop - runs every 5 seconds (adjusted by speed).
    
    This is the heartbeat of UrbanMesh. Every tick:
    1. Processes CV queue (if CV engines running)
    2. Updates all road congestion
    3. Updates all vehicle positions
    4. Generates alerts
    5. Broadcasts to all connected clients
    """
    global _city_state, _cv_queue
    
    print("🚀 Simulation loop started")
    
    while True:
        try:
            # Calculate wait time based on simulation speed
            # At 1x: wait 5 seconds
            # At 60x: wait 5/60 = 0.083 seconds
            wait_time = 5.0 / _city_state.simulation_speed
            
            # Run simulation tick with CV queue
            _city_state = run_simulation_tick(_city_state, 5.0, cv_queue=_cv_queue)
            
            # Re-sync event API state reference (CRITICAL for event persistence)
            set_state_and_sio(_city_state, sio)
            
            # Update API state
            set_city_state(_city_state)
            
            # Broadcast to all WebSocket clients
            await broadcast_state_update(_city_state)
            
            # Broadcast stress score update
            await broadcast_stress_update(_city_state.stress_score, _city_state.tick)
            
            # Log tick
            if _city_state.tick % 12 == 0:  # Every minute at 1x speed
                print(f"⏱️  Tick {_city_state.tick} | "
                      f"Speed: {_city_state.simulation_speed}x | "
                      f"Time: {_city_state.timestamp.strftime('%H:%M:%S')}")
            
            # Wait for next tick
            await asyncio.sleep(wait_time)
            
        except Exception as e:
            print(f"❌ Error in simulation loop: {e}")
            await asyncio.sleep(1.0)  # Wait before retry


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager - startup and shutdown logic.
    """
    global _city_state, _simulation_task, _cv_engines, _cv_queue
    
    # Startup
    print("=" * 60)
    print("🏙️  UrbanMesh Digital Twin - Starting")
    print("=" * 60)
    
    # Initialize city state
    _city_state = initialize_city_state()
    set_city_state(_city_state)
    set_state_and_sio(_city_state, sio)  # Initialize event API
    print(f"✓ City state initialized: "
          f"{len(_city_state.roads)} roads, {len(_city_state.vehicles)} vehicles")
    
    # Initialize CV queue
    _cv_queue = Queue(maxsize=10)
    print("✓ CV queue initialized")
    
    # Start CV engines for camera roads (MVP: mock engines)
    # Using existing roads from city_graph
    camera_roads = ["ROAD_STN_BUS", "ROAD_BUS_MKT", "ROAD_MKT_RES", "ROAD_BUS_COM"]
    for road_id in camera_roads:
        try:
            cv_engine = CVEngine(
                video_path="mock_video.mp4",  # Mock path
                road_id=road_id,
                frame_skip=3,
                conf_thresh=0.45,
                cv_queue=_cv_queue  # Pass shared queue
            )
            cv_engine.start()
            _cv_engines[road_id] = cv_engine
            print(f"✓ CV engine started for {road_id}")
        except Exception as e:
            print(f"⚠️  Failed to start CV engine for {road_id}: {e}")
    
    # Set CV engines in API routes
    set_cv_engines(_cv_engines)
    print(f"✓ {len(_cv_engines)} CV engines running")
    
    # Start simulation loop
    _simulation_task = asyncio.create_task(simulation_loop())
    print("✓ Simulation loop started")
    
    print("=" * 60)
    print("🌐 Server ready at http://localhost:8000")
    print("📡 WebSocket ready for connections")
    print("📚 API docs at http://localhost:8000/docs")
    print("🎥 Video feed at http://localhost:8000/api/video/frame")
    print("=" * 60)
    
    yield
    
    # Shutdown
    print("\n🛑 Shutting down...")
    
    # Stop CV engines
    for road_id, cv_engine in _cv_engines.items():
        try:
            cv_engine.stop()
            print(f"✓ CV engine stopped for {road_id}")
        except Exception as e:
            print(f"⚠️  Error stopping CV engine for {road_id}: {e}")
    
    if _simulation_task:
        _simulation_task.cancel()
        try:
            await _simulation_task
        except asyncio.CancelledError:
            pass
    print("✓ Simulation loop stopped")


# ============================================================================
# FastAPI App
# ============================================================================

app = FastAPI(
    title="UrbanMesh Digital Twin API",
    description="Real-time simulation and prediction for urban infrastructure",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for hackathon demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)
app.include_router(events_router)

# Initialize event API with state and socket.io
set_state_and_sio(_city_state, sio)

# Mount Socket.IO
socket_app = socketio.ASGIApp(sio, app)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "urbanmesh-api",
        "simulation_running": _simulation_task is not None and not _simulation_task.done()
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "UrbanMesh Digital Twin API",
        "docs": "/docs",
        "health": "/health",
        "websocket": "Socket.IO on same port"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(socket_app, host="0.0.0.0", port=8000)
