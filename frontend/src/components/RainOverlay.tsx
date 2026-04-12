/**
 * Rain Overlay Component
 * Renders a district-wide blue overlay when RAIN event is active
 * Requirements: Scenario Engine Spec Section 04.3
 */
import { Rectangle } from 'react-leaflet';
import { ScenarioEvent } from '../types/cityState';

interface RainOverlayProps {
  activeEvents: ScenarioEvent[];
}

// Tambaram district bounds [12.91-12.94 lat, 80.09-80.11 lon]
const TAMBARAM_BOUNDS: [[number, number], [number, number]] = [
  [12.91, 80.09], // Southwest corner
  [12.94, 80.11]  // Northeast corner
];

export default function RainOverlay({ activeEvents }: RainOverlayProps) {
  // Safety check - prevent crashes if activeEvents is undefined or null
  if (!activeEvents || !Array.isArray(activeEvents)) {
    return null;
  }
  
  // Check if RAIN event is active
  const rainEvent = activeEvents.find(event => event.event_type === 'RAIN' && event.active);
  
  if (!rainEvent) return null;

  return (
    <Rectangle
      bounds={TAMBARAM_BOUNDS}
      pathOptions={{
        fillColor: '#1565C0',
        fillOpacity: 0.08,
        color: '#1565C0',
        weight: 0,
        className: 'rain-flicker'
      }}
    />
  );
}
