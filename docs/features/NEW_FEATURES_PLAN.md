# New Features Implementation Plan

## 1. Crowd Heatmap Visualization ✨

### Backend Changes
- Add `crowd_density` field to event data
- Calculate crowd density based on event type and elapsed time
- Emit crowd density data via WebSocket

### Frontend Changes
- Create `CrowdHeatmap.tsx` component
- Use Leaflet heatmap layer (leaflet.heat plugin)
- Show intensity based on:
  - Event type (Concert: high, Sports: medium, etc.)
  - Distance from event center (gradient falloff)
  - Time progression (builds up, then disperses)
- Color gradient: blue (low) → yellow (medium) → red (high)

## 2. Additional Vehicle Types 🚗🚲

### Backend Changes
- Add bikes and cars to city_graph.py
- Update Vehicle model to support types: waste_truck, emergency, bike, car
- Add routing logic for different vehicle types
- Different speeds: bikes (slower), cars (normal), trucks (slower)

### Frontend Changes
- Update VehicleMarker.tsx with new icons:
  - 🚛 Waste Truck
  - 🚑 Emergency Vehicle
  - 🚲 Bike
  - 🚗 Car
- Different colors for each type
- Show vehicle type in popup

## 3. Dark/Light Mode Toggle 🌓

### Frontend Changes
- Add theme context provider
- Create ThemeToggle button component
- Define light and dark color schemes
- Update all components to use theme colors
- Persist theme preference in localStorage
- Switch map tiles based on theme:
  - Dark: CartoDB Dark Matter
  - Light: CartoDB Positron

### Color Schemes

**Dark Mode (Current)**:
- Background: #0A1628
- Text: #FFFFFF
- Bins: Green/Yellow/Orange/Red
- Roads: Green/Yellow/Orange/Red
- Panels: Dark gradients

**Light Mode (New)**:
- Background: #F5F5F5
- Text: #212121
- Bins: Same colors but with borders
- Roads: Darker versions of colors
- Panels: Light gradients

## Implementation Order

1. **Crowd Heatmap** (30 min)
   - Install leaflet.heat
   - Create heatmap component
   - Wire up to event data
   - Test with Concert event

2. **Vehicle Types** (45 min)
   - Add bikes and cars to backend
   - Update vehicle markers
   - Test routing

3. **Theme Toggle** (45 min)
   - Create theme context
   - Add toggle button
   - Update all components
   - Test switching

Total Time: ~2 hours
