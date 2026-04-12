"""
Scenario Event Models and Presets
Enables "what-if" scenario injection into the simulation
"""
from pydantic import BaseModel, Field, validator
from typing import Literal, Optional
from datetime import datetime


class ScenarioEvent(BaseModel):
    """
    A scenario event that modifies simulation parameters.
    Events are overlays - they never mutate base rates.
    """
    event_id: str
    event_type: Literal['CONCERT', 'RAIN', 'SPORTS', 'RUSH_HOUR', 'INFRASTRUCTURE_FAILURE', 'CUSTOM']
    label: str
    icon: str
    
    # Spatial targeting
    primary_nodes: list[str]  # e.g. ['NODE_MKT']
    spillover_nodes: list[str] = []  # adjacent nodes affected at reduced intensity
    spillover_factor: float = 0.5  # multiplier reduction for spillover
    
    # Temporal
    start_sim_time: Optional[datetime] = None  # None = start immediately
    duration_minutes: float = 60
    active: bool = False
    elapsed_minutes: float = 0.0
    
    # Infrastructure impact multipliers
    violation_multiplier: float = Field(1.0, ge=0.1, le=10.0)
    traffic_multiplier: float = Field(1.0, ge=0.1, le=10.0)
    speed_factor: float = Field(1.0, ge=0.1, le=1.0)  # ≤1.0 only (degradation)
    capacity_factor: float = Field(1.0, ge=0.1, le=1.0)  # ≤1.0 only (degradation)
    
    # Custom descriptor
    crowd_size: Optional[int] = None
    description: Optional[str] = None
    
    # Visual config
    zone_color: str = '#7B1FA2'
    zone_radius_meters: int = 300
    
    @validator('speed_factor', 'capacity_factor')
    def must_be_degradation(cls, v):
        assert v <= 1.0, 'Speed and capacity factors can only reduce (≤ 1.0)'
        return v


# Event preset library
EVENT_PRESETS = {
    'CONCERT': {
        'label': 'Concert / Festival',
        'icon': '🎪',
        'violation_multiplier': 3.5,
        'traffic_multiplier': 2.5,
        'speed_factor': 0.5,
        'capacity_factor': 0.8,
        'spillover_factor': 0.5,
        'duration_minutes': 180,
        'zone_color': '#7B1FA2',
        'zone_radius_meters': 350,
    },
    'RAIN': {
        'label': 'Heavy Rain',
        'icon': '🌧️',
        'violation_multiplier': 1.2,
        'traffic_multiplier': 1.0,
        'speed_factor': 0.55,
        'capacity_factor': 0.70,
        'spillover_factor': 1.0,  # rain affects everything
        'duration_minutes': 60,
        'zone_color': '#1565C0',
        'zone_radius_meters': 9999,  # district-wide
    },
    'SPORTS': {
        'label': 'Sports Event',
        'icon': '🏟️',
        'violation_multiplier': 2.8,
        'traffic_multiplier': 3.0,
        'speed_factor': 0.45,
        'capacity_factor': 0.75,
        'spillover_factor': 0.6,
        'duration_minutes': 120,
        'zone_color': '#E64A19',
        'zone_radius_meters': 400,
    },
    'RUSH_HOUR': {
        'label': 'Rush Hour',
        'icon': '🚇',
        'violation_multiplier': 1.6,
        'traffic_multiplier': 2.8,
        'speed_factor': 0.65,
        'capacity_factor': 0.9,
        'spillover_factor': 0.7,
        'duration_minutes': 90,
        'zone_color': '#F9A825',
        'zone_radius_meters': 280,
    },
    'INFRASTRUCTURE_FAILURE': {
        'label': 'Road Closure',
        'icon': '🔥',
        'violation_multiplier': 1.0,
        'traffic_multiplier': 1.0,
        'speed_factor': 0.0,  # full block
        'capacity_factor': 0.0,  # full block
        'spillover_factor': 0.0,
        'duration_minutes': 30,
        'zone_color': '#B71C1C',
        'zone_radius_meters': 100,
    },
}
