"""
REST API endpoints for UrbanMesh
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field
from models.schemas import CityState, ViolationEvent
from typing import Optional, List

router = APIRouter(prefix="/api", tags=["api"])

# Global state (will be managed by simulation loop)
_city_state: Optional[CityState] = None
_cv_engines: dict = {}  # Maps road_id -> CVEngine instance


def set_city_state(state: CityState):
    """Set the global city state (called by simulation loop)"""
    global _city_state
    _city_state = state


def set_cv_engines(cv_engines: dict):
    """Set the global CV engines (called by main)"""
    global _cv_engines
    _cv_engines = cv_engines


def get_city_state() -> CityState:
    """Get the current city state"""
    if _city_state is None:
        raise HTTPException(status_code=503, detail="Simulation not initialized")
    return _city_state


# ============================================================================
# Request/Response Models
# ============================================================================

class SimulationSpeedRequest(BaseModel):
    """Request to change simulation speed"""
    speed: float = Field(..., gt=0.0, le=100.0, description="Speed multiplier (1x-100x)")


class SimulationSpeedResponse(BaseModel):
    """Response after speed change"""
    status: str
    speed: float
    message: str


class TimeTravelRequest(BaseModel):
    """Request to project future state"""
    offset_minutes: float = Field(..., ge=0.0, le=60.0, description="Minutes into future")


class ChaosModeRequest(BaseModel):
    """Request to toggle chaos mode"""
    enabled: bool = Field(..., description="Enable or disable chaos mode")


# ============================================================================
# Endpoints
# ============================================================================

@router.get("/state", response_model=CityState)
async def get_initial_state():
    """
    Get complete current city state.
    
    This is called by the frontend on initial load to bootstrap the application.
    After this, the frontend receives updates via WebSocket.
    
    Returns:
        Complete CityState with all bins, roads, vehicles, alerts
    """
    return get_city_state()


@router.post("/simulation/speed", response_model=SimulationSpeedResponse)
async def set_simulation_speed(request: SimulationSpeedRequest):
    """
    Change simulation speed multiplier.
    
    Args:
        request: Speed multiplier (1x = real-time, 60x = 1 min per second)
    
    Returns:
        Confirmation with new speed
    """
    global _city_state
    if _city_state is None:
        raise HTTPException(status_code=503, detail="Simulation not initialized")
    
    # Update the simulation speed
    _city_state.simulation_speed = request.speed
    
    return SimulationSpeedResponse(
        status="ok",
        speed=request.speed,
        message=f"Simulation speed set to {request.speed}x"
    )


@router.post("/simulation/time-travel", response_model=CityState)
async def time_travel(request: TimeTravelRequest):
    """
    Project future state by running simulation forward.
    
    This does NOT affect the current simulation - it creates a copy,
    runs it forward, and returns the projected state.
    
    Args:
        request: Minutes to project into future (0-60)
    
    Returns:
        Projected CityState at future time
    """
    from simulation.engine import run_simulation_tick
    import copy
    
    # Create a copy of current state
    current_state = get_city_state()
    future_state = current_state.model_copy(deep=True)
    
    # Calculate number of ticks (5-second ticks)
    ticks = int(request.offset_minutes * 60 / 5)
    
    # Run simulation forward
    for _ in range(ticks):
        future_state = run_simulation_tick(future_state, 5.0)
    
    return future_state


@router.get("/stress")
async def get_stress_score():
    """
    Get current district stress score (0-100).
    
    The stress score represents overall city health, combining:
    - Traffic pressure (55%): road congestion levels
    - Emergency risk (35%): blocked routes for emergency vehicles
    - Event boost: +10 per active scenario event
    
    Returns:
        Stress score and breakdown by component
    """
    state = get_city_state()
    
    return {
        "stress_score": state.stress_score,
        "timestamp": state.timestamp.isoformat(),
        "tick": state.tick,
        "active_events": len(state.active_events)
    }


@router.get("/video/frame")
async def get_video_frame(road_id: Optional[str] = None):
    """
    Get latest annotated video frame from CV engine.
    
    Args:
        road_id: Optional road ID to get frame from specific camera.
                 If not provided, returns frame from first available camera.
    
    Returns:
        JPEG-encoded frame with bounding boxes and violation overlays
    """
    global _cv_engines
    
    if not _cv_engines:
        raise HTTPException(status_code=503, detail="No CV engines running")
    
    # Get frame from specified road or first available
    if road_id:
        if road_id not in _cv_engines:
            raise HTTPException(status_code=404, detail=f"No camera on road {road_id}")
        cv_engine = _cv_engines[road_id]
    else:
        # Get first available engine
        cv_engine = next(iter(_cv_engines.values()))
    
    # Get latest frame
    frame_bytes = cv_engine.get_latest_frame()
    
    if frame_bytes is None:
        raise HTTPException(status_code=503, detail="No frame available yet")
    
    return Response(content=frame_bytes, media_type="image/jpeg")


@router.get("/violations", response_model=List[ViolationEvent])
async def get_violations():
    """
    Get recent traffic violations (last 60 seconds).
    
    Returns:
        List of ViolationEvent objects sorted by timestamp (newest first)
    """
    state = get_city_state()
    
    # Return violations from state (already filtered to last 60 seconds by state engine)
    return state.violations


@router.post("/simulation/chaos-mode")
async def set_chaos_mode(request: ChaosModeRequest):
    """
    Toggle chaos mode (high stress scenario).
    
    Args:
        request: Enable or disable chaos mode
    
    Returns:
        Confirmation with chaos mode status
    """
    # For now, just acknowledge the request
    # In a full implementation, this would trigger multiple random events
    return {
        "status": "ok",
        "chaos_mode": request.enabled,
        "message": f"Chaos mode {'enabled' : 'disabled'}"
    }
