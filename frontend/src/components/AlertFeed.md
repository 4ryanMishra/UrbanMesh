# AlertFeed Component

**PRIORITY: CRITICAL INTERACTIVE FEATURE - REAL-TIME ALERTS**

## Overview

The AlertFeed component displays real-time alerts from the UrbanMesh digital twin system. It shows warnings about bin overflows, traffic jams, and emergency vehicle delays with visual indicators and countdown timers.

## Requirements

**Validates: Requirements 16.1, 16.2, 16.3, 16.4, 16.5, 16.6, 16.7, 16.8**

- 16.1: Fixed position at top-right corner
- 16.2: Slide-in animation for new alerts
- 16.3: Red border for critical severity
- 16.4: Orange border for high severity
- 16.5: Amber border for medium severity
- 16.6: Green border for low severity
- 16.7: Countdown timer with pulse animation
- 16.8: Scrollable container with limited visible alerts (max 10)

## Features

### Visual Design
- **Position**: Fixed at top-right corner (right: 320px, top: 80px)
- **Styling**: White background with blur effect, rounded corners
- **Header**: Gradient background (orange to red) with bell icon and alert count
- **Scrollable**: Max height 600px with custom scrollbar

### Alert Display
- **Severity Colors**:
  - Critical: Red (#F44336)
  - High: Orange (#FF5722)
  - Medium: Amber (#FFC107)
  - Low: Green (#4CAF50)

- **Alert Icons**:
  - ⚠️ Overflow Warning
  - 🚦 Traffic Jam
  - 🚨 Emergency Delay

### Animations
- **Slide-in**: New alerts slide in from the right
- **Countdown Pulse**: Time-sensitive alerts have pulsing countdown badges
- **Critical Glow**: Critical alerts have a glowing effect
- **Bell Ring**: Header bell icon rings periodically

### Countdown Timer
- Displays minutes remaining until event
- Format: "12 min" or "< 1 min" for values under 1 minute
- Pulse animation draws attention to time-sensitive alerts

### Alert Limit
- Shows most recent 10 alerts
- Older alerts are hidden but count is maintained in header
- Scrollable to view all visible alerts

## Props

```typescript
interface AlertFeedProps {
  alerts: Alert[];
}
```

### Alert Type

```typescript
interface Alert {
  id: string;
  type: 'overflow_warning' | 'traffic_jam' | 'emergency_delay';
  severity: 'low' | 'medium' | 'high' | 'critical';
  message: string;
  entity_id: string;
  countdown: number | null;  // Minutes until event
  timestamp: string;
}
```

## Usage

```tsx
import AlertFeed from './components/AlertFeed';

function App() {
  const { cityState } = useWebSocket();
  
  return (
    <div>
      {cityState && <AlertFeed alerts={cityState.alerts} />}
    </div>
  );
}
```

## Responsive Design

- **Desktop (>1200px)**: Right side, next to ControlPanel
- **Tablet (768-1200px)**: Moves below ControlPanel
- **Mobile (<768px)**: Reduced width and height

## Accessibility

- Reduced motion support for users with motion sensitivity
- Focus indicators for keyboard navigation
- Semantic HTML structure
- High contrast colors for readability

## Empty State

When no alerts are present, displays:
- ✓ Checkmark icon
- "All systems normal" message

## Implementation Notes

- Alerts are displayed in reverse chronological order (newest first)
- Component automatically handles alert overflow with scrolling
- CSS animations are GPU-accelerated for smooth performance
- Countdown formatting handles edge cases (< 1 minute, null values)
