/**
 * Crowd Heatmap Component
 * Visualizes people density at event locations using heatmap overlay
 */
import { useEffect } from 'react';
import { useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet.heat';

interface CrowdHeatmapProps {
  activeEvents: any[];
}

export default function CrowdHeatmap({ activeEvents }: CrowdHeatmapProps) {
  const map = useMap();

  useEffect(() => {
    console.log('[CrowdHeatmap] Render triggered');
    console.log('[CrowdHeatmap] activeEvents type:', typeof activeEvents);
    console.log('[CrowdHeatmap] activeEvents isArray:', Array.isArray(activeEvents));
    console.log('[CrowdHeatmap] activeEvents =', JSON.stringify(activeEvents, null, 2));
    
    if (!activeEvents) {
      console.log('[CrowdHeatmap] activeEvents is null/undefined');
      return;
    }

    if (!Array.isArray(activeEvents)) {
      console.error('[CrowdHeatmap] activeEvents is not an array!', activeEvents);
      return;
    }

    if (activeEvents.length === 0) {
      console.log('[CrowdHeatmap] No active events');
      return;
    }

    console.log('[CrowdHeatmap] Processing', activeEvents.length, 'events');

    // Generate heatmap points from active events
    const heatPoints: [number, number, number][] = [];

    activeEvents.forEach((event, index) => {
      console.log(`[CrowdHeatmap] Event ${index}:`, event);
      
      // Skip if no primary nodes
      if (!event.primary_nodes || event.primary_nodes.length === 0) {
        console.log('[CrowdHeatmap] Event has no primary nodes');
        return;
      }

      // Get event center coordinates
      const centerLat = event.zone_center?.lat || 12.9255;
      const centerLon = event.zone_center?.lon || 80.0983;
      
      console.log('[CrowdHeatmap] Event center:', centerLat, centerLon);

      // Calculate crowd intensity based on event type and progress
      const progress = event.elapsed_minutes / event.duration_minutes;
      let baseCrowdSize = 100;

      // Different crowd sizes for different events
      switch (event.event_type) {
        case 'CONCERT':
          baseCrowdSize = 1000; // MASSIVE crowd
          break;
        case 'SPORTS':
          baseCrowdSize = 800;
          break;
        case 'RUSH_HOUR':
          baseCrowdSize = 600;
          break;
        case 'RAIN':
          baseCrowdSize = 0; // No crowd for rain
          break;
        case 'INFRASTRUCTURE_FAILURE':
          baseCrowdSize = 100; // Small crowd of onlookers
          break;
        default:
          baseCrowdSize = 500;
      }

      if (baseCrowdSize === 0) {
        console.log('[CrowdHeatmap] Skipping event with 0 crowd size');
        return;
      }

      // Crowd builds up in first 20%, stays high until 80%, then disperses
      let crowdMultiplier = 1.0;
      if (progress < 0.2) {
        crowdMultiplier = progress / 0.2; // Build up
      } else if (progress > 0.8) {
        crowdMultiplier = (1.0 - progress) / 0.2; // Disperse
      }

      const crowdSize = baseCrowdSize * crowdMultiplier;
      console.log('[CrowdHeatmap] Crowd size:', crowdSize, 'progress:', progress, 'multiplier:', crowdMultiplier);

      // Generate multiple points in a cluster around the event center
      const radius = (event.zone_radius_meters || 300) / 111000; // Convert meters to degrees (approx)
      const numPoints = Math.floor(crowdSize / 5); // More points = denser crowd

      console.log('[CrowdHeatmap] Generating', numPoints, 'heatmap points with radius', radius);

      for (let i = 0; i < numPoints; i++) {
        // Random point within circle
        const angle = Math.random() * 2 * Math.PI;
        const distance = Math.sqrt(Math.random()) * radius; // sqrt for uniform distribution

        const lat = centerLat + distance * Math.cos(angle);
        const lon = centerLon + distance * Math.sin(angle);

        // Intensity decreases with distance from center
        const distanceFromCenter = Math.sqrt(
          Math.pow(lat - centerLat, 2) + Math.pow(lon - centerLon, 2)
        );
        const intensity = Math.max(0.1, 1 - (distanceFromCenter / radius));

        heatPoints.push([lat, lon, intensity]);
      }
    });

    console.log('[CrowdHeatmap] Total heatmap points:', heatPoints.length);

    // Create or update heatmap layer
    if (heatPoints.length > 0) {
      try {
        // @ts-ignore - leaflet.heat types
        if (!L.heatLayer) {
          console.error('[CrowdHeatmap] L.heatLayer is not available! leaflet.heat may not be loaded.');
          return;
        }

        // @ts-ignore - leaflet.heat types
        const heatLayer = L.heatLayer(heatPoints, {
          radius: 30,
          blur: 40,
          maxZoom: 17,
          max: 1.0,
          minOpacity: 0.3,
          gradient: {
            0.0: 'blue',
            0.2: 'cyan',
            0.4: 'lime',
            0.6: 'yellow',
            0.8: 'orange',
            1.0: 'red'
          }
        });

        console.log('[CrowdHeatmap] Heatmap layer created, adding to map');
        heatLayer.addTo(map);
        console.log('[CrowdHeatmap] Heatmap layer added successfully');

        // Cleanup on unmount or when events change
        return () => {
          console.log('[CrowdHeatmap] Removing heatmap layer');
          map.removeLayer(heatLayer);
        };
      } catch (error) {
        console.error('[CrowdHeatmap] Error creating heatmap layer:', error);
      }
    } else {
      console.log('[CrowdHeatmap] No heatmap points generated');
    }
  }, [activeEvents, map]);

  return null; // This component doesn't render anything directly
}
