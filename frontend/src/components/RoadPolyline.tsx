/**
 * Road polyline with congestion-based color coding
 */
import { Polyline } from 'react-leaflet';
import { RoadSegment } from '../types/cityState';

interface RoadPolylineProps {
  road: RoadSegment;
}

// Color by congestion level - works well on light map
const getRoadColor = (congestion: number): string => {
  if (congestion < 0.3) return '#4CAF50';  // Green - clear
  if (congestion < 0.6) return '#FFA726';  // Orange - moderate
  if (congestion < 0.8) return '#FF5722';  // Deep Orange - heavy
  return '#F44336';  // Red - jammed
};

// Weight scales with congestion - visible but not overwhelming
const getRoadWeight = (congestion: number): number => {
  return 4 + congestion * 6;  // 4px clear → 10px jammed
};

export default function RoadPolyline({ road }: RoadPolylineProps) {
  // Safety check - prevent crashes if road data is incomplete
  if (!road || !road.coords || !Array.isArray(road.coords) || road.coords.length === 0) {
    return null;
  }
  
  const positions = road.coords.map(c => [c.lat, c.lon] as [number, number]);
  const color = getRoadColor(road.congestion_level || 0);
  const weight = getRoadWeight(road.congestion_level || 0);

  return (
    <Polyline
      positions={positions}
      pathOptions={{
        color: color,
        weight: weight,
        opacity: 0.8,
        lineCap: 'round',
        lineJoin: 'round'
      }}
    />
  );
}
