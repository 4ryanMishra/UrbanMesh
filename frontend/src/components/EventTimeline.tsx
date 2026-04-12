/**
 * Event Timeline Component
 * Shows active and scheduled scenario events in a sidebar timeline
 * Requirements: Scenario Engine Spec Section 06.2
 */
import { ScenarioEvent } from '../types/cityState';
import './EventTimeline.css';

interface EventTimelineProps {
  activeEvents: ScenarioEvent[];
  scheduledEvents?: ScenarioEvent[];
}

export default function EventTimeline({ activeEvents, scheduledEvents = [] }: EventTimelineProps) {
  // Safety check - prevent crashes if activeEvents is undefined or null
  const safeActiveEvents = activeEvents || [];
  const safeScheduledEvents = scheduledEvents || [];
  
  console.log('[EventTimeline] Render');
  console.log('[EventTimeline] activeEvents:', safeActiveEvents);
  console.log('[EventTimeline] activeEvents length:', safeActiveEvents?.length);
  
  // Helper to format time remaining
  const formatTimeRemaining = (minutes: number): string => {
    const mins = Math.floor(minutes);
    const secs = Math.floor((minutes - mins) * 60);
    return `${mins}m ${secs}s`;
  };

  // Helper to format scheduled start time
  const formatStartTime = (startTime: string | null): string => {
    if (!startTime) return 'Pending';
    const date = new Date(startTime);
    const hours = date.getHours().toString().padStart(2, '0');
    const minutes = date.getMinutes().toString().padStart(2, '0');
    return `${hours}:${minutes}`;
  };

  // Calculate progress percentage with safety checks
  const getProgress = (event: ScenarioEvent): number => {
    const elapsed = event.elapsed_minutes || 0;
    const duration = event.duration_minutes || 1;
    return (elapsed / duration) * 100;
  };

  // Determine if event is nearing end
  const isNearingEnd = (event: ScenarioEvent): boolean => {
    return getProgress(event) > 80;
  };

  return (
    <div className="event-timeline">
      <div className="event-timeline-header">
        <span className="event-timeline-icon">⚡</span>
        <span className="event-timeline-title">Event Timeline</span>
      </div>

      <div className="event-timeline-content">
        {/* Active Events Section */}
        {safeActiveEvents.length > 0 && (
          <div className="event-section">
            <div className="event-section-title">Active Events</div>
            {safeActiveEvents.map(event => {
              const progress = getProgress(event);
              const timeRemaining = (event.duration_minutes || 0) - (event.elapsed_minutes || 0);
              const nearingEnd = isNearingEnd(event);

              return (
                <div 
                  key={event.event_id} 
                  className={`event-item active ${nearingEnd ? 'nearing-end' : ''}`}
                >
                  <div className="event-item-header">
                    <span className="event-icon">{event.icon}</span>
                    <span className="event-label">{event.label}</span>
                  </div>
                  
                  <div className="event-progress-container">
                    <div className="event-progress-bar">
                      <div 
                        className="event-progress-fill"
                        style={{ 
                          width: `${progress}%`,
                          backgroundColor: nearingEnd ? '#f44336' : '#4CAF50'
                        }}
                      />
                    </div>
                    <div className="event-progress-text">
                      {progress.toFixed(0)}%
                    </div>
                  </div>

                  <div className="event-time-remaining">
                    <span className="time-label">Time remaining:</span>
                    <span className={`time-value ${nearingEnd ? 'urgent' : ''}`}>
                      {formatTimeRemaining(timeRemaining)}
                    </span>
                  </div>

                  {event.description && (
                    <div className="event-description">
                      {event.description}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}

        {/* Scheduled Events Section */}
        {safeScheduledEvents.length > 0 && (
          <div className="event-section">
            <div className="event-section-title">Scheduled Events</div>
            {safeScheduledEvents.map(event => (
              <div 
                key={event.event_id} 
                className="event-item scheduled"
              >
                <div className="event-item-header">
                  <span className="event-icon">{event.icon}</span>
                  <span className="event-label">{event.label}</span>
                </div>
                
                <div className="event-scheduled-time">
                  <span className="scheduled-label">Starts at:</span>
                  <span className="scheduled-time">
                    {formatStartTime(event.start_sim_time)}
                  </span>
                </div>

                <div className="event-duration">
                  Duration: {event.duration_minutes} min
                </div>

                {event.description && (
                  <div className="event-description">
                    {event.description}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Empty State */}
        {safeActiveEvents.length === 0 && safeScheduledEvents.length === 0 && (
          <div className="event-timeline-empty">
            <div className="empty-icon">📅</div>
            <div className="empty-text">No events active or scheduled</div>
          </div>
        )}
      </div>
    </div>
  );
}
