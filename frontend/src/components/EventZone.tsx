/**
 * Event Zone Visualization Component
 * Renders pulsing circles on the map for active scenario events
 * Requirements: Scenario Engine Spec Section 04.1
 */
import { Circle, Popup } from 'react-leaflet';
import { ScenarioEvent, Node } from '../types/cityState';
import { useMemo } from 'react';

interface EventZoneProps {
  event: ScenarioEvent;
  nodes: Node[];
}

export default function EventZone({ event, nodes }: EventZoneProps) {
  // Safety checks - prevent crashes if data is undefined
  if (!event || !nodes || !Array.isArray(nodes)) return null;
  
  // Find the primary node coordinates
  const primaryNode = useMemo(() => {
    if (!event.primary_nodes || event.primary_nodes.length === 0) return null;
    return nodes.find(n => n.id === event.primary_nodes[0]);
  }, [event.primary_nodes, nodes]);

  if (!primaryNode) return null;

  // Calculate progress (0.0 to 1.0) with safety checks
  const progress = (event.elapsed_minutes || 0) / (event.duration_minutes || 1);
  
  // Determine animation classes based on progress
  const isNearingEnd = progress > 0.8;
  const animationClass = isNearingEnd ? 'event-zone-fade' : 'event-zone-expand';
  
  // Calculate time remaining with safety checks
  const timeRemaining = (event.duration_minutes || 0) - (event.elapsed_minutes || 0);
  const minutesRemaining = Math.floor(timeRemaining);
  const secondsRemaining = Math.floor((timeRemaining - minutesRemaining) * 60);

  return (
    <>
      {/* Inner circle - filled with zone color */}
      <Circle
        center={[primaryNode.coords.lat, primaryNode.coords.lon]}
        radius={event.zone_radius_meters}
        pathOptions={{
          fillColor: event.zone_color,
          fillOpacity: 0.18,
          color: event.zone_color,
          weight: 2,
          opacity: 0.6,
          className: animationClass
        }}
      >
        <Popup>
          <div style={{ 
            fontSize: '12px', 
            lineHeight: '1.6',
            minWidth: '180px'
          }}>
            <div style={{ 
              fontSize: '16px', 
              fontWeight: 'bold',
              marginBottom: '8px',
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}>
              <span>{event.icon}</span>
              <span>{event.label}</span>
            </div>
            
            <div style={{ marginBottom: '6px' }}>
              <strong>Time Remaining:</strong>{' '}
              <span style={{ color: isNearingEnd ? '#f44336' : '#4CAF50' }}>
                {minutesRemaining}m {secondsRemaining}s
              </span>
            </div>
            
            <div style={{ marginBottom: '6px' }}>
              <strong>Progress:</strong> {(progress * 100).toFixed(0)}%
            </div>
            
            <div style={{ 
              borderTop: '1px solid #ddd',
              paddingTop: '6px',
              marginTop: '6px'
            }}>
              <div><strong>Multipliers:</strong></div>
              <div style={{ fontSize: '11px', color: '#666' }}>
                Waste: {(event.waste_multiplier || 1).toFixed(1)}x<br />
                Traffic: {(event.traffic_multiplier || 1).toFixed(1)}x<br />
                Speed: {((event.speed_factor || 1) * 100).toFixed(0)}%<br />
                Capacity: {((event.capacity_factor || 1) * 100).toFixed(0)}%
              </div>
            </div>
            
            {event.description && (
              <div style={{ 
                marginTop: '6px',
                fontSize: '11px',
                fontStyle: 'italic',
                color: '#666'
              }}>
                {event.description}
              </div>
            )}
          </div>
        </Popup>
      </Circle>
      
      {/* Outer ring - dashed border with rotating animation */}
      <Circle
        center={[primaryNode.coords.lat, primaryNode.coords.lon]}
        radius={event.zone_radius_meters * 1.4}
        pathOptions={{
          fillColor: 'transparent',
          fillOpacity: 0,
          color: event.zone_color,
          weight: 2,
          opacity: 0.5,
          dashArray: '10, 10',
          className: 'event-zone-rotate'
        }}
      />
    </>
  );
}
