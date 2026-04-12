/**
 * Vehicle position interpolation utilities for smooth animation
 * 
 * Implements linear interpolation (lerp) between route nodes with support
 * for multi-point polylines. Updates vehicle position every 100ms for 60 FPS animation.
 */

import { Vehicle, RoadSegment, Coordinates } from '../types/cityState';

/**
 * Calculate Haversine distance between two coordinates in meters
 * Used for accurate geographic distance calculation
 */
function haversineDistance(coord1: Coordinates, coord2: Coordinates): number {
  const R = 6371000; // Earth's radius in meters
  const lat1 = coord1.lat * Math.PI / 180;
  const lat2 = coord2.lat * Math.PI / 180;
  const deltaLat = (coord2.lat - coord1.lat) * Math.PI / 180;
  const deltaLon = (coord2.lon - coord1.lon) * Math.PI / 180;

  const a = Math.sin(deltaLat / 2) * Math.sin(deltaLat / 2) +
            Math.cos(lat1) * Math.cos(lat2) *
            Math.sin(deltaLon / 2) * Math.sin(deltaLon / 2);
  
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  
  return R * c;
}

/**
 * Calculate total length of a polyline in meters
 */
function calculatePolylineLength(polyline: Coordinates[]): number {
  let totalLength = 0;
  
  for (let i = 0; i < polyline.length - 1; i++) {
    totalLength += haversineDistance(polyline[i], polyline[i + 1]);
  }
  
  return totalLength;
}

/**
 * Find road segment connecting two nodes
 */
function findRoadSegment(
  roads: RoadSegment[],
  fromNodeId: string,
  toNodeId: string
): RoadSegment | null {
  return roads.find(
    road => road.from_node === fromNodeId && road.to_node === toNodeId
  ) || null;
}

/**
 * Smooth vehicle position interpolation using linear interpolation (lerp).
 * 
 * Handles both simple two-point segments and complex multi-point polylines.
 * Uses vehicle's progress value [0.0, 1.0] to determine position along route segment.
 * 
 * @param vehicle - Vehicle with current route and progress
 * @param roads - Road network for segment geometry
 * @returns Interpolated coordinates for smooth animation
 * 
 * **Validates: Requirements 14.2, 14.3, 14.4, 14.5, 14.6, 20.5**
 */
export function interpolateVehiclePosition(
  vehicle: Vehicle,
  roads: RoadSegment[]
): Coordinates {
  // Precondition checks
  if (vehicle.route.length === 0) {
    return vehicle.coords;
  }
  
  if (vehicle.current_segment_index < 0 || 
      vehicle.current_segment_index >= vehicle.route.length - 1) {
    return vehicle.coords;
  }
  
  if (vehicle.progress < 0.0 || vehicle.progress > 1.0) {
    return vehicle.coords;
  }
  
  // Get current segment endpoints
  const fromNodeId = vehicle.route[vehicle.current_segment_index];
  const toNodeId = vehicle.route[vehicle.current_segment_index + 1];
  
  // Find road segment geometry
  const road = findRoadSegment(roads, fromNodeId, toNodeId);
  
  if (!road || !road.coords || road.coords.length === 0) {
    return vehicle.coords;
  }
  
  const polyline = road.coords;
  
  // Simple case: straight line between two points
  if (polyline.length === 2) {
    const start = polyline[0];
    const end = polyline[1];
    
    // Linear interpolation (lerp)
    const lat = start.lat + (end.lat - start.lat) * vehicle.progress;
    const lon = start.lon + (end.lon - start.lon) * vehicle.progress;
    
    return { lat, lon };
  }
  
  // Complex case: polyline with multiple points
  // Find which segment of the polyline we're on
  const totalLength = calculatePolylineLength(polyline);
  
  if (totalLength === 0) {
    return polyline[0];
  }
  
  const targetDistance = totalLength * vehicle.progress;
  let accumulatedDistance = 0.0;
  
  for (let i = 0; i < polyline.length - 1; i++) {
    const segmentStart = polyline[i];
    const segmentEnd = polyline[i + 1];
    const segmentLength = haversineDistance(segmentStart, segmentEnd);
    
    if (accumulatedDistance + segmentLength >= targetDistance) {
      // We're on this segment
      const remainingDistance = targetDistance - accumulatedDistance;
      const segmentProgress = segmentLength > 0 ? remainingDistance / segmentLength : 0;
      
      // Lerp within this segment
      const lat = segmentStart.lat + (segmentEnd.lat - segmentStart.lat) * segmentProgress;
      const lon = segmentStart.lon + (segmentEnd.lon - segmentStart.lon) * segmentProgress;
      
      return { lat, lon };
    }
    
    accumulatedDistance += segmentLength;
  }
  
  // Fallback: return end point
  return polyline[polyline.length - 1];
}
