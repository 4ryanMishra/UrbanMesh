/**
 * RoadRiskPanel Component - MVP Version
 * Displays roads sorted by risk score
 */
import React from 'react';
import './RoadRiskPanel.css';

interface Road {
  id: string;
  from_node: string;
  to_node: string;
  congestion_level: number;
  recent_violation_count: number;
  ml_congestion_prob: number;
  ml_violation_prob: number;
}

interface RoadRiskPanelProps {
  roads: Road[];
}

export const RoadRiskPanel: React.FC<RoadRiskPanelProps> = ({ roads }) => {
  // Safety check - prevent crashes if roads is undefined or null
  if (!roads || !Array.isArray(roads) || roads.length === 0) {
    return (
      <div className="road-risk-panel">
        <div className="road-risk-header">
          <span className="road-risk-title">🚨 High Risk Roads</span>
        </div>
        <div className="road-risk-list">
          <div style={{ padding: '20px', textAlign: 'center', color: '#999' }}>
            No road data available
          </div>
        </div>
      </div>
    );
  }

  // Compute risk score for each road
  const roadsWithRisk = roads.map(road => {
    const violationPressure = Math.min((road.recent_violation_count || 0) / 10.0, 1.0);
    const congestionLevel = road.congestion_level || 0;
    const riskScore = (congestionLevel * 0.5 + violationPressure * 0.5) * 100;
    return { 
      ...road, 
      riskScore,
      ml_congestion_prob: road.ml_congestion_prob || 0,
      ml_violation_prob: road.ml_violation_prob || 0
    };
  });

  // Sort by risk score descending
  const sortedRoads = [...roadsWithRisk].sort((a, b) => b.riskScore - a.riskScore);

  // Take top 10
  const topRoads = sortedRoads.slice(0, 10);

  // Get density level
  const getDensityLevel = (congestion: number): string => {
    if (congestion < 0.3) return 'LOW';
    if (congestion < 0.7) return 'MEDIUM';
    return 'HIGH';
  };

  // Get density badge color
  const getDensityColor = (congestion: number): string => {
    if (congestion < 0.3) return '#4caf50';
    if (congestion < 0.7) return '#ff9800';
    return '#f44336';
  };

  // Get risk color
  const getRiskColor = (risk: number): string => {
    if (risk >= 70) return '#f44336';
    if (risk >= 40) return '#ff9800';
    return '#4caf50';
  };

  return (
    <div className="road-risk-panel">
      <div className="road-risk-header">
        <span className="road-risk-title">🚨 High Risk Roads</span>
      </div>
      
      <div className="road-risk-list">
        {topRoads.map((road, index) => (
          <div 
            key={road.id} 
            className={`road-risk-item ${road.riskScore >= 70 ? 'high-risk' : ''}`}
          >
            <div className="road-risk-rank">#{index + 1}</div>
            
            <div className="road-risk-details">
              <div className="road-risk-name">{road.id}</div>
              
              <div className="road-risk-metrics">
                <span 
                  className="road-risk-badge"
                  style={{ backgroundColor: getDensityColor(road.congestion_level) }}
                >
                  {getDensityLevel(road.congestion_level)}
                </span>
                
                <span className="road-risk-violations">
                  ⚠️ {road.recent_violation_count}
                </span>
              </div>
              
              <div className="road-risk-ml">
                <div className="road-risk-ml-item">
                  <span className="road-risk-ml-label">Congestion:</span>
                  <span className="road-risk-ml-value">
                    {(road.ml_congestion_prob * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="road-risk-ml-item">
                  <span className="road-risk-ml-label">Violation:</span>
                  <span className="road-risk-ml-value">
                    {(road.ml_violation_prob * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            </div>
            
            <div className="road-risk-score-container">
              <div 
                className="road-risk-score"
                style={{ color: getRiskColor(road.riskScore) }}
              >
                {road.riskScore.toFixed(0)}
              </div>
              <div className="road-risk-score-label">Risk</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
