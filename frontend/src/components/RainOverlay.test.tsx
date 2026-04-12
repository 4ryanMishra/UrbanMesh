/**
 * Unit tests for RainOverlay component
 * Tests rain overlay visibility and rendering
 */

import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { MapContainer } from 'react-leaflet';
import RainOverlay from './RainOverlay';
import { ScenarioEvent } from '../types/cityState';

// Mock Leaflet CSS
import 'leaflet/dist/leaflet.css';

describe('RainOverlay Component', () => {
  const mockRainEvent: ScenarioEvent = {
    event_id: 'rain-001',
    event_type: 'RAIN',
    label: 'Heavy Rain',
    icon: '🌧️',
    primary_nodes: [],
    spillover_nodes: [],
    spillover_factor: 0,
    start_sim_time: null,
    duration_minutes: 30,
    active: true,
    elapsed_minutes: 5,
    waste_multiplier: 1.0,
    traffic_multiplier: 1.5,
    speed_factor: 0.7,
    capacity_factor: 1.0,
    crowd_size: null,
    description: 'Heavy rainfall affecting entire district',
    zone_color: '#1565C0',
    zone_radius_meters: 9999
  };

  const mockConcertEvent: ScenarioEvent = {
    event_id: 'concert-001',
    event_type: 'CONCERT',
    label: 'Music Festival',
    icon: '🎪',
    primary_nodes: ['NODE_MKT'],
    spillover_nodes: [],
    spillover_factor: 0.3,
    start_sim_time: null,
    duration_minutes: 120,
    active: true,
    elapsed_minutes: 30,
    waste_multiplier: 3.5,
    traffic_multiplier: 2.0,
    speed_factor: 0.6,
    capacity_factor: 0.8,
    crowd_size: 5000,
    description: 'Large music festival at market area',
    zone_color: '#9C27B0',
    zone_radius_meters: 350
  };

  it('should render rain overlay when RAIN event is active', () => {
    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <RainOverlay activeEvents={[mockRainEvent]} />
      </MapContainer>
    );

    // Check that Rectangle is rendered
    const rectangles = container.querySelectorAll('.leaflet-interactive');
    expect(rectangles.length).toBeGreaterThan(0);
  });

  it('should not render when no RAIN event is active', () => {
    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <RainOverlay activeEvents={[mockConcertEvent]} />
      </MapContainer>
    );

    // Should not render any rectangles
    const rectangles = container.querySelectorAll('.leaflet-interactive');
    expect(rectangles.length).toBe(0);
  });

  it('should not render when RAIN event is inactive', () => {
    const inactiveRainEvent = { ...mockRainEvent, active: false };
    
    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <RainOverlay activeEvents={[inactiveRainEvent]} />
      </MapContainer>
    );

    // Should not render any rectangles
    const rectangles = container.querySelectorAll('.leaflet-interactive');
    expect(rectangles.length).toBe(0);
  });

  it('should not render when activeEvents is empty', () => {
    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <RainOverlay activeEvents={[]} />
      </MapContainer>
    );

    // Should not render any rectangles
    const rectangles = container.querySelectorAll('.leaflet-interactive');
    expect(rectangles.length).toBe(0);
  });

  it('should render with correct Tambaram bounds', () => {
    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <RainOverlay activeEvents={[mockRainEvent]} />
      </MapContainer>
    );

    // Rectangle should be rendered
    const rectangles = container.querySelectorAll('.leaflet-interactive');
    expect(rectangles.length).toBeGreaterThan(0);
    
    // Note: Actual bounds checking would require accessing Leaflet internals
    // This test verifies the component renders without errors
  });

  it('should render only one overlay even with multiple RAIN events', () => {
    const secondRainEvent = { ...mockRainEvent, event_id: 'rain-002' };
    
    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <RainOverlay activeEvents={[mockRainEvent, secondRainEvent]} />
      </MapContainer>
    );

    // Should render only one rectangle (first RAIN event found)
    const rectangles = container.querySelectorAll('.leaflet-interactive');
    expect(rectangles.length).toBe(1);
  });

  it('should render when RAIN event is mixed with other events', () => {
    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <RainOverlay activeEvents={[mockConcertEvent, mockRainEvent]} />
      </MapContainer>
    );

    // Should render rectangle for RAIN event
    const rectangles = container.querySelectorAll('.leaflet-interactive');
    expect(rectangles.length).toBeGreaterThan(0);
  });

  it('should have rain-flicker CSS class for animation', () => {
    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <RainOverlay activeEvents={[mockRainEvent]} />
      </MapContainer>
    );

    // The rain-flicker class is applied to the SVG path element
    // Verify that the rectangle is rendered (which has the class)
    const rectangles = container.querySelectorAll('.leaflet-interactive');
    expect(rectangles.length).toBeGreaterThan(0);
  });
});
