# ControlPanel Component

## Overview
The ControlPanel component provides interactive controls for managing the UrbanMesh simulation speed and playback state. This is a **CRITICAL INTERACTIVE FEATURE** that allows users to control the simulation in real-time.

## Features

### Speed Control
- **Four speed options**: 1x, 5x, 10x, 60x
- Visual feedback with active state highlighting
- Sends POST requests to `/api/simulation/speed` endpoint
- Disabled when simulation is paused

### Pause/Resume
- Toggle button to pause/resume simulation
- Uses very slow speed (0.001x) for pause effect
- Visual state change (play/pause icons)
- Resumes at 5x speed by default

### Status Display
- **Current Speed**: Shows active simulation speed multiplier
- **Tick Counter**: Displays current simulation tick number
- Real-time updates from city state

## Component Props

```typescript
interface ControlPanelProps {
  currentSpeed: number;    // Current simulation speed multiplier
  currentTick: number;     // Current simulation tick counter
  onSpeedChange: (speed: number) => void;  // Callback when speed changes
}
```

## Styling

The component uses a dark theme matching the LayerControls aesthetic:
- Gradient header (pink/red gradient)
- Smooth transitions and hover effects
- GPU-accelerated animations
- Responsive design for mobile devices
- Accessibility-compliant focus states

## API Integration

### Speed Change Endpoint
```
POST http://localhost:8000/api/simulation/speed
Content-Type: application/json

{
  "speed": 10.0
}
```

**Response:**
```json
{
  "status": "ok",
  "speed": 10.0,
  "message": "Simulation speed set to 10.0x"
}
```

## Usage in App.tsx

```typescript
import ControlPanel from './components/ControlPanel';

const [simulationSpeed, setSimulationSpeed] = useState<number>(5);

<ControlPanel
  currentSpeed={simulationSpeed}
  currentTick={cityState.tick}
  onSpeedChange={setSimulationSpeed}
/>
```

## Requirements Satisfied

- **17.1**: Speed control buttons (1x, 5x, 10x, 60x) ✓
- **17.2**: POST /api/simulation/speed on button click ✓
- **17.6**: Pause/resume buttons ✓
- **17.7**: Display current simulation speed and tick counter ✓

## Visual Design

- **Position**: Fixed top-right (below connection status)
- **Z-index**: 1000 (above map, below modals)
- **Width**: 280px minimum
- **Theme**: Light panel with gradient header
- **Animations**: Pulse effect on active speed button

## Accessibility

- Keyboard navigation support
- Focus indicators on all interactive elements
- Descriptive title attributes for tooltips
- ARIA-compliant button states

## Testing

The component has been tested with:
- ✓ API endpoint connectivity
- ✓ Speed change requests (1x, 5x, 10x, 60x)
- ✓ TypeScript type checking
- ✓ No diagnostic errors
- ✓ Integration with App.tsx

## Future Enhancements

Potential improvements for future iterations:
- Custom speed input field
- Speed presets with labels (Slow, Normal, Fast, Turbo)
- Keyboard shortcuts (Space for pause, 1-4 for speeds)
- Animation speed indicator
- Speed change confirmation feedback
