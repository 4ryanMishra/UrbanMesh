/**
 * Crowd Markers Component
 * Shows animated people icons clustering around event locations
 * Alternative to heatmap - more reliable and visually clear
 */
import { CircleMarker, Tooltip } from 'react-leaflet';
import { useMemo } from 'react';

interface CrowdMarkersProps {
  activeEvents: any[];
}

export default function CrowdMarkers({ activeEvents }: CrowdMarkersProps) {
  const crowdMarkers = useMemo(() => {
    console.log('[CrowdMarkers] Generating markers for', activeEvents?.length, 'events');
    
    if (!activeEvents || !Array.isArray(activeEvents) || activeEvents.length === 0) {
      return [];
    }

    const markers: any[] = [];

    activeEvents.forEach((event) => {
      if (!event.primary_nodes || event.primary_nodes.length === 0) return;

      const centerLat = event.zone_center?.lat || 12.9255;
      const centerLon = event.zone_center?.lon || 80.0983;

      // Calculate crowd size based on event type
      const progress = (event.elapsed_minutes || 0) / (event.duration_minutes || 1);
      let baseCrowdSize = 100;

      switch (event.event_type) {
        case 'CONCERT':
          baseCrowdSize = 50; // 50 visible markers
          break;
        case 'SPORTS':
          baseCrowdSize = 40;
          break;
        case 'RUSH_HOUR':
          baseCrowdSize = 30;
          break;
        case 'RAIN':
          baseCrowdSize = 0;
          break;
        case 'INFRASTRUCTURE_FAILURE':
          baseCrowdSize = 10;
          break;
        default:
          baseCrowdSize = 25;
      }

      if (baseCrowdSize === 0) return;

      // Crowd builds up and disperses
      let crowdMultiplier = 1.0;
      if (progress < 0.2) {
        crowdMultiplier = progress / 0.2;
      } else if (progress > 0.8) {
        crowdMultiplier = (1.0 - progress) / 0.2;
      }

      const crowdSize = Math.floor(baseCrowdSize * crowdMultiplier);
      const radius = (event.zone_radius_meters || 300) / 111000;

      console.log('[CrowdMarkers] Creating', crowdSize, 'markers for', event.event_type);

      // Generate crowd markers in clusters
      for (let i = 0; i < crowdSize; i++) {
        const angle = Math.random() * 2 * Math.PI;
        const distance = Math.sqrt(Math.random()) * radius;

        const lat = centerLat + distance * Math.cos(angle);
        const lon = centerLon + distance * Math.sin(angle);

        // Color based on distance from center (denser = redder)
        const distanceFromCenter = Math.sqrt(
          Math.pow(lat - centerLat, 2) + Math.pow(lon - centerLon, 2)
        );
        const intensity = 1 - (distanceFromCenter / radius);
        
        let color = '#4CAF50'; // Green (low density)
        if (intensity > 0.7) {
          color = '#F44336'; // Red (high density)
        } else if (intensity > 0.4) {
          color = '#FF9800'; // Orange (medium density)
        } else if (intensity > 0.2) {
          color = '#FFEB3B'; // Yellow (low-medium density)
        }

        markers.push({
          id: `crowd-${event.event_id}-${i}`,
          lat,
          lon,
          color,
          event: event.label || event.event_type,
          intensity: (intensity || 0).toFixed(2)
        });
      }
    });

    console.log('[CrowdMarkers] Total markers:', markers.length);
    return markers;
  }, [activeEvents]);

  if (crowdMarkers.length === 0) {
    console.log('[CrowdMarkers] No markers to display');
    return null;
  }

  return (
    <>
      {crowdMarkers.map((marker) => (
        <CircleMarker
          key={marker.id}
          center={[marker.lat, marker.lon]}
          radius={4}
          pathOptions={{
            fillColor: marker.color,
            color: marker.color,
            weight: 1,
            opacity: 0.6,
            fillOpacity: 0.8
          }}
          className="crowd-marker"
        >
          <Tooltip direction="top" offset={[0, -5]} opacity={0.9}>
            <div style={{ fontSize: '11px', fontWeight: 600 }}>
              👥 {marker.event}
              <br />
              Density: {(parseFloat(marker.intensity) * 100).toFixed(0)}%
            </div>
          </Tooltip>
        </CircleMarker>
      ))}
    </>
  );
}
