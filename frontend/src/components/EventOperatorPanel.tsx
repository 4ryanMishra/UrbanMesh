/**
 * Event Operator Panel
 * Slide-in drawer for activating scenario events (concerts, rain, etc.)
 * Requirements: Scenario Engine Spec Section 09.1, 09.2
 */
import { useState } from 'react';
import './EventOperatorPanel.css';

interface EventOperatorPanelProps {
  isOpen: boolean;
  onClose: () => void;
  activeEvents?: any[];
}

// Event presets matching backend EVENT_PRESETS
const EVENT_PRESETS = [
  {
    id: 'CONCERT',
    label: 'Concert',
    icon: '🎵',
    color: '#9C27B0',
    description: 'Large crowd event - 3x waste, 2x traffic'
  },
  {
    id: 'RAIN',
    label: 'Heavy Rain',
    icon: '🌧️',
    color: '#1565C0',
    description: 'District-wide rain - 0.5x speed, 1.5x waste'
  },
  {
    id: 'SPORTS',
    label: 'Sports Match',
    icon: '⚽',
    color: '#FF6F00',
    description: 'Stadium event - 2.5x waste, 1.8x traffic'
  },
  {
    id: 'RUSH_HOUR',
    label: 'Rush Hour',
    icon: '🚗',
    color: '#D32F2F',
    description: 'Peak traffic - 3x traffic, 0.7x speed'
  },
  {
    id: 'INFRASTRUCTURE_FAILURE',
    label: 'Road Closure',
    icon: '🚧',
    color: '#F57C00',
    description: 'Road blocked - 0.3x speed, rerouting needed'
  }
];

const NODES = [
  { id: 'NODE_STN', name: 'Railway Station' },
  { id: 'NODE_BUS', name: 'Bus Stand' },
  { id: 'NODE_MKT', name: 'Market' },
  { id: 'NODE_RES', name: 'Residential' },
  { id: 'NODE_COM', name: 'Commercial' },
  { id: 'NODE_DSP', name: 'Disposal' }
];

export default function EventOperatorPanel({ isOpen, onClose, activeEvents = [] }: EventOperatorPanelProps) {
  const [selectedPreset, setSelectedPreset] = useState<string | null>(null);
  const [selectedNode, setSelectedNode] = useState<string>('NODE_MKT');
  const [customWaste, setCustomWaste] = useState(2.0);
  const [customTraffic, setCustomTraffic] = useState(1.5);
  const [customSpeed, setCustomSpeed] = useState(0.8);
  const [customDuration, setCustomDuration] = useState(15);
  const [activeTab, setActiveTab] = useState<'presets' | 'custom'>('presets');
  const [isActivating, setIsActivating] = useState(false);

  const handleActivatePreset = async () => {
    if (!selectedPreset) {
      alert('⚠️ Please select an event preset first!');
      return;
    }
    
    setIsActivating(true);
    try {
      console.log('Activating event:', { preset: selectedPreset, target_nodes: [selectedNode] });
      
      const response = await fetch('http://localhost:8000/api/events/activate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          preset: selectedPreset,
          target_nodes: [selectedNode]
        })
      });

      if (response.ok) {
        const result = await response.json();
        console.log('Event activated successfully:', result);
        alert(`✅ ${selectedPreset} event activated at ${NODES.find(n => n.id === selectedNode)?.name}!\n\nCheck the map for event zones and effects.`);
      } else {
        const errorText = await response.text();
        console.error('Failed to activate event:', response.status, errorText);
        alert(`❌ Failed to activate event (${response.status}):\n${errorText}\n\nMake sure the backend is running on port 8000.`);
      }
    } catch (error) {
      console.error('Error activating event:', error);
      alert(`❌ Cannot connect to backend!\n\nError: ${error.message}\n\nPlease ensure:\n1. Backend is running (python main.py)\n2. Backend is on http://localhost:8000\n3. No firewall blocking the connection`);
    } finally {
      setIsActivating(false);
    }
  };

  const handleActivateCustom = async () => {
    setIsActivating(true);
    try {
      const response = await fetch('http://localhost:8000/api/events/activate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          preset: 'CUSTOM',
          target_nodes: [selectedNode],
          custom_config: {
            label: 'Custom Event',
            icon: '⚡',
            waste_multiplier: customWaste,
            traffic_multiplier: customTraffic,
            speed_factor: customSpeed,
            capacity_factor: 1.0,
            spillover_factor: 0.5,
            duration_minutes: customDuration,
            zone_color: '#9C27B0',
            zone_radius_meters: 300
          }
        })
      });

      if (response.ok) {
        const result = await response.json();
        console.log('Custom event activated successfully:', result);
        alert(`✅ Custom event activated at ${NODES.find(n => n.id === selectedNode)?.name}!`);
      } else {
        const error = await response.text();
        console.error('Failed to activate custom event:', error);
        alert(`❌ Failed to activate event: ${error}`);
      }
    } catch (error) {
      console.error('Error activating custom event:', error);
      alert(`❌ Error: ${error}`);
    } finally {
      setIsActivating(false);
    }
  };

  if (!isOpen) return null;

  return (
    <>
      {/* Backdrop */}
      <div className="event-panel-backdrop" onClick={onClose} />
      
      {/* Panel */}
      <div className={`event-operator-panel ${isOpen ? 'open' : ''}`}>
        {/* Header */}
        <div className="event-panel-header">
          <span className="event-panel-icon">⚡</span>
          <span className="event-panel-title">Event Operator</span>
          <button className="event-panel-close" onClick={onClose}>×</button>
        </div>

        {/* Tabs */}
        <div className="event-panel-tabs">
          <button
            className={`event-tab ${activeTab === 'presets' ? 'active' : ''}`}
            onClick={() => setActiveTab('presets')}
          >
            Presets
          </button>
          <button
            className={`event-tab ${activeTab === 'custom' ? 'active' : ''}`}
            onClick={() => setActiveTab('custom')}
          >
            Custom
          </button>
        </div>

        {/* Content */}
        <div className="event-panel-content">
          {/* Active Events Display */}
          {activeEvents.length > 0 && (
            <div className="active-events-display">
              <div className="active-events-header">🔥 Active Events ({activeEvents.length})</div>
              {activeEvents.map((event: any, idx: number) => (
                <div key={idx} className="active-event-item">
                  <span className="active-event-label">{event.label || event.event_type}</span>
                  <span className="active-event-node">{event.primary_nodes?.[0] || 'Unknown'}</span>
                </div>
              ))}
            </div>
          )}

          {activeTab === 'presets' ? (
            <>
              <div className="event-presets">
                {EVENT_PRESETS.map(preset => (
                  <button
                    key={preset.id}
                    className={`event-preset-btn ${selectedPreset === preset.id ? 'selected' : ''}`}
                    style={{ borderColor: preset.color }}
                    onClick={() => {
                      setSelectedPreset(preset.id);
                      console.log('Selected preset:', preset.id);
                    }}
                  >
                    <span className="preset-icon">{preset.icon}</span>
                    <span className="preset-label">{preset.label}</span>
                    <span className="preset-desc">{preset.description}</span>
                  </button>
                ))}
              </div>

              {/* Show instruction when preset is selected */}
              {selectedPreset && (
                <div className="preset-selected-hint">
                  ✓ {EVENT_PRESETS.find(p => p.id === selectedPreset)?.label} selected
                  <br />
                  👇 Click ACTIVATE EVENT below
                </div>
              )}
            </>
          ) : (
            <>
              <div className="event-custom-controls">
                <div className="custom-control">
                  <label>Waste Multiplier: {customWaste.toFixed(1)}x</label>
                  <input
                    type="range"
                    min="0.5"
                    max="5.0"
                    step="0.1"
                    value={customWaste}
                    onChange={(e) => setCustomWaste(Number(e.target.value))}
                  />
                </div>

                <div className="custom-control">
                  <label>Traffic Multiplier: {customTraffic.toFixed(1)}x</label>
                  <input
                    type="range"
                    min="0.5"
                    max="5.0"
                    step="0.1"
                    value={customTraffic}
                    onChange={(e) => setCustomTraffic(Number(e.target.value))}
                  />
                </div>

                <div className="custom-control">
                  <label>Speed Factor: {customSpeed.toFixed(1)}x</label>
                  <input
                    type="range"
                    min="0.3"
                    max="1.0"
                    step="0.1"
                    value={customSpeed}
                    onChange={(e) => setCustomSpeed(Number(e.target.value))}
                  />
                </div>

                <div className="custom-control">
                  <label>Duration: {customDuration} minutes</label>
                  <input
                    type="range"
                    min="5"
                    max="60"
                    step="5"
                    value={customDuration}
                    onChange={(e) => setCustomDuration(Number(e.target.value))}
                  />
                </div>
              </div>
            </>
          )}

          {/* Node Selector */}
          <div className="event-node-selector">
            <label>Target Location:</label>
            <select value={selectedNode} onChange={(e) => setSelectedNode(e.target.value)}>
              {NODES.map(node => (
                <option key={node.id} value={node.id}>{node.name}</option>
              ))}
            </select>
          </div>

          {/* Activate Button */}
          <button
            className="event-activate-btn"
            onClick={activeTab === 'presets' ? handleActivatePreset : handleActivateCustom}
            disabled={isActivating || (activeTab === 'presets' && !selectedPreset)}
          >
            <span className="activate-icon">⚡</span>
            <span className="activate-text">
              {isActivating ? 'ACTIVATING...' : 'ACTIVATE EVENT'}
            </span>
          </button>
        </div>
      </div>
    </>
  );
}
