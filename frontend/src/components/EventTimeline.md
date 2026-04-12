# EventTimeline Component

## Overview
The EventTimeline component displays active and scheduled scenario events in a sidebar timeline. It shows progress bars for active events and start times for scheduled events.

## Requirements
- **Spec Reference**: Scenario Engine Spec Section 06.2
- **Task**: 8.5.9 Frontend - Event timeline sidebar

## Features

### Active Events
- Progress bar showing elapsed/duration ratio
- Time remaining display (minutes and seconds)
- Visual indication when event is nearing end (>80% progress)
- Event icon and label
- Event description (if provided)
- Urgent pulse animation for events nearing completion

### Scheduled Events
- Start time display in HH:MM format
- Duration display
- Event icon and label
- Event description (if provided)

### Empty State
- Displays friendly message when no events are active or scheduled

## Props

```typescript
interface EventTimelineProps {
  activeEvents: ScenarioEvent[];
  scheduledEvents?: ScenarioEvent[];
}
```

## Usage

```tsx
import EventTimeline from './components/EventTimeline';

<EventTimeline 
  activeEvents={cityState.active_events || []}
  scheduledEvents={[]}
/>
```

## Positioning
- Fixed position: `left: 16px; bottom: 16px`
- Width: `320px`
- Max height: `400px` (scrollable)
- Z-index: `900` (below control panels)

## Styling
- Gradient header: Purple gradient (#667eea to #764ba2)
- Active events: Green border (or red when nearing end)
- Scheduled events: Blue border
- Smooth animations and transitions
- Custom scrollbar styling

## Animations
- `urgentPulse`: Pulsing shadow for events nearing end
- `urgentBlink`: Blinking time display for urgent events
- Progress bar transitions smoothly

## Responsive Design
- Adjusts max-height based on viewport height
- Maintains readability on smaller screens

## Testing
Comprehensive unit tests cover:
- Empty state rendering
- Active event display with progress bars
- Scheduled event display with start times
- Time formatting (remaining and start time)
- Multiple events handling
- Nearing-end state detection
- Null value handling

## Integration
The component is integrated into `App.tsx` and positioned below the simulation controls in the sidebar. It automatically updates when the city state changes via WebSocket.
