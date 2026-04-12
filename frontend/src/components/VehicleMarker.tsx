/**
 * Vehicle marker with emoji icons and smooth interpolation
 * 
 * Uses linear interpolation to animate vehicle movement along routes
 * with 100ms update intervals for 60 FPS animation.
 * 
 * **Validates: Requirements 14.1, 14.2, 14.3, 14.4, 14.5, 14.6, 20.5**
 */
import { useState, useEffect, useRef } from 'react';
import { Marker } from 'react-leaflet';
import { Vehicle, RoadSegment } from '../types/cityState';
import { interpolateVehiclePosition } from '../utils/interpolation';
import L from 'leaflet';

interface VehicleMarkerProps {
  vehicle: Vehicle;
  roads: RoadSegment[];
}

// Create animated dot icons with pulsing effect
const emergencyIcon = L.divIcon({
  html: `<div style="
    width: 16px;
    height: 16px;
    background: #ff1744;
    border-radius: 50%;
    box-shadow: 0 0 0 0 rgba(255, 23, 68, 1);
    animation: pulse-red 1.5s infinite;
  "></div>`,
  className: 'vehicle-marker emergency',
  iconSize: [16, 16],
  iconAnchor: [8, 8]
});

const bikeIcon = L.divIcon({
  html: `<div style="
    width: 10px;
    height: 10px;
    background: #00e676;
    border-radius: 50%;
    box-shadow: 0 0 8px rgba(0, 230, 118, 0.6);
  "></div>`,
  className: 'vehicle-marker bike',
  iconSize: [10, 10],
  iconAnchor: [5, 5]
});

const carIcon = L.divIcon({
  html: `<div style="
    width: 12px;
    height: 12px;
    background: #2196f3;
    border-radius: 50%;
    box-shadow: 0 0 8px rgba(33, 150, 243, 0.6);
  "></div>`,
  className: 'vehicle-marker car',
  iconSize: [12, 12],
  iconAnchor: [6, 6]
});

const truckIcon = carIcon; // Reuse car icon for trucks

export default function VehicleMarker({ vehicle, roads }: VehicleMarkerProps) {
  // Safety checks - prevent crashes if data is incomplete
  if (!vehicle || !vehicle.coords) {
    return null;
  }
  
  // Select icon based on vehicle type
  let icon = truckIcon;
  if (vehicle.type === 'emergency') icon = emergencyIcon;
  else if (vehicle.type === 'bike') icon = bikeIcon;
  else if (vehicle.type === 'car') icon = carIcon;
  
  // State for interpolated position
  const [position, setPosition] = useState<[number, number]>([
    vehicle.coords.lat,
    vehicle.coords.lon
  ]);
  
  // Track last update time for smooth animation
  const lastUpdateRef = useRef<number>(Date.now());
  const animationFrameRef = useRef<number | null>(null);
  
  useEffect(() => {
    // Only interpolate if vehicle is en_route with a valid route
    if (vehicle.status !== 'en_route' || !vehicle.route || !Array.isArray(vehicle.route) || vehicle.route.length === 0) {
      setPosition([vehicle.coords.lat, vehicle.coords.lon]);
      return;
    }
    
    // Update position every 100ms for smooth animation
    const updatePosition = () => {
      const now = Date.now();
      const deltaTime = now - lastUpdateRef.current;
      
      // Only update if at least 100ms has passed
      if (deltaTime >= 100) {
        const interpolatedCoords = interpolateVehiclePosition(vehicle, roads);
        setPosition([interpolatedCoords.lat, interpolatedCoords.lon]);
        lastUpdateRef.current = now;
      }
      
      // Schedule next update
      animationFrameRef.current = requestAnimationFrame(updatePosition);
    };
    
    // Start animation loop
    animationFrameRef.current = requestAnimationFrame(updatePosition);
    
    // Cleanup on unmount or when dependencies change
    return () => {
      if (animationFrameRef.current !== null) {
        cancelAnimationFrame(animationFrameRef.current);
      }
    };
  }, [vehicle, roads]);

  return (
    <Marker
      position={position}
      icon={icon}
    />
  );
}
