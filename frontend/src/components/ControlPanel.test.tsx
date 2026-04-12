/**
 * Unit tests for ControlPanel component
 * Tests time-travel slider functionality
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import ControlPanel from './ControlPanel';

// Mock fetch globally
global.fetch = vi.fn();

describe('ControlPanel - Time Travel', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render time-travel slider', () => {
    render(
      <ControlPanel
        currentSpeed={5}
        currentTick={100}
        onSpeedChange={vi.fn()}
        onTimeTravelStateChange={vi.fn()}
      />
    );

    const slider = screen.getByTitle('Project future state (0-60 minutes)');
    expect(slider).toBeDefined();
    expect(slider.getAttribute('min')).toBe('0');
    expect(slider.getAttribute('max')).toBe('60');
  });

  it('should show time-travel mode indicator when slider is moved', async () => {
    const onTimeTravelStateChange = vi.fn();
    
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ tick: 200, bins: [], roads: [], vehicles: [], alerts: [] })
    });

    render(
      <ControlPanel
        currentSpeed={5}
        currentTick={100}
        onSpeedChange={vi.fn()}
        onTimeTravelStateChange={onTimeTravelStateChange}
      />
    );

    const slider = screen.getByTitle('Project future state (0-60 minutes)');
    fireEvent.change(slider, { target: { value: '15' } });

    await waitFor(() => {
      expect(screen.getByText('Time Travel Mode')).toBeDefined();
    });
  });

  it('should call time-travel API when slider changes', async () => {
    const onTimeTravelStateChange = vi.fn();
    
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ tick: 200, bins: [], roads: [], vehicles: [], alerts: [] })
    });

    render(
      <ControlPanel
        currentSpeed={5}
        currentTick={100}
        onSpeedChange={vi.fn()}
        onTimeTravelStateChange={onTimeTravelStateChange}
      />
    );

    const slider = screen.getByTitle('Project future state (0-60 minutes)');
    fireEvent.change(slider, { target: { value: '30' } });

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith(
        'http://localhost:8000/api/simulation/time-travel',
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify({ offset_minutes: 30 })
        })
      );
    });
  });

  it('should show "Return to Live" button when in time-travel mode', async () => {
    const onTimeTravelStateChange = vi.fn();
    
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ tick: 200, bins: [], roads: [], vehicles: [], alerts: [] })
    });

    render(
      <ControlPanel
        currentSpeed={5}
        currentTick={100}
        onSpeedChange={vi.fn()}
        onTimeTravelStateChange={onTimeTravelStateChange}
      />
    );

    const slider = screen.getByTitle('Project future state (0-60 minutes)');
    fireEvent.change(slider, { target: { value: '20' } });

    await waitFor(() => {
      expect(screen.getByText('Return to Live')).toBeDefined();
    });
  });

  it('should exit time-travel mode when "Return to Live" is clicked', async () => {
    const onTimeTravelStateChange = vi.fn();
    
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ tick: 200, bins: [], roads: [], vehicles: [], alerts: [] })
    });

    render(
      <ControlPanel
        currentSpeed={5}
        currentTick={100}
        onSpeedChange={vi.fn()}
        onTimeTravelStateChange={onTimeTravelStateChange}
      />
    );

    // Enter time-travel mode
    const slider = screen.getByTitle('Project future state (0-60 minutes)');
    fireEvent.change(slider, { target: { value: '25' } });

    await waitFor(() => {
      expect(screen.getByText('Return to Live')).toBeDefined();
    });

    // Click return to live
    const returnButton = screen.getByText('Return to Live');
    fireEvent.click(returnButton);

    await waitFor(() => {
      expect(onTimeTravelStateChange).toHaveBeenCalledWith(null);
    });
  });

  it('should disable speed controls when in time-travel mode', async () => {
    const onTimeTravelStateChange = vi.fn();
    
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ tick: 200, bins: [], roads: [], vehicles: [], alerts: [] })
    });

    render(
      <ControlPanel
        currentSpeed={5}
        currentTick={100}
        onSpeedChange={vi.fn()}
        onTimeTravelStateChange={onTimeTravelStateChange}
      />
    );

    const slider = screen.getByTitle('Project future state (0-60 minutes)');
    fireEvent.change(slider, { target: { value: '10' } });

    await waitFor(() => {
      const speedButtons = screen.getAllByRole('button').filter(btn => 
        btn.textContent?.includes('x') && !btn.textContent?.includes('Return')
      );
      speedButtons.forEach(btn => {
        expect(btn.hasAttribute('disabled')).toBe(true);
      });
    });
  });

  it('should reset slider to 0 when returning to live mode', async () => {
    const onTimeTravelStateChange = vi.fn();
    
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ tick: 200, bins: [], roads: [], vehicles: [], alerts: [] })
    });

    render(
      <ControlPanel
        currentSpeed={5}
        currentTick={100}
        onSpeedChange={vi.fn()}
        onTimeTravelStateChange={onTimeTravelStateChange}
      />
    );

    const slider = screen.getByTitle('Project future state (0-60 minutes)') as HTMLInputElement;
    
    // Enter time-travel mode
    fireEvent.change(slider, { target: { value: '40' } });
    await waitFor(() => {
      expect(screen.getByText('Return to Live')).toBeDefined();
    });

    // Return to live
    const returnButton = screen.getByText('Return to Live');
    fireEvent.click(returnButton);

    await waitFor(() => {
      expect(slider.value).toBe('0');
    });
  });

  it('should display projected state offset in indicator', async () => {
    const onTimeTravelStateChange = vi.fn();
    
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ tick: 200, bins: [], roads: [], vehicles: [], alerts: [] })
    });

    render(
      <ControlPanel
        currentSpeed={5}
        currentTick={100}
        onSpeedChange={vi.fn()}
        onTimeTravelStateChange={onTimeTravelStateChange}
      />
    );

    const slider = screen.getByTitle('Project future state (0-60 minutes)');
    fireEvent.change(slider, { target: { value: '45' } });

    await waitFor(() => {
      expect(screen.getByText('+45 min')).toBeDefined();
    });
  });

  it('should show loading indicator while fetching projection', async () => {
    const onTimeTravelStateChange = vi.fn();
    
    // Mock a delayed response
    (global.fetch as any).mockImplementationOnce(() => 
      new Promise(resolve => setTimeout(() => resolve({
        ok: true,
        json: async () => ({ tick: 200, bins: [], roads: [], vehicles: [], alerts: [] })
      }), 100))
    );

    render(
      <ControlPanel
        currentSpeed={5}
        currentTick={100}
        onSpeedChange={vi.fn()}
        onTimeTravelStateChange={onTimeTravelStateChange}
      />
    );

    const slider = screen.getByTitle('Project future state (0-60 minutes)');
    fireEvent.change(slider, { target: { value: '30' } });

    // Should show loading indicator
    expect(screen.getByText('Projecting future state...')).toBeDefined();

    // Wait for loading to complete
    await waitFor(() => {
      expect(screen.queryByText('Projecting future state...')).toBeNull();
    }, { timeout: 200 });
  });

  it('should not affect live simulation when in time-travel mode', async () => {
    const onTimeTravelStateChange = vi.fn();
    const onSpeedChange = vi.fn();
    
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ tick: 200, bins: [], roads: [], vehicles: [], alerts: [] })
    });

    render(
      <ControlPanel
        currentSpeed={5}
        currentTick={100}
        onSpeedChange={onSpeedChange}
        onTimeTravelStateChange={onTimeTravelStateChange}
      />
    );

    const slider = screen.getByTitle('Project future state (0-60 minutes)');
    fireEvent.change(slider, { target: { value: '20' } });

    await waitFor(() => {
      expect(onTimeTravelStateChange).toHaveBeenCalled();
    });

    // Speed should not have changed
    expect(onSpeedChange).not.toHaveBeenCalled();
  });
});
