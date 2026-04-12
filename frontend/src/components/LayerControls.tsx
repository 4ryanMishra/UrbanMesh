/**
 * Layer toggle controls with localStorage persistence
 * PRIORITY: USER-FACING INTERACTIVE FEATURE
 * 
 * Requirements: 18.1, 18.2, 18.3, 18.4, 18.5, 18.6, 18.7
 */
import { useEffect, useState, useRef } from 'react';
import { LayerConfig } from '../types/cityState';
import './LayerControls.css';

interface LayerControlsProps {
  layers: LayerConfig;
  onLayerToggle: (layers: LayerConfig) => void;
}

const STORAGE_KEY = 'urbanmesh_layer_preferences';
const POSITION_KEY = 'urbanmesh_layer_position';

export default function LayerControls({ layers, onLayerToggle }: LayerControlsProps) {
  const [position, setPosition] = useState({ x: 24, y: window.innerHeight - 500 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragOffset, setDragOffset] = useState({ x: 0, y: 0 });
  const panelRef = useRef<HTMLDivElement>(null);

  // Load layer preferences from localStorage on mount
  useEffect(() => {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) {
      try {
        const parsed = JSON.parse(stored);
        onLayerToggle(parsed);
      } catch (e) {
        console.warn('Failed to parse stored layer preferences:', e);
      }
    }

    // Load saved position
    const savedPos = localStorage.getItem(POSITION_KEY);
    if (savedPos) {
      try {
        setPosition(JSON.parse(savedPos));
      } catch (e) {
        console.warn('Failed to parse saved position:', e);
      }
    }
  }, []);

  // Persist layer preferences to localStorage whenever they change
  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(layers));
  }, [layers]);

  // Save position to localStorage
  useEffect(() => {
    localStorage.setItem(POSITION_KEY, JSON.stringify(position));
  }, [position]);

  const handleMouseDown = (e: React.MouseEvent) => {
    if ((e.target as HTMLElement).closest('.layer-toggle')) return;
    
    setIsDragging(true);
    setDragOffset({
      x: e.clientX - position.x,
      y: e.clientY - position.y
    });
  };

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (!isDragging) return;

      const newX = e.clientX - dragOffset.x;
      const newY = e.clientY - dragOffset.y;

      // Constrain to viewport
      const maxX = window.innerWidth - (panelRef.current?.offsetWidth || 220);
      const maxY = window.innerHeight - (panelRef.current?.offsetHeight || 400);

      setPosition({
        x: Math.max(0, Math.min(newX, maxX)),
        y: Math.max(0, Math.min(newY, maxY))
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

  const toggleLayer = (layerName: keyof LayerConfig) => {
    const newLayers = {
      ...layers,
      [layerName]: !layers[layerName]
    };
    onLayerToggle(newLayers);
  };

  return (
    <div
      ref={panelRef}
      className={`layer-controls ${isDragging ? 'dragging' : ''}`}
      style={{
        left: `${position.x}px`,
        top: `${position.y}px`,
        bottom: 'auto'
      }}
    >
      <div 
        className="layer-controls-header"
        onMouseDown={handleMouseDown}
        style={{ cursor: isDragging ? 'grabbing' : 'grab' }}
      >
        <span className="layer-controls-icon">🗺️</span>
        <span className="layer-controls-title">Map Layers</span>
      </div>
      
      <div className="layer-controls-list">
        {/* Waste Bins Layer */}
        <button
          className={`layer-toggle ${layers.waste ? 'active' : ''}`}
          onClick={() => toggleLayer('waste')}
          title="Toggle waste bin markers"
        >
          <span className="layer-icon">🗑️</span>
          <span className="layer-name">Waste Bins</span>
          <span className="layer-status">{layers.waste ? '●' : '○'}</span>
        </button>

        {/* Traffic Layer */}
        <button
          className={`layer-toggle ${layers.traffic ? 'active' : ''}`}
          onClick={() => toggleLayer('traffic')}
          title="Toggle traffic congestion visualization"
        >
          <span className="layer-icon">🚦</span>
          <span className="layer-name">Traffic</span>
          <span className="layer-status">{layers.traffic ? '●' : '○'}</span>
        </button>

        {/* Emergency Vehicles Layer */}
        <button
          className={`layer-toggle ${layers.emergency ? 'active' : ''}`}
          onClick={() => toggleLayer('emergency')}
          title="Toggle emergency vehicles"
        >
          <span className="layer-icon">🚑</span>
          <span className="layer-name">Emergency</span>
          <span className="layer-status">{layers.emergency ? '●' : '○'}</span>
        </button>

        {/* Predictions Layer */}
        <button
          className={`layer-toggle ${layers.predictions ? 'active' : ''}`}
          onClick={() => toggleLayer('predictions')}
          title="Toggle overflow prediction halos"
        >
          <span className="layer-icon">⚠️</span>
          <span className="layer-name">Predictions</span>
          <span className="layer-status">{layers.predictions ? '●' : '○'}</span>
        </button>

        {/* Routes Layer */}
        <button
          className={`layer-toggle ${layers.routes ? 'active' : ''}`}
          onClick={() => toggleLayer('routes')}
          title="Toggle vehicle route visualization"
        >
          <span className="layer-icon">🛣️</span>
          <span className="layer-name">Routes</span>
          <span className="layer-status">{layers.routes ? '●' : '○'}</span>
        </button>
      </div>
    </div>
  );
}
