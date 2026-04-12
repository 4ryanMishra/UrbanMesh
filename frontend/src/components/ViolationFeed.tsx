/**
 * ViolationFeed Component - MVP Version
 * Displays list of recent traffic violations
 */
import React from 'react';
import './ViolationFeed.css';

interface Violation {
  id: string;
  type: string;
  road_id: string;
  coords: [number, number];
  timestamp: number;
  severity: number;
  frame_number: number;
}

interface ViolationFeedProps {
  violations: Violation[];
}

export const ViolationFeed: React.FC<ViolationFeedProps> = ({ violations }) => {
  // Safety check - prevent crashes if violations is undefined or null
  const safeViolations = violations || [];
  
  // Get icon for violation type
  const getIcon = (type: string): string => {
    switch (type) {
      case 'signal_violation':
        return '🚦';
      case 'wrong_lane':
        return '⚠️';
      case 'no_helmet':
        return '🏍️';
      case 'no_seatbelt':
        return '🚗';
      default:
        return '⚠️';
    }
  };

  // Format violation type
  const formatType = (type: string): string => {
    return type.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  // Get time ago
  const getTimeAgo = (timestamp: number): string => {
    const seconds = Math.floor((Date.now() / 1000) - timestamp);
    if (seconds < 60) return `${seconds}s ago`;
    const minutes = Math.floor(seconds / 60);
    return `${minutes}m ago`;
  };

  // Get severity color
  const getSeverityColor = (severity: number): string => {
    if (severity >= 0.8) return '#ff0000';
    if (severity >= 0.6) return '#ff6b00';
    return '#ffbf00';
  };

  return (
    <div className="violation-feed">
      <div className="violation-feed-header">
        <span className="violation-feed-title">⚠️ Traffic Violations</span>
        <span className="violation-feed-count">{safeViolations.length}</span>
      </div>
      
      <div className="violation-feed-list">
        {safeViolations.length === 0 ? (
          <div className="violation-feed-empty">
            No recent violations
          </div>
        ) : (
          safeViolations.map((violation) => (
            <div key={violation.id} className="violation-item">
              <div className="violation-icon">
                {getIcon(violation.type)}
              </div>
              
              <div className="violation-details">
                <div className="violation-type">
                  {formatType(violation.type)}
                </div>
                <div className="violation-road">
                  {violation.road_id}
                </div>
                <div className="violation-time">
                  {getTimeAgo(violation.timestamp)}
                </div>
              </div>
              
              <div 
                className="violation-severity-bar"
                style={{
                  width: `${violation.severity * 100}%`,
                  backgroundColor: getSeverityColor(violation.severity)
                }}
              />
            </div>
          ))
        )}
      </div>
    </div>
  );
};
