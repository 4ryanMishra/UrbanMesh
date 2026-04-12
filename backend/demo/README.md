# UrbanMesh Demo Scenario

## Overview

This directory contains the pre-configured demo scenario for the UrbanMesh Digital Twin platform. The scenario is designed to showcase the system's predictive and autonomous capabilities in a compelling 20-30 second "wow moment" demo at 60x simulation speed.

## Demo Narrative

The demo follows a 5-stage narrative that demonstrates the complete system capabilities:

### Stage 1: City is Alive (0-5 seconds)
- Multiple vehicles moving through the city
- Bins filling at different rates based on location
- Traffic flowing with varying congestion levels
- System monitoring all infrastructure in real-time

### Stage 2: Infrastructure Stress Emerges (5-10 seconds)
- Market Street bins reach critical levels (83-85%)
- Overflow predictions trigger (7-10 minutes until overflow)
- Alert feed displays countdown timers
- Bins pulse red with prediction halos

### Stage 3: System Intervention (10-15 seconds)
- Waste truck automatically dispatched to Market Street
- VRP optimization calculates optimal collection route
- Truck route displayed with animated cyan dashes
- System responds autonomously without human input

### Stage 4: Autonomous Adjustment (15-20 seconds)
- Emergency vehicle encounters heavy congestion at Bus Stand
- Dijkstra algorithm calculates alternative route
- Vehicle reroutes around congestion automatically
- Blue glowing route shows new path

### Stage 5: System Stabilization (20-25 seconds)
- Waste truck reaches critical bins
- Bins collected and reset to 0%
- Overflow prevented
- System returns to normal monitoring state

## Files

- `scenario.py` - Main scenario configuration with pre-filled bins, traffic, and vehicle positions
- `test_scenario.py` - Validation tests to ensure scenario meets requirements
- `README.md` - This file

## Usage

### Enabling Demo Mode

Set the `DEMO_MODE` environment variable to activate the pre-configured scenario:

**Linux/Mac:**
```bash
export DEMO_MODE=1
python backend/main.py
```

**Windows CMD:**
```cmd
set DEMO_MODE=1
python backend/main.py
```

**Windows PowerShell:**
```powershell
$env:DEMO_MODE=1
python backend/main.py
```

### Running Tests

Validate the demo scenario before deployment:

```bash
python backend/demo/test_scenario.py
```

This will verify:
- ✅ 3 critical bins at Market Street (83-85%)
- ✅ 4 warning bins across city (70-78%)
- ✅ 4 congested roads at Bus Stand area
- ✅ 4 idle waste trucks ready for dispatch
- ✅ 2 emergency vehicles on patrol
- ✅ Overflow predictions within 7-10 minutes
- ✅ All coordinates within Tambaram bounds

### Viewing Demo Description

```bash
python backend/demo/scenario.py
```

This displays the complete scenario configuration with:
- Initial bin fill levels
- Traffic congestion patterns
- Vehicle positions and routes
- Expected demo flow timeline
- Visual impact highlights

## Scenario Configuration

### Critical Bins (Market Street)
- **BIN_MKT_01**: 83.0% fill, 2.0%/min rate → 8.5 min to overflow
- **BIN_MKT_03**: 84.5% fill, 2.2%/min rate → 7.0 min to overflow
- **BIN_MKT_05**: 82.0% fill, 2.1%/min rate → 8.6 min to overflow

### Warning Bins
- **BIN_MKT_02**: 72.0% fill (Market)
- **BIN_MKT_04**: 75.0% fill (Market)
- **BIN_BUS_01**: 70.0% fill (Bus Stand)
- **BIN_BUS_03**: 78.0% fill (Bus Stand)

### Traffic Congestion (Bus Stand Area)
- **ROAD_BUS_STN**: 85% congestion (RED - Heavy)
- **ROAD_BUS_MKT**: 75% congestion (ORANGE - Heavy)
- **ROAD_STN_BUS**: 70% congestion (ORANGE - Moderate)
- **ROAD_BUS_COM**: 50% congestion (AMBER - Moderate)

### Vehicle Positioning
**Waste Trucks:**
- TRUCK_01: IDLE at Station (ready for dispatch)
- TRUCK_02: IDLE at Residential (ready for dispatch)
- TRUCK_03: EN_ROUTE through Commercial (city alive effect)
- TRUCK_04: IDLE at Disposal Point
- TRUCK_05: EN_ROUTE through Bus Stand
- TRUCK_06: IDLE at Market (closest to critical bins - will be dispatched first)

**Emergency Vehicles:**
- EMERGENCY_01: Starting route through congested Bus Stand (will reroute)
- EMERGENCY_02: Patrolling clear residential areas

## Key Demo Highlights

### Predictive Capabilities
- ✅ Overflow warnings 7-10 minutes before failure
- ✅ Time-of-day multipliers affect fill rates
- ✅ Congestion propagation downstream
- ✅ Real-time prediction updates

### Autonomous Operations
- ✅ Automatic waste truck dispatch (no human input)
- ✅ VRP optimization for collection routes
- ✅ Emergency vehicle rerouting around congestion
- ✅ Dijkstra pathfinding with congestion penalties

### Visual Impact
- ✅ Market bins pulsing red (critical status)
- ✅ Bus Stand roads glowing red (heavy congestion)
- ✅ Waste truck route animated (cyan flowing dashes)
- ✅ Emergency vehicle route glowing blue
- ✅ Alert feed with countdown timers
- ✅ Smooth vehicle interpolation along roads

## Requirements Validated

This demo scenario validates the following requirements from the spec:

- **Requirement 25.3**: Demonstrate overflow prediction with 15-minute lead time
- **Requirement 25.4**: Demonstrate automatic waste truck dispatch to critical bins
- **Requirement 25.5**: Demonstrate traffic congestion propagation downstream
- **Requirement 25.9**: Display all 22 bins with realistic fill patterns

## Simulation Speed

The demo runs at **60x speed** for optimal presentation:
- Real-time: 5 seconds per tick
- Demo speed: 5/60 = 0.083 seconds per tick
- 20-30 seconds of demo = 20-30 minutes of simulated time

This allows the complete narrative to unfold naturally within the demo timeframe while maintaining smooth animations at 60 FPS.

## Troubleshooting

### Demo not loading
- Ensure `DEMO_MODE=1` is set before starting the server
- Check that all imports are working: `python backend/demo/test_scenario.py`

### Bins not reaching critical
- Verify time-of-day multipliers are active
- Check that simulation speed is set to 60x
- Ensure bin fill rates are configured correctly (2.0-2.2%/min)

### Trucks not dispatching
- Verify at least 3 bins are at critical status (>85%)
- Check that trucks are in idle status
- Ensure VRP optimization is enabled

### Emergency vehicle not rerouting
- Verify Bus Stand roads have >60% congestion
- Check that emergency vehicle route passes through congested area
- Ensure Dijkstra rerouting is enabled

## Integration with Main Application

The demo scenario integrates seamlessly with the main application through the `initialize_city_state()` function in `backend/main.py`:

```python
def initialize_city_state() -> CityState:
    """Initialize city state from static data or demo scenario."""
    use_demo = os.environ.get("DEMO_MODE", "0") == "1"
    
    if use_demo:
        demo_data = create_demo_scenario()
        return CityState(
            timestamp=datetime.now(),
            tick=0,
            nodes=list(demo_data["nodes"].values()),
            bins=list(demo_data["bins"].values()),
            roads=list(demo_data["roads"].values()),
            vehicles=list(demo_data["vehicles"].values()),
            alerts=[],
            simulation_speed=60.0  # 60x speed for demo
        )
    else:
        # Standard initialization...
```

## Demo Presentation Tips

1. **Start with map overview**: Show the entire Tambaram area with all infrastructure
2. **Highlight Market Street**: Zoom to Market area to show critical bins pulsing
3. **Show alert feed**: Point out countdown timers and overflow predictions
4. **Follow truck dispatch**: Watch TRUCK_06 receive route and start moving
5. **Demonstrate rerouting**: Show EMERGENCY_01 avoiding congested Bus Stand
6. **Show resolution**: Watch truck reach bins and prevent overflow

## Future Enhancements

Potential improvements for the demo scenario:

- [ ] Add time-travel projection to show future state
- [ ] Include analytics dashboard with stress scores
- [ ] Add manual vehicle dispatch controls
- [ ] Create multiple scenario presets (rush hour, night, weekend)
- [ ] Add scenario recording/playback functionality
- [ ] Include performance metrics overlay

---

**Created for**: UrbanMesh Digital Twin Platform  
**Purpose**: Hackathon Demo - "Wow Moment" Showcase  
**Duration**: 20-30 seconds at 60x speed  
**Status**: ✅ Ready for deployment
