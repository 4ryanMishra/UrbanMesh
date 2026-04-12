/**
 * WebSocket hook for real-time city state updates
 */
import { useState, useEffect } from 'react';
import { io, Socket } from 'socket.io-client';
import { CityState } from '../types/cityState';

const BACKEND_URL = 'http://localhost:8000';

export function useWebSocket() {
  const [cityState, setCityState] = useState<CityState | null>(null);
  const [connected, setConnected] = useState(false);
  const [socket, setSocket] = useState<Socket | null>(null);

  useEffect(() => {
    // Fetch initial state via REST
    fetch(`${BACKEND_URL}/api/state`)
      .then(res => res.json())
      .then(data => {
        console.log('[WebSocket] ✓ Initial state loaded');
        console.log('[WebSocket] Initial active_events:', data.active_events);
        setCityState(data);
      })
      .catch(err => {
        console.error('[WebSocket] ✗ Failed to load initial state:', err);
      });

    // Connect to WebSocket
    const newSocket = io(BACKEND_URL, {
      transports: ['websocket', 'polling']
    });

    newSocket.on('connect', () => {
      console.log('[WebSocket] ✓ WebSocket connected, ID:', newSocket.id);
      setConnected(true);
    });

    newSocket.on('disconnect', () => {
      console.log('[WebSocket] ✗ WebSocket disconnected');
      setConnected(false);
    });

    newSocket.on('state_update', (data: CityState) => {
      console.log('[WebSocket] state_update received, tick:', data.tick);
      console.log('[WebSocket] active_events:', data.active_events);
      console.log('[WebSocket] active_events type:', typeof data.active_events);
      console.log('[WebSocket] active_events keys:', data.active_events ? Object.keys(data.active_events) : 'null');
      setCityState(data);
    });

    // Listen for event activation broadcasts
    newSocket.on('event:activated', (event: any) => {
      console.log('[WebSocket] 🎉 event:activated received:', event);
      alert(`Event activated: ${event.event_type} at ${event.primary_nodes}`);
    });

    setSocket(newSocket);

    return () => {
      newSocket.close();
    };
  }, []);

  return { cityState, connected, socket };
}
