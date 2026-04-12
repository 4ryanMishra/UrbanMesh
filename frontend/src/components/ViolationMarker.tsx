/**
 * ViolationMarker Component - MVP Version
 * Displays pulsing markers for traffic violations on the map
 */
import React from 'react';
import { CircleMarker, Tooltip } from 'react-leaflet';

interface ViolationMarkerProps {
  violation: {
    id: string;
    type: string;
    road_id: string;
    coords: [number, number];
    timestamp: number;
    severity: number;
    frame_number: number;
  };
}

export const ViolationMarker: React.FC<ViolationMarkerProps> = ({ violation }) => {
  // Safety check - prevent crashes if violation data is incomplete
  if (!violation || !violation.coords || !Array.isArray(violation.coords)) {
    return null;
  }
  
  // Color mapping based on violation type
  const getColor = (type: string): string => {
    switch (type) {
      case 'signal_violation':
        return '#ff0000'; // Red
      case 'wrong_lane':
        return '#ffbf00'; // Amber
      case 'no_helmet':
      case 'no_seatbelt':
        return '#9c27b0'; // Purple
      default:
        return '#ff0000';
    }
  };

  // Format violation type for display
  const formatType = (type: string): string => {
    return type.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  // Calculate time ago
  const getTimeAgo = (timestamp: number): string => {
    const seconds = Math.floor((Date.now() / 1000) - timestamp);
    if (seconds < 60) return `${seconds}s ago`;
    const minutes = Math.floor(seconds / 60);
    return `${minutes}m ago`;
  };

  const color = getColor(violation.type);
  const severity = violation.severity || 0;
  const radius = 8 + (severity * 4); // 8-12 pixels based on severity

  return (
    <CircleMarker
      center={violation.coords}
      radius={radius}
      pathOptions={{
        color: color,
        fillColor: color,
        fillOpacity: 0.6,
        weight: 2,
        className: 'violation-marker-pulse'
      }}
    >
      <Tooltip>
        <div style={{ fontSize: '12px' }}>
          <strong>{formatType(violation.type)}</strong><br />
          Road: {violation.road_id}<br />
          Severity: {((violation.severity || 0) * 100).toFixed(0)}%<br />
          {getTimeAgo(violation.timestamp)}
        </div>
      </Tooltip>
    </CircleMarker>
  );
};

// Add CSS for pulsing animation (inject into global styles)
const style = document.createElement('style');
style.textContent = `
  @keyframes violation-pulse {
    0% {
      r: 8;
      opacity: 0.8;
    }
    50% {
      r: 12;
      opacity: 0.4;
    }
    100% {
      r: 8;
      opacity: 0.8;
    }
  }
  
  .violation-marker-pulse {
    animation: violation-pulse 2s ease-in-out infinite;
  }
`;
document.head.appendChild(style);
