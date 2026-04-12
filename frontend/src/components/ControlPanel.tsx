/**
 * Simulation Control Panel
 * PRIORITY: CRITICAL INTERACTIVE FEATURE
 * 
 * Allows users to control simulation speed and pause/resume simulation.
 * Includes time-travel slider for future state projection.
 * Requirements: 17.1, 17.2, 17.3, 17.4, 17.5, 17.6, 17.7
 */
import { useState, useEffect, useRef } from 'react';
import './ControlPanel.css';
import { CityState } from '../types/cityState';

interface ControlPanelProps {
  currentSpeed: number;
  currentTick: number;
  onSpeedChange: (speed: number) => void;
  onTimeTravelStateChange?: (state: CityState | null) => void;
  onEventsClick?: () => void;
}

const SPEED_OPTIONS = [1, 5, 10, 60];

export default function ControlPanel({ 
  currentSpeed, 
  currentTick, 
  onSpeedChange,
  onTimeTravelStateChange,
  onEventsClick
}: ControlPanelProps) {
  const [isPaused, setIsPaused] = useState(false);
  const [timeTravelOffset, setTimeTravelOffset] = useState(0);
  const [isTimeTraveling, setIsTimeTraveling] = useState(false);
  const [isLoadingProjection, setIsLoadingProjection] = useState(false);
  const [isChaosMode, setIsChaosMode] = useState(false);
  const [position, setPosition] = useState({ x: window.innerWidth - 304, y: 80 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragOffset, setDragOffset] = useState({ x: 0, y: 0 });
  const panelRef = useRef<HTMLDivElement>(null);

  // Drag handlers
  const handleMouseDown = (e: React.MouseEvent) => {
    setIsDragging(true);
    setDragOffset({
      x: e.clientX - position.x,
      y: e.clientY - position.y
    });
  };

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (!isDragging) return;
      
      setPosition({
        x: e.clientX - dragOffset.x,
        y: e.clientY - dragOffset.y
      });
    };

    const handleMouseUp = () => {
      setIsDragging(false);
    };

    if (isDragging) {
      document.addEventListener('mousemove', handleMouseMove);
      document.addEventListener('mouseup', handleMouseUp);
    }

    return () => {
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
    };
  }, [isDragging, dragOffset]);

  const handleSpeedClick = async (speed: number) => {
    try {
      const response = await fetch('http://localhost:8000/api/simulation/speed', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ speed }),
      });

      if (response.ok) {
        onSpeedChange(speed);
      } else {
        console.error('Failed to change simulation speed');
      }
    } catch (error) {
      console.error('Error changing simulation speed:', error);
      // Don't let errors crash the app
    }
  };

  const handlePauseToggle = async () => {
    const newSpeed = isPaused ? 5 : 0.001; // Use very slow speed for "pause"
    try {
      const response = await fetch('http://localhost:8000/api/simulation/speed', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ speed: newSpeed }),
      });

      if (response.ok) {
        setIsPaused(!isPaused);
        onSpeedChange(newSpeed);
      }
    } catch (error) {
      console.error('Error toggling pause:', error);
    }
  };

  const handleTimeTravelChange = async (minutes: number) => {
    setTimeTravelOffset(minutes);
    
    if (minutes === 0) {
      // Return to live mode
      setIsTimeTraveling(false);
      if (onTimeTravelStateChange) {
        onTimeTravelStateChange(null);
      }
      return;
    }

    // Enter time-travel mode and fetch projected state
    setIsTimeTraveling(true);
    setIsLoadingProjection(true);

    try {
      const response = await fetch('http://localhost:8000/api/simulation/time-travel', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ offset_minutes: minutes }),
      });

      if (response.ok) {
        const projectedState = await response.json();
        if (onTimeTravelStateChange) {
          onTimeTravelStateChange(projectedState);
        }
      } else {
        console.error('Failed to fetch time-travel projection');
        // Reset on error
        setIsTimeTraveling(false);
        setTimeTravelOffset(0);
      }
    } catch (error) {
      console.error('Error fetching time-travel projection:', error);
      // Reset on error
      setIsTimeTraveling(false);
      setTimeTravelOffset(0);
    } finally {
      setIsLoadingProjection(false);
    }
  };

  const handleReturnToLive = () => {
    setTimeTravelOffset(0);
    setIsTimeTraveling(false);
    onTimeTravelStateChange?.(null);
  };

  const handleChaosToggle = async () => {
    const newChaosMode = !isChaosMode;
    
    try {
      const response = await fetch('http://localhost:8000/api/simulation/chaos-mode', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ enabled: newChaosMode }),
      });

      if (response.ok) {
        setIsChaosMode(newChaosMode);
        console.log(`Chaos mode ${newChaosMode ? 'enabled' : 'disabled'}`);
      } else {
        console.error('Failed to toggle chaos mode');
      }
    } catch (error) {
      console.error('Error toggling chaos mode:', error);
    }
  };

  return (
    <div 
      ref={panelRef}
      className={`control-panel ${isDragging ? 'dragging' : ''}`}
      style={{
        left: `${position.x}px`,
        top: `${position.y}px`,
        right: 'auto'
      }}
    >
      <div 
        className="control-panel-header"
        onMouseDown={handleMouseDown}
        style={{ cursor: isDragging ? 'grabbing' : 'grab' }}
      >
        <span className="control-panel-icon">⚡</span>
        <span className="control-panel-title">Simulation Control</span>
      </div>

      {/* Time Travel Mode Indicator */}
      {isTimeTraveling && (
        <div className="time-travel-indicator">
          <span className="time-travel-icon">🕐</span>
          <span className="time-travel-text">Time Travel Mode</span>
          <span className="time-travel-offset">+{timeTravelOffset} min</span>
        </div>
      )}

      {/* Chaos Mode Indicator */}
      {isChaosMode && (
        <div className="chaos-mode-indicator">
          <span className="chaos-mode-icon">🔥</span>
          <span className="chaos-mode-text">Chaos Mode Active</span>
          <span className="chaos-mode-status">High Stress</span>
        </div>
      )}

      <div className="control-panel-content">
        {/* Current Status Display */}
        <div className="status-display">
          <div className="status-item">
            <span className="status-label">Speed:</span>
            <span className="status-value">{currentSpeed}x</span>
          </div>
          <div className="status-item">
            <span className="status-label">Tick:</span>
            <span className="status-value">{currentTick}</span>
          </div>
        </div>

        {/* Speed Control Buttons */}
        <div className="speed-controls">
          <div className="speed-label">Speed Multiplier</div>
          <div className="speed-buttons">
            {SPEED_OPTIONS.map((speed) => (
              <button
                key={speed}
                className={`speed-button ${currentSpeed === speed ? 'active' : ''}`}
                onClick={() => handleSpeedClick(speed)}
                disabled={isPaused || isTimeTraveling}
                title={`Set simulation speed to ${speed}x`}
              >
                {speed}x
              </button>
            ))}
          </div>
        </div>

        {/* Pause/Resume Button */}
        <div className="playback-controls">
          <button
            className={`playback-button ${isPaused ? 'paused' : 'playing'}`}
            onClick={handlePauseToggle}
            disabled={isTimeTraveling}
            title={isPaused ? 'Resume simulation' : 'Pause simulation'}
          >
            <span className="playback-icon">{isPaused ? '▶️' : '⏸️'}</span>
            <span className="playback-text">{isPaused ? 'Resume' : 'Pause'}</span>
          </button>
          
          {/* Events Button */}
          {onEventsClick && (
            <button
              className="events-button"
              onClick={onEventsClick}
              title="Open event operator panel"
            >
              <span className="events-icon">⚡</span>
              <span className="events-text">Events</span>
            </button>
          )}
          
          {/* Chaos Mode Toggle */}
          <button
            className={`chaos-button ${isChaosMode ? 'active' : ''}`}
            onClick={handleChaosToggle}
            title={isChaosMode ? 'Disable chaos mode (return to normal)' : 'Enable chaos mode (high stress)'}
          >
            <span className="chaos-icon">{isChaosMode ? '🔥' : '😌'}</span>
            <span className="chaos-text">{isChaosMode ? 'Chaos' : 'Normal'}</span>
          </button>
        </div>

        {/* Time Travel Slider */}
        <div className="time-travel-controls">
          <div className="time-travel-header">
            <span className="time-travel-label">Time Travel</span>
            <span className="time-travel-value">{timeTravelOffset} min</span>
          </div>
          <input
            type="range"
            min="0"
            max="60"
            step="1"
            value={timeTravelOffset}
            onChange={(e) => handleTimeTravelChange(Number(e.target.value))}
            className="time-travel-slider"
            disabled={isLoadingProjection}
            title="Project future state (0-60 minutes)"
          />
          <div className="time-travel-labels">
            <span>Now</span>
            <span>+30m</span>
            <span>+60m</span>
          </div>
          
          {/* Return to Live Button */}
          {isTimeTraveling && (
            <button
              className="return-to-live-button"
              onClick={handleReturnToLive}
              title="Return to live simulation"
            >
              <span className="return-icon">↩️</span>
              <span className="return-text">Return to Live</span>
            </button>
          )}
          
          {isLoadingProjection && (
            <div className="loading-indicator">
              <span className="loading-spinner">⏳</span>
              <span className="loading-text">Projecting future state...</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
