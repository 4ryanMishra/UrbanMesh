"""
Data Generator for ML Training
Generates training data from headless simulation for dual Random Forest models
"""
import logging
from typing import List, Dict, Any, Optional
import math

logger = logging.getLogger(__name__)

# Global variable to store final state for testing
_last_simulation_state: Optional[Any] = None


def generate_training_data(num_ticks: int = 1000) -> List[Dict[str, Any]]:
    """
    Generate training data from headless simulation
    
    Runs headless simulation for specified ticks and records:
    - Features: density_history (5 ticks), violation_rate_history (5 ticks),
                hour_sin/cos, event_flags
    - Labels: congestion_in_15min (binary), violation_in_10_ticks (binary)
    
    Args:
        num_ticks: Number of simulation ticks to run (default 1000)
    
    Returns:
        List of training samples, each containing features and labels
    
    Preconditions:
        - num_ticks >= 1000 (minimum samples for training)
        - Simulation engine available for headless execution
    
    Postconditions:
        - Returns >= 1000 training samples
        - Each sample has all required features and labels
        - Features normalized to appropriate ranges
        - Labels are binary (0 or 1)
    """
    from datetime import datetime
    import sys
    from pathlib import Path
    
    # Add backend directory to path for imports
    backend_dir = Path(__file__).parent.parent
    if str(backend_dir) not in sys.path:
        sys.path.insert(0, str(backend_dir))
    
    from models.schemas import CityState
    from data.city_graph import NODES, ROADS, VEHICLES
    from simulation.engine import run_simulation_tick
    
    logger.info(f"Generating training data with {num_ticks} ticks")
    
    # Initialize headless simulation
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=list(NODES.values()),
        roads=list(ROADS.values()),
        vehicles=list(VEHICLES.values()),
        alerts=[],
        simulation_speed=1.0  # Normal speed for training data generation
    )
    
    logger.info("Initialized headless simulation")
    
    # Run simulation for specified ticks
    for tick in range(num_ticks):
        # Run one simulation tick (5 seconds delta)
        state = run_simulation_tick(state, delta_time=5.0)
        
        # Log progress every 100 ticks
        if (tick + 1) % 100 == 0:
            logger.info(f"Completed tick {tick + 1}/{num_ticks}")
    
    logger.info(f"Completed {num_ticks} simulation ticks")
    
    # Store final state for testing verification
    global _last_simulation_state
    _last_simulation_state = state
    
    # TODO: For MVP, return empty training data
    # Full implementation in Tasks 5.1.4-5.1.11 will:
    # - Record density history (5 ticks) per road
    # - Record violation rate history (5 ticks) per road
    # - Record hour_sin, hour_cos for time-of-day
    # - Record event flags (concert, rain, closure)
    # - Label congestion_in_15min (binary: 0 or 1)
    # - Label violation_in_10_ticks (binary: 0 or 1)
    
    training_data = []
    
    logger.info(f"Generated {len(training_data)} training samples (MVP: returning empty for now)")
    return training_data


def get_last_simulation_state():
    """
    Get the final state from the last simulation run.
    
    This is a helper function for testing to verify that the simulation
    ran correctly and the tick counter incremented as expected.
    
    Returns:
        The final CityState from the last simulation run, or None if no
        simulation has been run yet.
    """
    return _last_simulation_state
