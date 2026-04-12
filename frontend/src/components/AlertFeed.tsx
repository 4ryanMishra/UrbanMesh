/**
 * Alert Feed Component
 * PRIORITY: CRITICAL INTERACTIVE FEATURE - REAL-TIME ALERTS
 * 
 * Displays real-time alerts with countdown timers and severity-based styling.
 * Requirements: 16.1, 16.2, 16.3, 16.4, 16.5, 16.6, 16.7, 16.8
 */
import { useState, useEffect, useMemo, useRef } from 'react';
import { Alert } from '../types/cityState';
import './AlertFeed.css';

interface AlertFeedProps {
  alerts: Alert[];
}

// Map alert types to emoji icons
const ALERT_ICONS: Record<Alert['type'], string> = {
  overflow_warning: '⚠️',
  traffic_jam: '🚦',
  emergency_delay: '🚨',
};

// Map severity to border colors
const SEVERITY_COLORS: Record<Alert['severity'], string> = {
  critical: '#F44336',  // Red
  high: '#FF5722',      // Orange
  medium: '#FFC107',    // Amber
  low: '#4CAF50',       // Green
};

export default function AlertFeed({ alerts }: AlertFeedProps) {
  // Safety check - prevent crashes if alerts is undefined or null
  const safeAlerts = alerts || [];
  
  const [isCollapsed, setIsCollapsed] = useState(false);
  const [dismissedAlerts, setDismissedAlerts] = useState<Set<string>>(new Set());
  const [position, setPosition] = useState({ x: window.innerWidth - 680, y: 80 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragOffset, setDragOffset] = useState({ x: 0, y: 0 });
  const panelRef = useRef<HTMLDivElement>(null);

  // Deduplicate alerts by entity_id + type (keep most recent)
  const deduplicatedAlerts = useMemo(() => {
    const alertMap = new Map<string, Alert>();
    
    // Process in reverse to keep most recent
    [...safeAlerts].reverse().forEach(alert => {
      const key = `${alert.entity_id}-${alert.type}`;
      if (!alertMap.has(key) && !dismissedAlerts.has(alert.id)) {
        alertMap.set(key, alert);
      }
    });
    
    return Array.from(alertMap.values()).slice(0, 5); // Limit to 5 unique alerts
  }, [safeAlerts, dismissedAlerts]);

  // Auto-clear dismissed alerts after 30 seconds
  useEffect(() => {
    if (dismissedAlerts.size > 0) {
      const timer = setTimeout(() => {
        setDismissedAlerts(new Set());
      }, 30000);
      return () => clearTimeout(timer);
    }
  }, [dismissedAlerts]);

  // Drag handlers
  const handleMouseDown = (e: React.MouseEvent) => {
    if ((e.target as HTMLElement).closest('.alert-collapse-btn, .alert-dismiss-btn')) return;
    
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

  const handleDismiss = (alertId: string) => {
    setDismissedAlerts(prev => new Set([...prev, alertId]));
  };

  const visibleAlerts = deduplicatedAlerts;

  const formatCountdown = (countdown: number | null): string => {
    if (countdown === null) return '';
    if (countdown < 1) return '< 1 min';
    return `${Math.floor(countdown)} min`;
  };

  return (
    <div 
      ref={panelRef}
      className={`alert-feed ${isCollapsed ? 'collapsed' : ''} ${isDragging ? 'dragging' : ''}`}
      style={{
        left: `${position.x}px`,
        top: `${position.y}px`,
        right: 'auto'
      }}
    >
      <div 
        className="alert-feed-header" 
        onMouseDown={handleMouseDown}
        style={{ cursor: isDragging ? 'grabbing' : 'grab' }}
      >
        <span className="alert-feed-icon">🔔</span>
        <span className="alert-feed-title">Live Alerts</span>
        <span className="alert-count">{visibleAlerts.length}</span>
        <button 
          className="alert-collapse-btn"
          onClick={(e) => {
            e.stopPropagation();
            setIsCollapsed(!isCollapsed);
          }}
          title={isCollapsed ? 'Expand' : 'Collapse'}
        >
          {isCollapsed ? '▼' : '▲'}
        </button>
      </div>

      {!isCollapsed && (
        <div className="alert-feed-content">
          {visibleAlerts.length === 0 ? (
            <div className="alert-empty">
              <span className="alert-empty-icon">✓</span>
              <span className="alert-empty-text">All systems normal</span>
            </div>
          ) : (
            visibleAlerts.map((alert) => (
              <div
                key={alert.id}
                className={`alert-item alert-${alert.severity}`}
                style={{ borderLeftColor: SEVERITY_COLORS[alert.severity] }}
              >
                <button 
                  className="alert-dismiss-btn"
                  onClick={() => handleDismiss(alert.id)}
                  title="Dismiss alert"
                >
                  ×
                </button>
                <div className="alert-header">
                  <span className="alert-icon">{ALERT_ICONS[alert.type]}</span>
                  <span className="alert-severity">{alert.severity.toUpperCase()}</span>
                  {alert.countdown !== null && (
                    <span className="alert-countdown">
                      {formatCountdown(alert.countdown)}
                    </span>
                  )}
                </div>
                <div className="alert-message">{alert.message}</div>
                <div className="alert-entity">ID: {alert.entity_id}</div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
