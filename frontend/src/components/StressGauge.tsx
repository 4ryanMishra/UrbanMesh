/**
 * StressGauge Component
 * 
 * Displays city health stress score (0-100) as an animated SVG arc gauge.
 * Color-coded: green <35, amber <65, orange <85, red ≥85
 * Labels: STABLE/ELEVATED/HIGH/CRITICAL
 * Subscribes to stress:update WebSocket event for real-time updates.
 */
import { useState, useEffect } from 'react';
import { Socket } from 'socket.io-client';

interface StressGaugeProps {
  socket: Socket | null;
  initialScore?: number;
}

export default function StressGauge({ socket, initialScore = 0 }: StressGaugeProps) {
  // Safety check - ensure initialScore is a valid number
  const safeInitialScore = typeof initialScore === 'number' && !isNaN(initialScore) ? initialScore : 0;
  
  const [score, setScore] = useState(safeInitialScore);
  const [animatedScore, setAnimatedScore] = useState(safeInitialScore);

  // Subscribe to stress:update WebSocket event
  useEffect(() => {
    if (!socket) return;

    const handleStressUpdate = (data: { stress_score: number; tick: number }) => {
      const newScore = typeof data.stress_score === 'number' && !isNaN(data.stress_score) ? data.stress_score : 0;
      setScore(newScore);
    };

    socket.on('stress:update', handleStressUpdate);

    return () => {
      socket.off('stress:update', handleStressUpdate);
    };
  }, [socket]);

  // Smooth animation on score changes
  useEffect(() => {
    const duration = 800; // ms
    const startTime = Date.now();
    const startScore = animatedScore;
    const targetScore = score;

    const animate = () => {
      const elapsed = Date.now() - startTime;
      const progress = Math.min(elapsed / duration, 1);
      
      // Ease-out cubic for smooth deceleration
      const eased = 1 - Math.pow(1 - progress, 3);
      const current = startScore + (targetScore - startScore) * eased;
      
      setAnimatedScore(current);

      if (progress < 1) {
        requestAnimationFrame(animate);
      }
    };

    requestAnimationFrame(animate);
  }, [score]);

  // Determine color and label based on score
  const getColorAndLabel = (s: number): { color: string; label: string } => {
    if (s < 35) return { color: '#4CAF50', label: 'STABLE' };
    if (s < 65) return { color: '#FFC107', label: 'ELEVATED' };
    if (s < 85) return { color: '#FF5722', label: 'HIGH' };
    return { color: '#F44336', label: 'CRITICAL' };
  };

  const { color, label } = getColorAndLabel(animatedScore);

  // SVG arc parameters
  const size = 80;
  const strokeWidth = 8;
  const radius = (size - strokeWidth) / 2;
  const circumference = radius * Math.PI; // Half circle
  const arcLength = (animatedScore / 100) * circumference;

  // Arc path (180-degree semicircle from left to right)
  const startAngle = 180;
  const endAngle = 0;
  const startRad = (startAngle * Math.PI) / 180;
  const endRad = (endAngle * Math.PI) / 180;
  
  const x1 = size / 2 + radius * Math.cos(startRad);
  const y1 = size / 2 + radius * Math.sin(startRad);
  const x2 = size / 2 + radius * Math.cos(endRad);
  const y2 = size / 2 + radius * Math.sin(endRad);

  const arcPath = `M ${x1} ${y1} A ${radius} ${radius} 0 0 1 ${x2} ${y2}`;

  return (
    <div style={{
      display: 'flex',
      alignItems: 'center',
      gap: '12px',
      background: 'rgba(255, 255, 255, 0.95)',
      padding: '8px 16px',
      borderRadius: '6px',
      boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
      backdropFilter: 'blur(10px)',
      fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
    }}>
      {/* SVG Arc Gauge */}
      <svg width={size} height={size / 2 + 10} style={{ overflow: 'visible' }}>
        {/* Background arc (gray) */}
        <path
          d={arcPath}
          fill="none"
          stroke="#E0E0E0"
          strokeWidth={strokeWidth}
          strokeLinecap="round"
        />
        
        {/* Animated foreground arc (colored) */}
        <path
          d={arcPath}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={circumference - arcLength}
          style={{
            transition: 'stroke 0.3s ease, stroke-dashoffset 0.8s cubic-bezier(0.4, 0, 0.2, 1)'
          }}
        />
        
        {/* Score text in center */}
        <text
          x={size / 2}
          y={size / 2 + 5}
          textAnchor="middle"
          style={{
            fontSize: '18px',
            fontWeight: 700,
            fill: color,
            transition: 'fill 0.3s ease'
          }}
        >
          {Math.round(animatedScore)}
        </text>
      </svg>

      {/* Label and description */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
        <div style={{
          fontSize: '11px',
          fontWeight: 700,
          color: color,
          letterSpacing: '0.5px',
          transition: 'color 0.3s ease'
        }}>
          {label}
        </div>
        <div style={{
          fontSize: '10px',
          color: '#666',
          fontWeight: 500
        }}>
          City Health
        </div>
      </div>
    </div>
  );
}
