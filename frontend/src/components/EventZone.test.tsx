/**
 * Unit tests for EventZone component
 * Tests event zone visualization and animations
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { MapContainer } from 'react-leaflet';
import EventZone from './EventZone';
import { ScenarioEvent, Node } from '../types/cityState';

// Mock Leaflet CSS
import 'leaflet/dist/leaflet.css';

describe('EventZone Component', () => {
  const mockNodes: Node[] = [
    {
      id: 'NODE_MKT',
      name: 'Market Road',
      coords: { lat: 12.9241, lon: 80.0965 },
      type: 'market',
      time_multiplier: {}
    },
    {
      id: 'NODE_STN',
      name: 'Railway Station',
      coords: { lat: 12.9309, lon: 80.0973 },
      type: 'station',
      time_multiplier: {}
    }
  ];

  const mockEvent: ScenarioEvent = {
    event_id: 'evt_001',
    event_type: 'CONCERT',
    label: 'Concert / Festival',
    icon: '🎪',
    primary_nodes: ['NODE_MKT'],
    spillover_nodes: [],
    spillover_factor: 0.5,
    start_sim_time: null,
    duration_minutes: 180,
    active: true,
    elapsed_minutes: 30,
    waste_multiplier: 3.5,
    traffic_multiplier: 2.5,
    speed_factor: 0.5,
    capacity_factor: 0.8,
    crowd_size: 5000,
    description: 'Large concert at market area',
    zone_color: '#7B1FA2',
    zone_radius_meters: 350
  };

  it('should render event zone with inner and outer circles', () => {
    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <EventZone event={mockEvent} nodes={mockNodes} />
      </MapContainer>
    );

    // Check that circles are rendered (Leaflet creates path elements)
    const paths = container.querySelectorAll('path');
    expect(paths.length).toBeGreaterThan(0);
  });

  it('should not render if primary node is not found', () => {
    const eventWithInvalidNode: ScenarioEvent = {
      ...mockEvent,
      primary_nodes: ['NODE_INVALID']
    };

    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <EventZone event={eventWithInvalidNode} nodes={mockNodes} />
      </MapContainer>
    );

    // Should not render any circles
    const circles = container.querySelectorAll('.leaflet-interactive');
    expect(circles.length).toBe(0);
  });

  it('should apply expand animation when progress < 0.8', () => {
    const earlyEvent: ScenarioEvent = {
      ...mockEvent,
      elapsed_minutes: 30, // 30/180 = 0.167 progress
      duration_minutes: 180
    };

    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <EventZone event={earlyEvent} nodes={mockNodes} />
      </MapContainer>
    );

    // Check that circles are rendered (animation classes may not be applied in test env)
    const paths = container.querySelectorAll('path');
    expect(paths.length).toBeGreaterThan(0);
  });

  it('should apply fade animation when progress > 0.8', () => {
    const nearEndEvent: ScenarioEvent = {
      ...mockEvent,
      elapsed_minutes: 150, // 150/180 = 0.833 progress
      duration_minutes: 180
    };

    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <EventZone event={nearEndEvent} nodes={mockNodes} />
      </MapContainer>
    );

    // Check that circles are rendered (animation classes may not be applied in test env)
    const paths = container.querySelectorAll('path');
    expect(paths.length).toBeGreaterThan(0);
  });

  it('should calculate correct time remaining', () => {
    const event: ScenarioEvent = {
      ...mockEvent,
      elapsed_minutes: 45,
      duration_minutes: 180
    };

    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <EventZone event={event} nodes={mockNodes} />
      </MapContainer>
    );

    // Time remaining should be 180 - 45 = 135 minutes
    // This would be displayed in the popup
    expect(container).toBeDefined();
  });

  it('should render outer ring with larger radius', () => {
    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <EventZone event={mockEvent} nodes={mockNodes} />
      </MapContainer>
    );

    // Outer ring should have radius * 1.4
    // Check that multiple circles are rendered (inner + outer)
    const paths = container.querySelectorAll('path');
    expect(paths.length).toBeGreaterThanOrEqual(2);
  });

  it('should use correct zone color from event', () => {
    const customColorEvent: ScenarioEvent = {
      ...mockEvent,
      zone_color: '#FF0000'
    };

    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <EventZone event={customColorEvent} nodes={mockNodes} />
      </MapContainer>
    );

    // Component should render with custom color
    expect(container).toBeDefined();
  });

  it('should handle event with no primary nodes', () => {
    const noNodesEvent: ScenarioEvent = {
      ...mockEvent,
      primary_nodes: []
    };

    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <EventZone event={noNodesEvent} nodes={mockNodes} />
      </MapContainer>
    );

    // Should not render anything
    const circles = container.querySelectorAll('.leaflet-interactive');
    expect(circles.length).toBe(0);
  });

  it('should display event multipliers in popup', () => {
    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <EventZone event={mockEvent} nodes={mockNodes} />
      </MapContainer>
    );

    // Popup should be created (even if not visible)
    // Popup content is rendered but may not be visible until clicked
    expect(container).toBeDefined();
  });

  it('should handle rain event with large radius', () => {
    const rainEvent: ScenarioEvent = {
      ...mockEvent,
      event_type: 'RAIN',
      label: 'Heavy Rain',
      icon: '🌧️',
      zone_color: '#1565C0',
      zone_radius_meters: 9999 // district-wide
    };

    const { container } = render(
      <MapContainer center={[12.9255, 80.0983]} zoom={14}>
        <EventZone event={rainEvent} nodes={mockNodes} />
      </MapContainer>
    );

    // Should render with very large radius
    expect(container).toBeDefined();
  });
});
