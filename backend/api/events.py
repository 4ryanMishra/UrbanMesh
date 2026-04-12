"""
Event API endpoints for scenario injection
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import uuid4

from models.events import EVENT_PRESETS
from simulation.event_overlay import get_adjacent_nodes

router = APIRouter(prefix="/api/events", tags=["events"])

# Global state reference (will be set by main.py)
_city_state = None
_sio = None


def set_state_and_sio(state, sio):
    """Set global references to city state and socket.io server"""
    global _city_state, _sio
    _city_state = state
    _sio = sio


class EventActivationRequest(BaseModel):
    """Request to activate an event"""
    preset: str  # e.g. 'CONCERT', 'RAIN', etc.
    target_nodes: List[str]  # e.g. ['NODE_MKT']
    custom_config: Optional[dict] = None  # For CUSTOM events


@router.post("/activate")
async def activate_event(payload: EventActivationRequest):
    """
    Activate a scenario event from preset or custom config.
    Event starts immediately and modifies simulation parameters.
    """
    if _city_state is None:
        raise HTTPException(status_code=500, detail="City state not initialized")
    
    # Get event configuration
    if payload.preset in EVENT_PRESETS:
        config = EVENT_PRESETS[payload.preset].copy()
    elif payload.custom_config:
        config = payload.custom_config
    else:
        raise HTTPException(status_code=400, detail="Invalid preset or missing custom_config")
    
    # Get adjacent nodes for spillover effect
    spillover_nodes = get_adjacent_nodes(payload.target_nodes, _city_state)
    
    # Get zone center coordinates from first target node
    zone_center = None
    if payload.target_nodes:
        for node in _city_state.nodes:
            if node.id == payload.target_nodes[0]:
                zone_center = {'lat': node.coords.lat, 'lon': node.coords.lon}
                break
    
    # Create event
    event_id = str(uuid4())
    event = {
        'event_id': event_id,
        'event_type': payload.preset if payload.preset in EVENT_PRESETS else 'CUSTOM',
        'primary_nodes': payload.target_nodes,
        'spillover_nodes': spillover_nodes,
        'zone_center': zone_center,
        'start_sim_time': _city_state.timestamp,
        'active': True,
        'elapsed_minutes': 0.0,
        **config
    }
    
    # Add to active events
    _city_state.active_events[event_id] = event
    
    # Broadcast to all clients (convert datetime to string for JSON serialization)
    if _sio:
        event_serializable = event.copy()
        if event_serializable.get('start_sim_time'):
            event_serializable['start_sim_time'] = event_serializable['start_sim_time'].isoformat()
        await _sio.emit('event:activated', event_serializable)
    
    return {
        'status': 'active',
        'event_id': event_id,
        'event': event
    }


@router.post("/{event_id}/cancel")
async def cancel_event(event_id: str):
    """Cancel an active event"""
    if _city_state is None:
        raise HTTPException(status_code=500, detail="City state not initialized")
    
    if event_id not in _city_state.active_events:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Remove event
    del _city_state.active_events[event_id]
    
    # Broadcast cancellation
    if _sio:
        await _sio.emit('event:cancelled', {'event_id': event_id})
    
    return {'status': 'cancelled', 'event_id': event_id}


@router.get("/active")
async def get_active_events():
    """Get all currently active events"""
    if _city_state is None:
        raise HTTPException(status_code=500, detail="City state not initialized")
    
    return list(_city_state.active_events.values())


@router.get("/presets")
async def get_event_presets():
    """Get available event preset catalog"""
    return EVENT_PRESETS
