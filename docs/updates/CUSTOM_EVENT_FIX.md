# Custom Event Creation Fix

## Problem
When creating a custom event in the Event Operator Panel, the website would show a black screen (frontend crash).

## Root Cause
The custom event configuration sent from the frontend was incomplete. It was only sending:
- `waste_multiplier`
- `traffic_multiplier`
- `speed_factor`
- `duration_minutes`

But the backend event system requires additional fields:
- `label` - Display name for the event
- `icon` - Emoji icon for the event
- `zone_color` - Color for the event zone on the map
- `zone_radius_meters` - Size of the event zone
- `capacity_factor` - Road capacity reduction
- `spillover_factor` - How much the event affects adjacent nodes

## Fix Applied
Updated `frontend/src/components/EventOperatorPanel.tsx` to send complete custom event configuration:

```typescript
custom_config: {
  label: 'Custom Event',
  icon: '⚡',
  waste_multiplier: customWaste,
  traffic_multiplier: customTraffic,
  speed_factor: customSpeed,
  capacity_factor: 1.0,           // NEW
  spillover_factor: 0.5,          // NEW
  duration_minutes: customDuration,
  zone_color: '#9C27B0',          // NEW
  zone_radius_meters: 300         // NEW
}
```

## How to Use Custom Events Now

1. Open the Event Operator Panel (click ⚡ Events button)
2. Switch to the "Custom" tab
3. Adjust the sliders:
   - **Waste Multiplier** (1.0x - 5.0x): How much faster bins fill
   - **Traffic Multiplier** (1.0x - 5.0x): How much more congested roads become
   - **Speed Factor** (0.1x - 1.0x): How much slower vehicles move (lower = slower)
   - **Duration** (5 - 60 minutes): How long the event lasts
4. Select a target location from the dropdown
5. Click "⚡ ACTIVATE EVENT"

## What Happens When You Activate a Custom Event

1. A purple event zone (⚡) appears on the map at the selected location
2. Bins in that area fill faster based on your waste multiplier
3. Traffic becomes more congested based on your traffic multiplier
4. Vehicles move slower based on your speed factor
5. The event lasts for the duration you specified
6. After the duration expires, everything returns to normal

## Current Status

- ✅ Backend running on http://localhost:8000
- ✅ Frontend running on http://localhost:5173
- ✅ Custom event creation fixed
- ✅ Preset events still work (Concert, Rain, Sports, etc.)
- ✅ Vehicles looping continuously
- ✅ Chaos mode toggle working

## Testing

Try creating a custom event with:
- Waste: 3.0x
- Traffic: 2.0x
- Speed: 0.5x
- Duration: 15 minutes
- Location: Market

You should see the event zone appear and bins start filling faster!
