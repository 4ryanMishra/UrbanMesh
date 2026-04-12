/**
 * Main App component
 */
import { useState } from 'react';
import MapView from './components/MapView';
import LayerControls from './components/LayerControls';
import ControlPanel from './components/ControlPanel';
import AlertFeed from './components/AlertFeed';
import StressGauge from './components/StressGauge';
import EventTimeline from './components/EventTimeline';
import EventOperatorPanel from './components/EventOperatorPanel';
import ThemeToggle from './components/ThemeToggle';
import { VideoFeed } from './components/VideoFeed';
import { ViolationFeed } from './components/ViolationFeed';
import { RoadRiskPanel } from './components/RoadRiskPanel';
import { useWebSocket } from './hooks/useWebSocket';
import { LayerConfig } from './types/cityState';
import './App.css';

export default function App() {
  const { cityState, connected, socket } = useWebSocket();
  
  const [layers, setLayers] = useState<LayerConfig>({
    waste: true,
    traffic: true,
    emergency: true,
    predictions: true,
    routes: true
  });

  const [simulationSpeed, setSimulationSpeed] = useState<number>(5);
  const [timeTravelState, setTimeTravelState] = useState<any>(null);
  const [isEventPanelOpen, setIsEventPanelOpen] = useState(false);

  // Use time-travel state if active, otherwise use live state
  // CRITICAL: Always provide a fallback to prevent blank screen
  const displayState = timeTravelState || cityState || {
    timestamp: new Date().toISOString(),
    tick: 0,
    nodes: [],
    roads: [],
    vehicles: [],
    alerts: [],
    violations: [],
    simulation_speed: 5,
    stress_score: 0,
    active_events: {}
  };

  return (
    <div className="app">
      {/* Connection status indicator */}
      <div className="status-indicator" style={{
        position: 'fixed',
        top: '16px',
        right: '16px',
        zIndex: 1000,
        background: connected ? 'rgba(76, 175, 80, 0.95)' : 'rgba(244, 67, 54, 0.95)',
        color: 'white',
        padding: '8px 16px',
        borderRadius: '6px',
        fontSize: '12px',
        fontWeight: 600,
        boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
        backdropFilter: 'blur(10px)'
      }}>
        {connected ? '● LIVE' : '○ DISCONNECTED'}
      </div>

      {/* Simulation info */}
      <div className="sim-info" style={{
        position: 'fixed',
        top: '16px',
        left: '16px',
        zIndex: 1000,
        background: timeTravelState 
          ? 'rgba(30, 136, 229, 0.95)' 
          : 'rgba(255, 255, 255, 0.95)',
        color: timeTravelState ? 'white' : '#333',
        padding: '12px 16px',
        borderRadius: '6px',
        fontSize: '13px',
        fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
        boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
        backdropFilter: 'blur(10px)',
        lineHeight: '1.6'
      }}>
        <div style={{ fontWeight: 600, marginBottom: '4px' }}>
          UrbanMesh Digital Twin
          {timeTravelState && ' (Projected)'}
        </div>
        <div style={{ fontSize: '12px', color: timeTravelState ? 'rgba(255,255,255,0.9)' : '#666' }}>
          Tick: {displayState.tick} | Speed: {simulationSpeed}x
        </div>
        <div style={{ fontSize: '12px', color: timeTravelState ? 'rgba(255,255,255,0.9)' : '#666' }}>
          Violations: {displayState.violations?.length || 0} | Alerts: {displayState.alerts?.length || 0}
        </div>
      </div>

      {/* Stress Gauge */}
      <div style={{
        position: 'fixed',
        top: '16px',
        left: '240px',
        zIndex: 1000
      }}>
        <StressGauge socket={socket} initialScore={displayState.stress_score || 0} />
      </div>

      {/* Main map */}
      <MapView cityState={displayState} layers={layers} />

      {/* Video Feed (top-left) */}
      <VideoFeed />

      {/* Layer toggle controls */}
      <LayerControls layers={layers} onLayerToggle={setLayers} />

      {/* Simulation control panel */}
      <ControlPanel
        currentSpeed={simulationSpeed}
        currentTick={displayState.tick || 0}
        onSpeedChange={setSimulationSpeed}
        onTimeTravelStateChange={setTimeTravelState}
        onEventsClick={() => setIsEventPanelOpen(true)}
      />

      {/* Right panel with violations and risk */}
      <div style={{
        position: 'fixed',
        top: '80px',
        right: '20px',
        zIndex: 1000,
        display: 'flex',
        flexDirection: 'column',
        gap: '16px',
        width: '350px'
      }}>
        {/* Violation Feed */}
        <ViolationFeed violations={displayState.violations || []} />
        
        {/* Road Risk Panel */}
        <RoadRiskPanel roads={displayState.roads || []} />
      </div>

      {/* Alert feed */}
      <AlertFeed alerts={displayState.alerts || []} />

      {/* Event Timeline */}
      <EventTimeline 
        activeEvents={displayState.active_events ? Object.values(displayState.active_events) : []}
        scheduledEvents={[]}
      />

      {/* Event Operator Panel */}
      <EventOperatorPanel 
        isOpen={isEventPanelOpen}
        onClose={() => setIsEventPanelOpen(false)}
        activeEvents={displayState.active_events ? Object.values(displayState.active_events) : []}
      />

      {/* Theme Toggle */}
      <ThemeToggle />
    </div>
  );
}
