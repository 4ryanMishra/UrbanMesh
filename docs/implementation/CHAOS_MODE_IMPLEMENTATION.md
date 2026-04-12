# Chaos Mode Toggle - Implementation Complete

## Overview
Added a chaos mode toggle to the ControlPanel that allows switching between high-stress and normal city operation modes.

## What Was Implemented

### Frontend Changes

#### 1. ControlPanel Component (`frontend/src/components/ControlPanel.tsx`)
- Added `isChaosMode` state to track chaos mode status
- Added `handleChaosToggle()` function to call the backend API
- Added chaos mode button next to Events button in playback controls
- Added chaos mode indicator banner (similar to time travel indicator)
- Button shows:
  - 😌 "Normal" when chaos mode is OFF (white background)
  - 🔥 "Chaos" when chaos mode is ON (red gradient background with pulsing animation)

#### 2. ControlPanel Styling (`frontend/src/components/ControlPanel.css`)
- Added `.chaos-button` styles with hover effects
- Added `.chaos-button.active` styles for active state (red gradient)
- Added `.chaos-mode-indicator` banner styles
- Added `@keyframes chaosPulse` animation for fire emoji
- Added `@keyframes chaosModeFlicker` animation for indicator banner

### Backend Changes

#### 1. API Routes (`backend/api/routes.py`)
- Added `ChaosModeRequest` Pydantic model for request validation
- Added `POST /api/simulation/chaos-mode` endpoint
- Endpoint accepts `{"enabled": true/false}` in request body

#### 2. Chaos Mode Logic
**When Chaos Mode is ENABLED:**
- Sets all bins to 75-98% fill level (high stress)
- Increases base fill rates to 1.2-2.5x (fast filling)
- Updates bin status based on new fill levels
- Returns confirmation message: "Chaos mode enabled - city under high stress"

**When Chaos Mode is DISABLED (Normal Mode):**
- Resets all bins to 0-70% fill level (balanced)
- Returns fill rates to normal 0.5-1.5x
- Updates bin status based on new fill levels
- Returns confirmation message: "Normal mode restored - city operating normally"

## How to Use

### In the UI:
1. Open the Simulation Control panel (should be visible by default)
2. Look for the chaos mode button in the playback controls row
3. Click the button to toggle between Normal (😌) and Chaos (🔥) modes
4. When chaos mode is active, a red banner appears showing "Chaos Mode Active - High Stress"
5. The stress gauge should immediately show elevated stress levels in chaos mode

### Via API:
```bash
# Enable chaos mode
curl -X POST http://localhost:8000/api/simulation/chaos-mode \
  -H "Content-Type: application/json" \
  -d '{"enabled": true}'

# Disable chaos mode (return to normal)
curl -X POST http://localhost:8000/api/simulation/chaos-mode \
  -H "Content-Type: application/json" \
  -d '{"enabled": false}'
```

## Testing

A test script was created (`test_chaos_mode.py`) that verifies:
1. Initial state retrieval
2. Enabling chaos mode
3. Verifying bins are at high fill levels (75-98%)
4. Disabling chaos mode
5. Verifying bins return to normal levels (0-70%)

Test results:
```
✓ Chaos mode enabled: Average fill 86.4%, 22 stressed bins
✓ Normal mode restored: Average fill 34.1%, 0 stressed bins
```

## Visual Indicators

### Chaos Mode Button States:
- **Normal Mode**: White button with 😌 emoji and "Normal" text
- **Chaos Mode**: Red gradient button with 🔥 emoji and "Chaos" text (pulsing animation)

### Chaos Mode Indicator Banner:
- Appears below the panel header when chaos mode is active
- Red gradient background with flickering animation
- Shows: 🔥 "Chaos Mode Active" - "High Stress"

## Expected Behavior

When chaos mode is enabled:
- Stress gauge should jump to 60-80+ range (red/critical zone)
- Most bins should show warning (amber) or critical (orange/red) status
- Bins should pulse with warning/critical animations
- Overflow predictions should trigger quickly
- Waste trucks should dispatch more frequently
- Alert feed should show multiple overflow warnings

When chaos mode is disabled:
- Stress gauge should drop to 20-40 range (green/stable zone)
- Most bins should show normal (green) status
- Fewer alerts and dispatches
- City returns to balanced operation

## Files Modified

1. `frontend/src/components/ControlPanel.tsx` - Added chaos mode toggle logic
2. `frontend/src/components/ControlPanel.css` - Added chaos mode styling
3. `backend/api/routes.py` - Added chaos mode API endpoint
4. `test_chaos_mode.py` - Created test script (can be deleted)

## Notes

- Chaos mode persists across simulation ticks until toggled off
- The toggle works independently of other controls (speed, time travel, events)
- Chaos mode affects ALL bins in the city simultaneously
- The effect is immediate - no gradual transition
- Bin fill rates will continue to evolve naturally after the initial chaos mode reset
