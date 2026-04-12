# Event System Status Report

## What We've Done
1. ✅ Added 30 vehicles (10 bikes, 12 cars, 6 trucks, 2 emergency)
2. ✅ Made Map Layers panel draggable
3. ✅ Created EventOperatorPanel with presets and custom tabs
4. ✅ Added visual hint when preset is selected
5. ✅ Created CrowdMarkers component as heatmap alternative
6. ✅ Fixed TypeScript types for active_events (Record<string, ScenarioEvent>)
7. ✅ Added comprehensive logging to WebSocket and components

## Current Problem
**Events are NOT persisting in backend state**

Console shows:
```
[WebSocket] active_events: {}
[WebSocket] active_events keys: []
[EventTimeline] activeEvents length: 0
```

## Root Cause Analysis

### The Issue
When you click "ACTIVATE EVENT":
1. ✅ API call succeeds (200 OK)
2. ✅ Event is added to `_city_state.active_events` in `events.py`
3. ❌ Event disappears immediately on next simulation tick
4. ❌ Frontend receives empty `active_events: {}`

### Why Events Disappear

The problem is in `backend/simulation/engine.py` line 177:
```python
updated_state = CityState(
    ...
    active_events=state.active_events  # Creates NEW CityState object
)
```

Then `main.py` line 94 does:
```python
_city_state = run_simulation_tick(_city_state, 5.0)  # Replaces global reference
```

So:
- `events.py` has global `_city_state` pointing to OLD object
- `main.py` replaces `_city_state` with NEW object every tick
- Events added to OLD object are lost

### The Fix Attempted
Changed event update logic to mutate dict in-place instead of replacing it.

## What Needs To Happen

### Option 1: Fix Global State Management (RECOMMENDED)
Make `_city_state` truly global and mutable:

```python
# In main.py, don't replace the object:
_city_state = run_simulation_tick(_city_state, 5.0)  # BAD

# Instead, update fields in-place:
updated_state = run_simulation_tick(_city_state, 5.0)
_city_state.bins = updated_state.bins
_city_state.roads = updated_state.roads
# ... etc
```

### Option 2: Re-sync After Each Tick
```python
# In main.py after simulation tick:
_city_state = run_simulation_tick(_city_state, 5.0)
set_city_state(_city_state)  # Already done
set_state_and_sio(_city_state, sio)  # ADD THIS to re-sync events.py
```

### Option 3: Don't Use Global State
Pass state through function parameters instead of globals.

## Quick Test
To verify events ARE being added initially:

1. Activate Concert event
2. Immediately check: `http://localhost:8000/api/events/active`
3. If you see the event, it's being added
4. Wait 5 seconds (one tick)
5. Check again - if empty, events are being deleted

## Files Modified
- `backend/simulation/engine.py` - Event timer logic
- `frontend/src/components/EventOperatorPanel.tsx` - UI hints
- `frontend/src/components/LayerControls.tsx` - Drag functionality
- `frontend/src/components/CrowdMarkers.tsx` - Visual alternative to heatmap
- `frontend/src/hooks/useWebSocket.ts` - Enhanced logging
- `frontend/src/types/cityState.ts` - Fixed active_events type
- `backend/data/city_graph.py` - Added more vehicles

## Next Steps
1. Implement Option 2 (re-sync state references)
2. Test event persistence
3. Verify crowd markers appear
4. Verify event timeline updates
