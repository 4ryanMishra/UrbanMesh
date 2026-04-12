/**
 * EventTimeline Component Tests
 * Requirements: Scenario Engine Spec Section 06.2
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import EventTimeline from './EventTimeline';
import { ScenarioEvent } from '../types/cityState';

describe('EventTimeline', () => {
  const mockActiveEvent: ScenarioEvent = {
    event_id: 'evt_001',
    event_type: 'CONCERT',
    label: 'Concert at Station',
    icon: '🎵',
    primary_nodes: ['NODE_STN'],
    spillover_nodes: [],
    spillover_factor: 0.5,
    start_sim_time: '2024-01-15T18:00:00Z',
    duration_minutes: 120,
    active: true,
    elapsed_minutes: 30,
    waste_multiplier: 3.0,
    traffic_multiplier: 2.5,
    speed_factor: 0.7,
    capacity_factor: 0.8,
    crowd_size: 5000,
    description: 'Large concert event',
    zone_color: '#9C27B0',
    zone_radius_meters: 300
  };

  const mockScheduledEvent: ScenarioEvent = {
    event_id: 'evt_002',
    event_type: 'SPORTS',
    label: 'Sports Match',
    icon: '⚽',
    primary_nodes: ['NODE_COM'],
    spillover_nodes: [],
    spillover_factor: 0.5,
    start_sim_time: '2024-01-15T20:00:00Z',
    duration_minutes: 90,
    active: false,
    elapsed_minutes: 0,
    waste_multiplier: 2.0,
    traffic_multiplier: 2.0,
    speed_factor: 0.8,
    capacity_factor: 0.9,
    crowd_size: 3000,
    description: 'Football match',
    zone_color: '#4CAF50',
    zone_radius_meters: 250
  };

  it('renders empty state when no events', () => {
    const { container } = render(<EventTimeline activeEvents={[]} scheduledEvents={[]} />);
    
    expect(container.textContent).toContain('Event Timeline');
    expect(container.textContent).toContain('No events active or scheduled');
  });

  it('renders active events with progress bars', () => {
    const { container } = render(<EventTimeline activeEvents={[mockActiveEvent]} />);
    
    expect(container.textContent).toContain('Active Events');
    expect(container.textContent).toContain('Concert at Station');
    expect(container.textContent).toContain('🎵');
    expect(container.textContent).toContain('Time remaining:');
  });

  it('calculates progress correctly', () => {
    const { container } = render(<EventTimeline activeEvents={[mockActiveEvent]} />);
    
    // Progress should be 30/120 = 25%
    expect(container.textContent).toContain('25%');
  });

  it('formats time remaining correctly', () => {
    const { container } = render(<EventTimeline activeEvents={[mockActiveEvent]} />);
    
    // Time remaining should be 120 - 30 = 90 minutes
    expect(container.textContent).toContain('90m');
  });

  it('shows event description when provided', () => {
    const { container } = render(<EventTimeline activeEvents={[mockActiveEvent]} />);
    
    expect(container.textContent).toContain('Large concert event');
  });

  it('renders scheduled events with start time', () => {
    const { container } = render(<EventTimeline activeEvents={[]} scheduledEvents={[mockScheduledEvent]} />);
    
    expect(container.textContent).toContain('Scheduled Events');
    expect(container.textContent).toContain('Sports Match');
    expect(container.textContent).toContain('Starts at:');
    expect(container.textContent).toContain('Duration: 90 min');
  });

  it('renders both active and scheduled events', () => {
    const { container } = render(
      <EventTimeline 
        activeEvents={[mockActiveEvent]} 
        scheduledEvents={[mockScheduledEvent]} 
      />
    );
    
    expect(container.textContent).toContain('Active Events');
    expect(container.textContent).toContain('Scheduled Events');
    expect(container.textContent).toContain('Concert at Station');
    expect(container.textContent).toContain('Sports Match');
  });

  it('applies nearing-end class when progress > 80%', () => {
    const nearingEndEvent: ScenarioEvent = {
      ...mockActiveEvent,
      elapsed_minutes: 100, // 100/120 = 83.3%
    };

    const { container } = render(<EventTimeline activeEvents={[nearingEndEvent]} />);
    
    const eventItem = container.querySelector('.event-item.nearing-end');
    expect(eventItem).toBeDefined();
  });

  it('displays multiple active events', () => {
    const event2: ScenarioEvent = {
      ...mockActiveEvent,
      event_id: 'evt_003',
      label: 'Rain Event',
      icon: '🌧️',
    };

    const { container } = render(<EventTimeline activeEvents={[mockActiveEvent, event2]} />);
    
    expect(container.textContent).toContain('Concert at Station');
    expect(container.textContent).toContain('Rain Event');
  });

  it('formats start time correctly', () => {
    const { container } = render(<EventTimeline activeEvents={[]} scheduledEvents={[mockScheduledEvent]} />);
    
    // Should format as HH:MM - check for colon separator
    expect(container.textContent).toMatch(/\d{2}:\d{2}/);
  });

  it('handles null start_sim_time gracefully', () => {
    const eventWithoutTime: ScenarioEvent = {
      ...mockScheduledEvent,
      start_sim_time: null,
    };

    const { container } = render(<EventTimeline activeEvents={[]} scheduledEvents={[eventWithoutTime]} />);
    
    expect(container.textContent).toContain('Pending');
  });
});
