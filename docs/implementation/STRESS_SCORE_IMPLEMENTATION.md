# Stress Score Implementation - Task 8.5.4

## Overview
Implemented district stress score calculation (0-100) that represents overall city health for the UrbanMesh Digital Twin platform.

## Files Created/Modified

### New Files
1. **`backend/simulation/stress.py`**
   - `calc_stress_score()` - Main function calculating stress score
   - `_calc_waste_pressure()` - Calculates waste pressure from bin fill levels
   - `_calc_traffic_pressure()` - Calculates traffic pressure from congestion
   - `_calc_emergency_risk()` - Calculates emergency risk from blocked routes

2. **`backend/tests/test_stress_score.py`**
   - 10 comprehensive tests covering bounds, components, and edge cases
   - Tests verify stress score stays in [0, 100] range
   - Tests verify components increase with worse conditions

3. **`backend/tests/test_stress_api.py`**
   - 3 integration tests verifying stress score in simulation
   - Tests verify stress score updates correctly in state
   - Tests verify stress score changes with city conditions

### Modified Files
1. **`backend/simulation/engine.py`**
   - Added import for `calc_stress_score`
   - Added Step 5 to calculate stress score after state update
   - Stress score is calculated every simulation tick

2. **`backend/api/routes.py`**
   - Added GET `/api/stress` endpoint
   - Returns stress score, timestamp, tick, and active events count

3. **`backend/websocket/server.py`**
   - Added `broadcast_stress_update()` function
   - Emits `stress:update` WebSocket event with score and tick

4. **`backend/main.py`**
   - Added import for `broadcast_stress_update`
   - Added call to broadcast stress update every tick

## Stress Score Formula

```
base_stress = waste_pressure×0.45 + traffic_pressure×0.35 + emergency_risk×0.20
final_stress = min(base_stress + (0.08 × num_active_events × 100), 100.0)
```

### Component Calculations

**Waste Pressure (0-100):**
- 50% from average bin fill level
- 30% from critical/overflow bins ratio
- 20% from imminent overflow ratio (< 15 min)

**Traffic Pressure (0-100):**
- 40% from average road congestion
- 40% from jammed roads ratio (> 0.8 congestion)
- 20% from peak congestion level

**Emergency Risk (0-100):**
- 60% from blocked roads ratio (> 0.8 congestion)
- 40% from delayed emergency vehicles ratio

**Event Boost:**
- Each active scenario event adds 8 points to stress score

## API Endpoints

### GET /api/stress
Returns current district stress score.

**Response:**
```json
{
  "stress_score": 42.5,
  "timestamp": "2024-01-15T10:30:00Z",
  "tick": 120,
  "active_events": 2
}
```

## WebSocket Events

### stress:update
Emitted every simulation tick (every 5 seconds).

**Payload:**
```json
{
  "stress_score": 42.5,
  "tick": 120
}
```

## Test Results

All 57 tests pass:
- 15 bin fill level property tests
- 8 Dijkstra routing tests
- 10 stress score tests
- 3 stress API integration tests
- 13 traffic congestion property tests
- 8 VRP routing tests

## Integration

The stress score is:
1. ✅ Calculated every simulation tick in `run_simulation_tick()`
2. ✅ Stored in `CityState.stress_score` field
3. ✅ Broadcast via WebSocket `stress:update` event
4. ✅ Available via GET `/api/stress` endpoint
5. ✅ Included in full state updates

## Usage

The stress score powers the **STRESS GAUGE** in the frontend, showing city health at a glance:
- 0-30: Healthy (green)
- 30-60: Moderate stress (yellow)
- 60-80: High stress (orange)
- 80-100: Critical stress (red)

This makes the system feel alive and helps operators understand overall city health instantly!
