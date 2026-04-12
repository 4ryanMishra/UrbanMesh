/**
 * Landmark markers for real places (stations, restaurants, parks, etc.)
 * Makes the map look like Google Maps with labeled places
 */
import { Marker, Tooltip } from 'react-leaflet';
import L from 'leaflet';

export interface Landmark {
  id: string;
  name: string;
  type: 'station' | 'bus_stand' | 'restaurant' | 'park' | 'shop' | 'hospital' | 'school' | 'temple';
  coords: { lat: number; lon: number };
  icon: string;
}

interface LandmarkMarkerProps {
  landmark: Landmark;
}

// Icon styles by type - subtle, aesthetic colors that blend with map
const getIconStyle = (type: string): string => {
  const styles: Record<string, string> = {
    station: 'background: rgba(33, 150, 243, 0.9); color: white;',
    bus_stand: 'background: rgba(255, 152, 0, 0.9); color: white;',
    restaurant: 'background: rgba(244, 67, 54, 0.9); color: white;',
    park: 'background: rgba(76, 175, 80, 0.9); color: white;',
    shop: 'background: rgba(156, 39, 176, 0.9); color: white;',
    hospital: 'background: rgba(233, 30, 99, 0.9); color: white;',
    school: 'background: rgba(0, 188, 212, 0.9); color: white;',
    temple: 'background: rgba(255, 87, 34, 0.9); color: white;'
  };
  return styles[type] || 'background: rgba(117, 117, 117, 0.9); color: white;';
};

export default function LandmarkMarker({ landmark }: LandmarkMarkerProps) {
  // Safety check - prevent crashes if landmark data is incomplete
  if (!landmark || !landmark.coords) {
    return null;
  }
  
  const iconStyle = getIconStyle(landmark.type);
  
  // Subtle, aesthetic marker - blends with map
  const icon = L.divIcon({
    html: `
      <div style="
        ${iconStyle}
        padding: 3px 8px;
        border-radius: 3px;
        font-size: 10px;
        font-weight: 500;
        white-space: nowrap;
        box-shadow: 0 1px 3px rgba(0,0,0,0.2);
        opacity: 0.85;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      ">
        ${landmark.name}
      </div>
    `,
    className: 'landmark-marker',
    iconSize: [100, 20],
    iconAnchor: [50, 10]
  });

  return (
    <Marker
      position={[landmark.coords.lat, landmark.coords.lon]}
      icon={icon}
    >
      <Tooltip permanent={false} direction="top">
        <div style={{ fontSize: '11px' }}>
          <strong>{landmark.name}</strong><br />
          <span style={{ color: '#666', fontSize: '10px' }}>{landmark.type.replace('_', ' ')}</span>
        </div>
      </Tooltip>
    </Marker>
  );
}
