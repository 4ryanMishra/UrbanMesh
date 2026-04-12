/**
 * Animated route polyline for vehicles
 * Shows the path vehicles are following with flowing animation
 */
import { Polyline } from 'react-leaflet';
import { Vehicle, Node } from '../types/cityState';
import { useEffect, useState } from 'react';

interface RouteLineProps {
  vehicle: Vehicle;
  nodes: Node[];
}

// Get route coordinates from node IDs with safety checks
const getRouteCoordinates = (route: string[], nodes: Node[]): [number, number][] => {
  if (!route || !Array.isArray(route) || !nodes || !Array.isArray(nodes)) {
    return [];
  }
  const nodeMap = new Map(nodes.map(n => [n.id, n]));
  return route
    .map(nodeId => nodeMap.get(nodeId))
    .filter(node => node !== undefined)
    .map(node => [node!.coords.lat, node!.coords.lon] as [number, number]);
};

// Color by vehicle type
const getRouteColor = (type: string): string => {
  return type === 'waste_truck' ? '#00BCD4' : '#1E88E5';  // Cyan for trucks, blue for emergency
};

export default function RouteLine({ vehicle, nodes }: RouteLineProps) {
  // Safety checks - prevent crashes if data is incomplete
  if (!vehicle || !nodes || !Array.isArray(nodes)) {
    return null;
  }
  
  const [dashOffset, setDashOffset] = useState(0);

  // Animate dash offset for flowing effect
  useEffect(() => {
    const interval = setInterval(() => {
      setDashOffset(prev => (prev + 1) % 20);
    }, 50);
    return () => clearInterval(interval);
  }, []);

  if (vehicle.status !== 'en_route' || !vehicle.route || !Array.isArray(vehicle.route) || vehicle.route.length < 2) {
    return null;
  }

  const positions = getRouteCoordinates(vehicle.route, nodes);
  
  // If no valid positions, don't render
  if (positions.length < 2) {
    return null;
  }
  
  const color = getRouteColor(vehicle.type);
  const isEmergency = vehicle.type === 'emergency';

  return (
    <Polyline
      positions={positions}
      pathOptions={{
        color: color,
        weight: 3,
        opacity: 0.6,
        dashArray: '10, 10',
        dashOffset: dashOffset.toString(),
        lineCap: 'round',
        lineJoin: 'round',
        className: isEmergency ? 'glow' : ''
      }}
    />
  );
}
