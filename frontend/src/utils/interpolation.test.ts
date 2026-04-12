/**
 * Unit tests for vehicle position interpolation
 * 
 * Tests linear interpolation logic for both simple two-point segments
 * and complex multi-point polylines.
 */

import { describe, it, expect } from 'vitest';
import { interpolateVehiclePosition } from './interpolation';
import { Vehicle, RoadSegment, Coordinates } from '../types/cityState';

describe('interpolateVehiclePosition', () => {
  // Helper to create a test vehicle
  const createVehicle = (
    route: string[],
    currentSegmentIndex: number,
    progress: number,
    coords: Coordinates = { lat: 12.92, lon: 80.10 }
  ): Vehicle => ({
    id: 'TEST_VEHICLE',
    type: 'waste_truck',
    coords,
    status: 'en_route',
    route,
    current_segment_index: currentSegmentIndex,
    progress,
    target_bins: null,
    eta: null
  });

  // Helper to create a test road segment
  const createRoad = (
    fromNode: string,
    toNode: string,
    coords: Coordinates[]
  ): RoadSegment => ({
    id: `ROAD_${fromNode}_${toNode}`,
    from_node: fromNode,
    to_node: toNode,
    coords,
    base_travel_time: 5.0,
    congestion_level: 0.0,
    current_travel_time: 5.0,
    vehicle_count: 0
  });

  it('should interpolate at start of simple two-point segment (progress = 0.0)', () => {
    const start: Coordinates = { lat: 12.920, lon: 80.090 };
    const end: Coordinates = { lat: 12.930, lon: 80.100 };
    
    const vehicle = createVehicle(['NODE_A', 'NODE_B'], 0, 0.0);
    const roads = [createRoad('NODE_A', 'NODE_B', [start, end])];
    
    const result = interpolateVehiclePosition(vehicle, roads);
    
    expect(result.lat).toBeCloseTo(start.lat, 5);
    expect(result.lon).toBeCloseTo(start.lon, 5);
  });

  it('should interpolate at end of simple two-point segment (progress = 1.0)', () => {
    const start: Coordinates = { lat: 12.920, lon: 80.090 };
    const end: Coordinates = { lat: 12.930, lon: 80.100 };
    
    const vehicle = createVehicle(['NODE_A', 'NODE_B'], 0, 1.0);
    const roads = [createRoad('NODE_A', 'NODE_B', [start, end])];
    
    const result = interpolateVehiclePosition(vehicle, roads);
    
    expect(result.lat).toBeCloseTo(end.lat, 5);
    expect(result.lon).toBeCloseTo(end.lon, 5);
  });

  it('should interpolate at midpoint of simple two-point segment (progress = 0.5)', () => {
    const start: Coordinates = { lat: 12.920, lon: 80.090 };
    const end: Coordinates = { lat: 12.930, lon: 80.100 };
    
    const vehicle = createVehicle(['NODE_A', 'NODE_B'], 0, 0.5);
    const roads = [createRoad('NODE_A', 'NODE_B', [start, end])];
    
    const result = interpolateVehiclePosition(vehicle, roads);
    
    const expectedLat = (start.lat + end.lat) / 2;
    const expectedLon = (start.lon + end.lon) / 2;
    
    expect(result.lat).toBeCloseTo(expectedLat, 5);
    expect(result.lon).toBeCloseTo(expectedLon, 5);
  });

  it('should handle multi-point polyline at start (progress = 0.0)', () => {
    const polyline: Coordinates[] = [
      { lat: 12.920, lon: 80.090 },
      { lat: 12.925, lon: 80.095 },
      { lat: 12.930, lon: 80.100 }
    ];
    
    const vehicle = createVehicle(['NODE_A', 'NODE_B'], 0, 0.0);
    const roads = [createRoad('NODE_A', 'NODE_B', polyline)];
    
    const result = interpolateVehiclePosition(vehicle, roads);
    
    expect(result.lat).toBeCloseTo(polyline[0].lat, 5);
    expect(result.lon).toBeCloseTo(polyline[0].lon, 5);
  });

  it('should handle multi-point polyline at end (progress = 1.0)', () => {
    const polyline: Coordinates[] = [
      { lat: 12.920, lon: 80.090 },
      { lat: 12.925, lon: 80.095 },
      { lat: 12.930, lon: 80.100 }
    ];
    
    const vehicle = createVehicle(['NODE_A', 'NODE_B'], 0, 1.0);
    const roads = [createRoad('NODE_A', 'NODE_B', polyline)];
    
    const result = interpolateVehiclePosition(vehicle, roads);
    
    expect(result.lat).toBeCloseTo(polyline[2].lat, 5);
    expect(result.lon).toBeCloseTo(polyline[2].lon, 5);
  });

  it('should return vehicle coords when route is empty', () => {
    const coords: Coordinates = { lat: 12.925, lon: 80.095 };
    const vehicle = createVehicle([], 0, 0.5, coords);
    const roads: RoadSegment[] = [];
    
    const result = interpolateVehiclePosition(vehicle, roads);
    
    expect(result.lat).toBe(coords.lat);
    expect(result.lon).toBe(coords.lon);
  });

  it('should return vehicle coords when segment index is invalid', () => {
    const coords: Coordinates = { lat: 12.925, lon: 80.095 };
    const vehicle = createVehicle(['NODE_A', 'NODE_B'], 5, 0.5, coords);
    const roads = [createRoad('NODE_A', 'NODE_B', [
      { lat: 12.920, lon: 80.090 },
      { lat: 12.930, lon: 80.100 }
    ])];
    
    const result = interpolateVehiclePosition(vehicle, roads);
    
    expect(result.lat).toBe(coords.lat);
    expect(result.lon).toBe(coords.lon);
  });

  it('should return vehicle coords when progress is out of bounds', () => {
    const coords: Coordinates = { lat: 12.925, lon: 80.095 };
    const vehicle = createVehicle(['NODE_A', 'NODE_B'], 0, 1.5, coords);
    const roads = [createRoad('NODE_A', 'NODE_B', [
      { lat: 12.920, lon: 80.090 },
      { lat: 12.930, lon: 80.100 }
    ])];
    
    const result = interpolateVehiclePosition(vehicle, roads);
    
    expect(result.lat).toBe(coords.lat);
    expect(result.lon).toBe(coords.lon);
  });

  it('should return vehicle coords when road segment not found', () => {
    const coords: Coordinates = { lat: 12.925, lon: 80.095 };
    const vehicle = createVehicle(['NODE_A', 'NODE_B'], 0, 0.5, coords);
    const roads = [createRoad('NODE_C', 'NODE_D', [
      { lat: 12.920, lon: 80.090 },
      { lat: 12.930, lon: 80.100 }
    ])];
    
    const result = interpolateVehiclePosition(vehicle, roads);
    
    expect(result.lat).toBe(coords.lat);
    expect(result.lon).toBe(coords.lon);
  });

  it('should interpolate correctly along multi-point polyline at various progress values', () => {
    const polyline: Coordinates[] = [
      { lat: 12.920, lon: 80.090 },
      { lat: 12.925, lon: 80.095 },
      { lat: 12.930, lon: 80.100 }
    ];
    
    const vehicle = createVehicle(['NODE_A', 'NODE_B'], 0, 0.25);
    const roads = [createRoad('NODE_A', 'NODE_B', polyline)];
    
    const result = interpolateVehiclePosition(vehicle, roads);
    
    // Result should be between first and second point
    expect(result.lat).toBeGreaterThanOrEqual(polyline[0].lat);
    expect(result.lat).toBeLessThanOrEqual(polyline[1].lat);
    expect(result.lon).toBeGreaterThanOrEqual(polyline[0].lon);
    expect(result.lon).toBeLessThanOrEqual(polyline[1].lon);
  });

  it('should stay within Tambaram bounds', () => {
    const start: Coordinates = { lat: 12.920, lon: 80.090 };
    const end: Coordinates = { lat: 12.930, lon: 80.100 };
    
    const vehicle = createVehicle(['NODE_A', 'NODE_B'], 0, 0.5);
    const roads = [createRoad('NODE_A', 'NODE_B', [start, end])];
    
    const result = interpolateVehiclePosition(vehicle, roads);
    
    // Tambaram bounds: [12.91-12.94 lat, 80.09-80.11 lon]
    expect(result.lat).toBeGreaterThanOrEqual(12.91);
    expect(result.lat).toBeLessThanOrEqual(12.94);
    expect(result.lon).toBeGreaterThanOrEqual(80.09);
    expect(result.lon).toBeLessThanOrEqual(80.11);
  });
});
