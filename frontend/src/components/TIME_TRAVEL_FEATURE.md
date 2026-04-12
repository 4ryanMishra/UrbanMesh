# Time Travel Feature Documentation

## Overview

The Time Travel feature allows users to project the city's future state without affecting the live simulation. This is useful for:
- Predicting when bins will overflow
- Forecasting traffic congestion patterns
- Planning resource allocation proactively
- Demonstrating the simulation's predictive capabilities

## Implementation

### Frontend Components

**ControlPanel.tsx**
- Time-travel slider (0-60 minutes range)
- "Time Travel Mode" indicator when active
- "Return to Live" button to exit time-travel mode
- Loading indicator during projection calculation
- Disabled speed controls during time-travel mode

### Backend API

**POST /api/simulation/time-travel**
- Request body: `{ offset_minutes: number }` (0-60)
- Returns: Complete projected CityState
- Does NOT affect the live simulation
- Creates a deep copy of current state and runs it forward

### Data Flow

```
User moves slider
    ↓
Frontend sends POST /api/simulation/time-travel
    ↓
Backend creates copy of current state
    ↓
Backend runs simulation forward (offset_minutes * 60 / 5 ticks)
    ↓
Backend returns projected state
    ↓
Frontend displays projected state
    ↓
Live simulation continues unaffected
```

## User Experience

### Entering Time-Travel Mode

1. User moves the time-travel slider to any value > 0
2. Loading indicator appears: "Projecting future state..."
3. Backend calculates projected state
4. "Time Travel Mode" indicator appears at top of control panel
5. Map displays projected state (bins, roads, vehicles, alerts)
6. Speed controls are disabled (can't change speed during time-travel)
7. Simulation info shows "(Projected)" label

### Exiting Time-Travel Mode

1. User clicks "Return to Live" button
2. Slider resets to 0
3. "Time Travel Mode" indicator disappears
4. Map returns to live state
5. Speed controls are re-enabled

### Visual Indicators

**Time Travel Mode Active:**
- Blue indicator banner: "🕐 Time Travel Mode +X min"
- Blue background on simulation info panel
- "(Projected)" label in simulation info
- "Return to Live" button visible
- Speed controls disabled

**Live Mode:**
- Green "● LIVE" indicator
- White background on simulation info panel
- No "(Projected)" label
- Speed controls enabled

## Testing

### Unit Tests (ControlPanel.test.tsx)
- ✅ Renders time-travel slider
- ✅ Shows time-travel mode indicator when slider moved
- ✅ Calls time-travel API with correct parameters
- ✅ Shows "Return to Live" button in time-travel mode
- ✅ Exits time-travel mode when button clicked
- ✅ Disables speed controls during time-travel
- ✅ Resets slider to 0 when returning to live
- ✅ Displays projected offset in indicator
- ✅ Shows loading indicator during projection
- ✅ Does not affect live simulation speed

### Integration Tests (ControlPanel.integration.test.tsx)
- ✅ Fetches initial state from backend
- ✅ Projects future state via time-travel endpoint
- ✅ Does not affect live simulation when projecting
- ✅ Handles different time offsets correctly
- ✅ Projects bin fill levels into future
- ✅ Validates offset_minutes parameter bounds
- ✅ Returns complete city state structure

## Requirements Validation

**Requirement 17.3:** ✅ Provide time-travel slider for future projection (0 to 60 minutes)
- Slider range: 0-60 minutes
- Step: 1 minute
- Visual labels: "Now", "+30m", "+60m"

**Requirement 17.4:** ✅ When time-travel slider moves, request projected state from Backend
- POST /api/simulation/time-travel
- Body: { offset_minutes: number }
- Returns: Projected CityState

**Requirement 17.5:** ✅ When projected state is received, display it without affecting live simulation
- App.tsx uses: `displayState = timeTravelState || cityState`
- Live simulation continues in background
- WebSocket updates continue but are not displayed

**Requirement 10.4:** ✅ Backend provides POST /api/simulation/time-travel endpoint
- Accepts offset_minutes (0-60)
- Creates deep copy of current state
- Runs simulation forward
- Returns projected state

**Requirement 10.5:** ✅ When time-travel is requested, project future state without affecting current state
- Uses `model_copy(deep=True)` to create independent copy
- Runs simulation on copy only
- Original state unchanged

## Performance Considerations

**Projection Calculation:**
- 60 minutes = 720 ticks (at 5-second intervals)
- Each tick runs full simulation logic
- Typical projection time: 100-500ms
- Loading indicator prevents user confusion

**Memory Usage:**
- Deep copy of entire city state
- Temporary copy is garbage collected after response
- No memory leak concerns

**Network:**
- Single HTTP POST request
- Response size: ~50-100KB (full city state)
- No WebSocket traffic during projection

## Future Enhancements

Potential improvements:
- Cache projections for common offsets
- Show multiple projection timelines simultaneously
- Animate transition between current and projected state
- Add "fast forward" animation showing progression
- Export projected state for analysis
- Compare multiple projection scenarios
