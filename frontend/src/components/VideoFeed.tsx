/**
 * VideoFeed Component - MVP Version
 * Displays live annotated video feed from CV engine
 */
import React, { useEffect, useState } from 'react';
import './VideoFeed.css';

interface VideoFeedProps {
  roadId?: string;
}

export const VideoFeed: React.FC<VideoFeedProps> = ({ roadId }) => {
  const [frameUrl, setFrameUrl] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string>('');
  const [fps, setFps] = useState<number>(0);
  const [frameCount, setFrameCount] = useState<number>(0);

  useEffect(() => {
    let frameCounter = 0;
    let lastFpsUpdate = Date.now();
    let isMounted = true;

    // Poll /api/video/frame every 100ms (10 FPS)
    const interval = setInterval(async () => {
      if (!isMounted) return;
      
      try {
        const url = roadId 
          ? `/api/video/frame?road_id=${roadId}`
          : '/api/video/frame';
        
        const response = await fetch(url);
        
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }

        const blob = await response.blob();
        const objectUrl = URL.createObjectURL(blob);
        
        // Revoke old URL to prevent memory leak
        if (frameUrl && isMounted) {
          URL.revokeObjectURL(frameUrl);
        }
        
        if (isMounted) {
          setFrameUrl(objectUrl);
          setLoading(false);
          setError('');

          // Update FPS counter
          frameCounter++;
          const now = Date.now();
          if (now - lastFpsUpdate >= 1000) {
            setFps(frameCounter);
            setFrameCount(prev => prev + frameCounter);
            frameCounter = 0;
            lastFpsUpdate = now;
          }
        }
      } catch (err) {
        if (isMounted) {
          setError(err instanceof Error ? err.message : 'Failed to load frame');
          setLoading(false);
        }
      }
    }, 100); // 100ms = 10 FPS

    return () => {
      isMounted = false;
      clearInterval(interval);
      if (frameUrl) {
        URL.revokeObjectURL(frameUrl);
      }
    };
  }, [roadId]);

  return (
    <div className="video-feed">
      <div className="video-feed-header">
        <span className="video-feed-title">🎥 Live Traffic Feed</span>
        <span className="video-feed-fps">{fps} FPS</span>
      </div>
      
      {loading && (
        <div className="video-feed-loading">
          Loading video feed...
        </div>
      )}
      
      {error && (
        <div className="video-feed-error">
          ⚠️ {error}
        </div>
      )}
      
      {frameUrl && !loading && (
        <img 
          src={frameUrl} 
          alt="Traffic video feed" 
          className="video-feed-frame"
        />
      )}
      
      <div className="video-feed-footer">
        Frames: {frameCount}
      </div>
    </div>
  );
};
