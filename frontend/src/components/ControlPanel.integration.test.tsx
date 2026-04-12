/**
 * Integration tests for ControlPanel time-travel functionality
 * Tests actual API integration with backend
 */
import { describe, it, expect, beforeAll, afterAll } from 'vitest';

describe('ControlPanel - Time Travel Integration', () => {
  const API_BASE = 'http://localhost:8000/api';

  beforeAll(async () => {
    // Wait for backend to be ready
    let retries = 5;
    while (retries > 0) {
      try {
        const response = await fetch(`${API_BASE}/state`);
        if (response.ok) break;
      } catch (e) {
        // Backend not ready yet
      }
      await new Promise(resolve => setTimeout(resolve, 1000));
      retries--;
    }
  });

  it('should fetch initial state from backend', async () => {
    const response = await fetch(`${API_BASE}/state`);
    expect(response.ok).toBe(true);
    
    const state = await response.json();
    expect(state).toBeDefined();
    expect(state.bins).toBeDefined();
    expect(state.roads).toBeDefined();
    expect(state.vehicles).toBeDefined();
    expect(state.alerts).toBeDefined();
    expect(state.tick).toBeGreaterThanOrEqual(0);
  });

  it('should project future state via time-travel endpoint', async () => {
    // Get current state
    const currentResponse = await fetch(`${API_BASE}/state`);
    const currentState = await currentResponse.json();
    const currentTick = currentState.tick;

    // Request projection 15 minutes into future
    const projectionResponse = await fetch(`${API_BASE}/simulation/time-travel`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ offset_minutes: 15 })
    });

    expect(projectionResponse.ok).toBe(true);
    
    const projectedState = await projectionResponse.json();
    
    // Projected state should have advanced tick count
    // 15 minutes = 900 seconds = 180 ticks (at 5-second intervals)
    expect(projectedState.tick).toBeGreaterThan(currentTick);
    expect(projectedState.tick).toBe(currentTick + 180);
  });

  it('should not affect live simulation when projecting', async () => {
    // Get current state
    const beforeResponse = await fetch(`${API_BASE}/state`);
    const beforeState = await beforeResponse.json();
    const beforeTick = beforeState.tick;

    // Request projection
    await fetch(`${API_BASE}/simulation/time-travel`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ offset_minutes: 30 })
    });

    // Wait a bit for simulation to continue
    await new Promise(resolve => setTimeout(resolve, 3000));

    // Get current state again
    const afterResponse = await fetch(`${API_BASE}/state`);
    const afterState = await afterResponse.json();
    const afterTick = afterState.tick;

    // Live simulation should have continued normally
    // Should have advanced by a few ticks, but not jumped to future (30 min = 360 ticks)
    expect(afterTick).toBeGreaterThanOrEqual(beforeTick);
    expect(afterTick).toBeLessThan(beforeTick + 100); // Not jumped to future
  });

  it('should handle different time offsets correctly', async () => {
    const currentResponse = await fetch(`${API_BASE}/state`);
    const currentState = await currentResponse.json();
    const currentTick = currentState.tick;

    // Test multiple offsets
    const offsets = [5, 15, 30, 60];
    
    for (const offset of offsets) {
      const response = await fetch(`${API_BASE}/simulation/time-travel`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ offset_minutes: offset })
      });

      const projectedState = await response.json();
      const expectedTicks = offset * 60 / 5; // minutes * 60 seconds / 5 second ticks
      
      expect(projectedState.tick).toBeGreaterThanOrEqual(currentTick + expectedTicks - 5);
      expect(projectedState.tick).toBeLessThanOrEqual(currentTick + expectedTicks + 5);
    }
  });

  it('should project bin fill levels into future', async () => {
    const currentResponse = await fetch(`${API_BASE}/state`);
    const currentState = await currentResponse.json();

    // Find a bin with positive fill rate
    const binWithFillRate = currentState.bins.find((bin: any) => 
      bin.current_fill_rate > 0 && bin.fill_level < 90
    );

    if (binWithFillRate) {
      const currentFillLevel = binWithFillRate.fill_level;

      // Project 10 minutes into future
      const projectionResponse = await fetch(`${API_BASE}/simulation/time-travel`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ offset_minutes: 10 })
      });

      const projectedState = await projectionResponse.json();
      const projectedBin = projectedState.bins.find((bin: any) => 
        bin.id === binWithFillRate.id
      );

      // Fill level should have increased
      expect(projectedBin.fill_level).toBeGreaterThan(currentFillLevel);
    }
  });

  it('should validate offset_minutes parameter bounds', async () => {
    // Test negative offset (should fail)
    const negativeResponse = await fetch(`${API_BASE}/simulation/time-travel`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ offset_minutes: -5 })
    });

    expect(negativeResponse.ok).toBe(false);

    // Test offset > 60 (should fail)
    const tooLargeResponse = await fetch(`${API_BASE}/simulation/time-travel`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ offset_minutes: 65 })
    });

    expect(tooLargeResponse.ok).toBe(false);

    // Test valid offset (should succeed)
    const validResponse = await fetch(`${API_BASE}/simulation/time-travel`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ offset_minutes: 30 })
    });

    expect(validResponse.ok).toBe(true);
  });

  it('should return complete city state structure in projection', async () => {
    const response = await fetch(`${API_BASE}/simulation/time-travel`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ offset_minutes: 20 })
    });

    const projectedState = await response.json();

    // Verify all required fields are present
    expect(projectedState.timestamp).toBeDefined();
    expect(projectedState.tick).toBeDefined();
    expect(projectedState.nodes).toBeDefined();
    expect(projectedState.bins).toBeDefined();
    expect(projectedState.roads).toBeDefined();
    expect(projectedState.vehicles).toBeDefined();
    expect(projectedState.alerts).toBeDefined();
    expect(projectedState.simulation_speed).toBeDefined();

    // Verify arrays have content
    expect(projectedState.bins.length).toBeGreaterThan(0);
    expect(projectedState.roads.length).toBeGreaterThan(0);
    expect(projectedState.vehicles.length).toBeGreaterThan(0);
  });
});
