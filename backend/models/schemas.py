"""
Pydantic data models for UrbanMesh Digital Twin
All entities with validation and type safety
"""
from typing import List, Dict, Optional, Literal, Tuple
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import numpy as np


class ViolationType(Enum):
    """Types of traffic violations detected by CV engine"""
    SIGNAL_VIOLATION = "signal_violation"
    WRONG_LANE = "wrong_lane"
    NO_HELMET = "no_helmet"
    NO_SEATBELT = "no_seatbelt"


class DensityLevel(Enum):
    """Traffic density classification levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class BoundingBox:
    """Bounding box for detected object"""
    x1: int
    y1: int
    x2: int
    y2: int
    confidence: float
    class_id: int
    class_name: str


@dataclass
class Violation:
    """Traffic violation detected in CV frame"""
    type: ViolationType
    bbox: BoundingBox
    timestamp: float
    road_id: str
    severity: float  # 0.0-1.0


@dataclass
class CVFrame:
    """Computer vision processed frame with detections and violations"""
    frame_number: int
    timestamp: float
    annotated_frame: np.ndarray  # BGR image with bboxes
    detections: List[BoundingBox]
    violations: List[Violation]
    vehicle_count: int
    road_id: str


class ViolationEvent(BaseModel):
    """Traffic violation event for API/WebSocket"""
    id: str = Field(..., description="Violation ID")
    type: str = Field(..., description="Violation type (signal_violation, wrong_lane, no_helmet, no_seatbelt)")
    road_id: str = Field(..., description="Road where violation occurred")
    coords: Tuple[float, float] = Field(..., description="Lat/lon coordinates")
    timestamp: float = Field(..., description="Unix timestamp")
    severity: float = Field(..., ge=0.0, le=1.0, description="Violation severity 0.0-1.0")
    frame_number: int = Field(..., description="Video frame number")


class Coordinates(BaseModel):
    """Geographic coordinates with Tambaram bounds validation"""
    lat: float = Field(..., ge=12.91, le=12.94, description="Latitude (Tambaram bounds)")
    lon: float = Field(..., ge=80.09, le=80.11, description="Longitude (Tambaram bounds)")


class Node(BaseModel):
    """City graph node (station, market, etc.)"""
    id: str = Field(..., description="Node ID (e.g., NODE_STN)")
    name: str = Field(..., description="Human-readable name")
    coords: Coordinates
    type: Literal["station", "bus_stand", "market", "residential", "commercial", "disposal", "junction", "hospital", "traffic_control"]
    time_multiplier: Dict[int, float] = Field(
        default_factory=dict,
        description="Hour -> multiplier for waste generation"
    )


class RoadSegment(BaseModel):
    """Road segment with traffic congestion"""
    id: str = Field(..., description="Road ID (e.g., ROAD_STN_BUS)")
    from_node: str = Field(..., description="Start node ID")
    to_node: str = Field(..., description="End node ID")
    coords: List[Coordinates] = Field(..., description="Polyline points")
    base_travel_time: float = Field(..., gt=0.0, description="Base travel time (minutes)")
    congestion_level: float = Field(default=0.0, ge=0.0, le=1.0, description="0.0=clear, 1.0=jammed")
    current_travel_time: float = Field(..., gt=0.0, description="Congestion-adjusted time")
    vehicle_count: int = Field(default=0, ge=0, description="Vehicles on segment")
    cv_vehicle_count: Optional[int] = Field(None, description="CV-detected vehicle count")
    has_cv_data: bool = Field(default=False, description="Whether road has CV camera data")
    recent_violation_count: int = Field(default=0, ge=0, description="Violations in last 60 seconds")
    ml_congestion_prob: float = Field(default=0.0, ge=0.0, le=1.0, description="ML predicted congestion probability")
    ml_violation_prob: float = Field(default=0.0, ge=0.0, le=1.0, description="ML predicted violation probability")


class Vehicle(BaseModel):
    """Emergency vehicle, bike, or car"""
    id: str = Field(..., description="Vehicle ID (e.g., BIKE_01, CAR_01)")
    type: Literal["emergency", "bike", "car"]
    coords: Coordinates
    status: Literal["idle", "en_route", "emergency"] = Field(default="idle")
    route: List[str] = Field(default_factory=list, description="Ordered node IDs")
    current_segment_index: int = Field(default=0, ge=0)
    progress: float = Field(default=0.0, ge=0.0, le=1.0, description="Progress on segment")
    eta: Optional[float] = Field(None, description="Minutes to destination")


class Alert(BaseModel):
    """System alert for critical conditions"""
    id: str = Field(..., description="Alert ID")
    type: Literal["traffic_jam", "emergency_delay"]
    severity: Literal["low", "medium", "high", "critical"]
    message: str = Field(..., description="Alert message")
    entity_id: str = Field(..., description="Road ID")
    countdown: Optional[float] = Field(None, description="Minutes until event")
    timestamp: datetime = Field(default_factory=datetime.now)


class CityState(BaseModel):
    """Complete city state snapshot"""
    timestamp: datetime = Field(default_factory=datetime.now)
    tick: int = Field(default=0, ge=0, description="Simulation tick counter")
    nodes: List[Node]
    roads: List[RoadSegment]
    vehicles: List[Vehicle]
    alerts: List[Alert] = Field(default_factory=list)
    violations: List[ViolationEvent] = Field(default_factory=list, description="Recent traffic violations")
    simulation_speed: float = Field(default=1.0, gt=0.0, le=100.0, description="Speed multiplier")
    active_events: Dict[str, dict] = Field(default_factory=dict, description="Active scenario events")
    stress_score: float = Field(default=0.0, ge=0.0, le=100.0, description="District stress score")
