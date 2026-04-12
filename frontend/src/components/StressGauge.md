# StressGauge Component

## Overview
The StressGauge component displays the city's health stress score (0-100) as an animated SVG arc gauge in the top bar. It provides at-a-glance visual feedback about overall city infrastructure health.

## Features
- **SVG Arc Gauge**: Semicircular gauge showing score from 0-100
- **Color-Coded Status**:
  - Green (<35): STABLE
  - Amber (<65): ELEVATED
  - Orange (<85): HIGH
  - Red (≥85): CRITICAL
- **Smooth Animation**: Score changes animate smoothly using cubic ease-out
- **Real-Time Updates**: Subscribes to `stress:update` WebSocket event
- **Responsive Design**: Compact design fits in top bar next to simulation info

## Props
```typescript
interface StressGaugeProps {
  socket: Socket | null;        // Socket.IO instance for WebSocket events
  initialScore?: number;         // Initial stress score (default: 0)
}
```

## Usage
```tsx
import StressGauge from './components/StressGauge';

<StressGauge 
  socket={socket} 
  initialScore={cityState.stress_score} 
/>
```

## WebSocket Event
Listens for `stress:update` events with payload:
```json
{
  "stress_score": 42.5,
  "tick": 120
}
```

## Styling
- Background: `rgba(255, 255, 255, 0.95)` with backdrop blur
- Box shadow: `0 2px 8px rgba(0,0,0,0.15)`
- Border radius: `6px`
- Font: System font stack (Apple/Segoe UI/Roboto)

## Animation Details
- **Score Transition**: 800ms cubic ease-out
- **Color Transition**: 300ms ease
- **Arc Animation**: Stroke-dashoffset transition with cubic-bezier

## Implementation Notes
- Uses `requestAnimationFrame` for smooth score interpolation
- SVG arc is a 180-degree semicircle (half circle)
- Score text is centered in the arc
- Label changes dynamically based on score thresholds
