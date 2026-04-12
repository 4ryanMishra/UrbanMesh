"""
State Engine for Traffic Intelligence
Processes CV data and computes traffic metrics
"""
import logging
import time
from queue import Queue, Empty
from typing import Dict, List, Optional
from models.schemas import CVFrame, RoadSegment, DensityLevel, ViolationEvent
import math

logger = logging.getLogger(__name__)


class StateEngine:
    """
    State Engine processes CV data and computes traffic metrics
    
    Responsibilities:
    - Drain CV queue and update road states
    - Compute density overrides from CV vehicle counts
    - Classify density levels (LOW/MEDIUM/HIGH)
    - Propagate congestion to adjacent roads
    - Compute risk scores
    """
    
    def __init__(self, road_graph: Dict[str, List[str]]):
        """
        Initialize state engine
        
        Args:
            road_graph: Maps road_id -> list of adjacent road_ids
        """
        self.road_graph = road_graph
        self.violation_history: Dict[str, List[ViolationEvent]] = {}
        logger.info("State Engine initialized")
    
    def process_cv_queue(self, cv_queue: Queue[CVFrame], roads: List[RoadSegment]) -> List[RoadSegment]:
        """
        Drain CV queue and update road states with latest CV data
        
        Args:
            cv_queue: Thread-safe queue containing CVFrame objects
            roads: List of road segments to update
        
        Returns:
            Updated list of road segments
        
        Preconditions:
            - cv_queue is thread-safe
            - roads list contains all roads in network
        
        Postconditions:
            - All frames in queue processed
            - Road states updated with latest CV data
            - Violations stored in history (last 60 seconds)
        """
        # Drain queue (non-blocking)
        frames_processed = 0
        while not cv_queue.empty():
            try:
                cv_frame = cv_queue.get_nowait()
                frames_processed += 1
                
                # Find corresponding road
                road = next((r for r in roads if r.id == cv_frame.road_id), None)
                if road is None:
                    logger.warning(f"Road {cv_frame.road_id} not found")
                    continue
                
                # Update road with CV data
                road.cv_vehicle_count = cv_frame.vehicle_count
                road.has_cv_data = True
                
                # Store violations
                for violation in cv_frame.violations:
                    # Convert to ViolationEvent
                    violation_event = ViolationEvent(
                        id=f"{cv_frame.road_id}_{cv_frame.frame_number}_{violation.type.value}",
                        type=violation.type.value,
                        road_id=cv_frame.road_id,
                        coords=(0.0, 0.0),  # TODO: Get from road coords
                        timestamp=violation.timestamp,
                        severity=violation.severity,
                        frame_number=cv_frame.frame_number
                    )
                    
                    # Add to history
                    if cv_frame.road_id not in self.violation_history:
                        self.violation_history[cv_frame.road_id] = []
                    self.violation_history[cv_frame.road_id].append(violation_event)
                
            except Empty:
                break
            except Exception as e:
                logger.error(f"Error processing CV frame: {e}")
        
        if frames_processed > 0:
            logger.debug(f"Processed {frames_processed} CV frames")
        
        # Prune old violations (>60 seconds)
        current_time = time.time()
        for road_id in self.violation_history:
            self.violation_history[road_id] = [
                v for v in self.violation_history[road_id]
                if current_time - v.timestamp <= 60.0
            ]
        
        # Update violation counts
        for road in roads:
            if road.id in self.violation_history:
                road.recent_violation_count = len(self.violation_history[road.id])
            else:
                road.recent_violation_count = 0
        
        return roads
    
    def compute_density_override(self, road: RoadSegment, cv_vehicle_count: int) -> float:
        """
        Compute congestion level from CV vehicle count
        
        Args:
            road: Road segment
            cv_vehicle_count: Number of vehicles detected by CV
        
        Returns:
            Congestion level in [0.0, 1.0]
        
        Preconditions:
            - cv_vehicle_count >= 0
            - road.has_cv_data == True
        
        Postconditions:
            - Returns value in [0.0, 1.0]
            - 0 vehicles → 0.0, 20+ vehicles → 1.0
            - Linear interpolation between thresholds
        """
        # Linear mapping: 0 vehicles → 0.0, 20+ vehicles → 1.0
        congestion = min(cv_vehicle_count / 20.0, 1.0)
        return congestion
    
    def classify_density(self, congestion_level: float) -> DensityLevel:
        """
        Classify congestion level into LOW/MEDIUM/HIGH
        
        Args:
            congestion_level: Congestion value in [0.0, 1.0]
        
        Returns:
            DensityLevel enum value
        
        Preconditions:
            - 0.0 <= congestion_level <= 1.0
        
        Postconditions:
            - LOW: congestion < 0.3
            - MEDIUM: 0.3 <= congestion < 0.7
            - HIGH: congestion >= 0.7
        """
        if congestion_level < 0.3:
            return DensityLevel.LOW
        elif congestion_level < 0.7:
            return DensityLevel.MEDIUM
        else:
            return DensityLevel.HIGH
    
    def propagate_congestion(self, roads: List[RoadSegment]) -> List[RoadSegment]:
        """
        Propagate congestion to adjacent roads with 1.2× spillover
        
        Args:
            roads: List of road segments
        
        Returns:
            Updated list of road segments
        
        Preconditions:
            - All roads have valid congestion_level in [0.0, 1.0]
        
        Postconditions:
            - Adjacent roads' congestion increased by spillover
            - Congestion capped at 1.0
            - Only propagates if source congestion >= 0.7 (HIGH)
        """
        # Create road lookup
        road_dict = {r.id: r for r in roads}
        
        # Track spillover amounts (don't apply immediately to avoid double-counting)
        spillover_amounts: Dict[str, float] = {}
        
        for road in roads:
            # Only propagate HIGH congestion
            if road.congestion_level >= 0.7:
                # Get adjacent roads
                adjacent_road_ids = self.road_graph.get(road.id, [])
                
                for adj_road_id in adjacent_road_ids:
                    if adj_road_id in road_dict:
                        # Compute spillover (1.2× source congestion, then 50% of that)
                        spillover = road.congestion_level * 1.2 * 0.5
                        
                        # Accumulate spillover
                        if adj_road_id not in spillover_amounts:
                            spillover_amounts[adj_road_id] = 0.0
                        spillover_amounts[adj_road_id] += spillover
        
        # Apply spillover amounts
        for road_id, spillover in spillover_amounts.items():
            road = road_dict[road_id]
            road.congestion_level = min(road.congestion_level + spillover, 1.0)
        
        return roads
    
    def compute_risk_score(self, road: RoadSegment) -> float:
        """
        Compute risk score: density×0.5 + violation_pressure×0.5, scaled to 0-100
        
        Args:
            road: Road segment
        
        Returns:
            Risk score in [0.0, 100.0]
        
        Preconditions:
            - road.congestion_level in [0.0, 1.0]
            - road.recent_violation_count >= 0
        
        Postconditions:
            - Returns value in [0.0, 100.0]
            - Higher density → higher risk
            - More violations → higher risk
            - Equal weighting (50% density, 50% violations)
        """
        # Compute violation pressure (capped at 1.0)
        violation_pressure = min(road.recent_violation_count / 10.0, 1.0)
        
        # Compute risk score
        risk = (road.congestion_level * 0.5 + violation_pressure * 0.5) * 100.0
        
        return risk
    
    def compute_time_of_day_density(self, road: RoadSegment, current_hour: int) -> float:
        """
        Compute density for non-camera roads using time-of-day multipliers
        
        Args:
            road: Road segment
            current_hour: Current hour (0-23)
        
        Returns:
            Congestion level in [0.0, 1.0]
        
        Preconditions:
            - 0 <= current_hour <= 23
            - road.has_cv_data == False
        
        Postconditions:
            - Returns value in [0.0, 1.0]
            - Based on time-of-day patterns
        """
        # Simple time-of-day pattern
        # Peak hours: 8-10 AM, 5-7 PM
        # Off-peak: midnight-6 AM
        
        if 8 <= current_hour <= 10 or 17 <= current_hour <= 19:
            # Peak hours: high congestion
            base_congestion = 0.7
        elif 6 <= current_hour <= 8 or 10 <= current_hour <= 17 or 19 <= current_hour <= 22:
            # Normal hours: medium congestion
            base_congestion = 0.4
        else:
            # Off-peak: low congestion
            base_congestion = 0.15
        
        # Add some randomness (±20%)
        import random
        variation = random.uniform(-0.2, 0.2)
        congestion = max(0.0, min(1.0, base_congestion + variation * base_congestion))
        
        return congestion
    
    def get_recent_violations(self) -> List[ViolationEvent]:
        """
        Get all recent violations (last 60 seconds) across all roads
        
        Returns:
            List of ViolationEvent objects
        """
        all_violations = []
        for road_id, violations in self.violation_history.items():
            all_violations.extend(violations)
        
        # Sort by timestamp (newest first)
        all_violations.sort(key=lambda v: v.timestamp, reverse=True)
        
        return all_violations
