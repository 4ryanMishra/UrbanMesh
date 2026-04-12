"""
Socket.IO WebSocket server for real-time updates
"""
import socketio
from models.schemas import CityState
from typing import Optional

# Create Socket.IO async server
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins='*',  # Allow all origins for hackathon demo
    logger=False,
    engineio_logger=False
)

# Track connected clients
connected_clients = set()


@sio.event
async def connect(sid, environ):
    """
    Client connected to WebSocket.
    
    Args:
        sid: Session ID
        environ: WSGI environment
    """
    connected_clients.add(sid)
    print(f"✓ Client {sid[:8]} connected (total: {len(connected_clients)})")


@sio.event
async def disconnect(sid):
    """
    Client disconnected from WebSocket.
    
    Args:
        sid: Session ID
    """
    connected_clients.discard(sid)
    print(f"✗ Client {sid[:8]} disconnected (total: {len(connected_clients)})")


async def broadcast_state_update(state: CityState):
    """
    Broadcast city state update to all connected clients.
    
    Args:
        state: Current city state to broadcast
    """
    if not connected_clients:
        return  # No clients connected, skip broadcast
    
    # Convert state to dict for JSON serialization
    state_dict = state.model_dump(mode='json')
    
    # Broadcast to all connected clients
    await sio.emit('state_update', state_dict)


async def broadcast_alert(alert_dict: dict):
    """
    Broadcast new alert to all connected clients.
    
    Args:
        alert_dict: Alert data as dictionary
    """
    if not connected_clients:
        return
    
    await sio.emit('alert', alert_dict)


async def send_initial_state(sid: str, state: CityState):
    """
    Send initial state to a specific client.
    
    Args:
        sid: Session ID of client
        state: Current city state
    """
    state_dict = state.model_dump(mode='json')
    await sio.emit('state_update', state_dict, room=sid)


async def broadcast_stress_update(stress_score: float, tick: int):
    """
    Broadcast stress score update to all connected clients.
    
    Args:
        stress_score: Current stress score (0-100)
        tick: Current simulation tick
    """
    if not connected_clients:
        return
    
    await sio.emit('stress:update', {
        'stress_score': stress_score,
        'tick': tick
    })
