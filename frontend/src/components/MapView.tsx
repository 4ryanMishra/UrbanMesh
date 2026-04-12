/**
 * Main map component with dark theme
 * Center: Tambaram [12.9255, 80.0983]
 * Tiles: CartoDB Dark Matter
 */
import { MapContainer, TileLayer } from 'react-leaflet';
import { CityState, LayerConfig } from '../types/cityState';
import { useTheme } from '../contexts/ThemeContext';
import RoadPolyline from './RoadPolyline';
import VehicleMarker from './VehicleMarker';
import LandmarkMarker from './LandmarkMarker';
import RouteLine from './RouteLine';
import EventZone from './EventZone';
import RainOverlay from './RainOverlay';
import CrowdMarkers from './CrowdMarkers';
import { ViolationMarker } from './ViolationMarker';
import { TAMBARAM_LANDMARKS } from '../data/landmarks';

// Tambaram center coordinates - WIDE VIEW to see all infrastructure
const TAMBARAM_CENTER: [number, number] = [12.9250, 80.0990];
const INITIAL_ZOOM = 14;  // Closer zoom to see details and labels

// Map tiles - different for dark and light mode
const DARK_TILES = 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png';
const LIGHT_TILES = 'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png';

interface MapViewProps {
  cityState: CityState | null;
  layers: LayerConfig;
}

export default function MapView({ cityState, layers }: MapViewProps) {
  const { theme } = useTheme();
  
  const mapTiles = theme === 'dark' ? DARK_TILES : LIGHT_TILES;
  const mapBackground = theme === 'dark' ? '#E5E3DF' : '#F5F5F5';

  if (!cityState) {
    return (
      <div style={{
        width: '100%',
        height: '100vh',
        background: mapBackground,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: theme === 'dark' ? '#333' : '#666',
        fontSize: '24px',
        fontWeight: 500
      }}>
        Loading UrbanMesh...
      </div>
    );
  }

  return (
    <MapContainer
      center={TAMBARAM_CENTER}
      zoom={INITIAL_ZOOM}
      zoomControl={true}
      style={{ height: '100vh', width: '100%', background: mapBackground }}
    >
      <TileLayer
        url={mapTiles}
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
      />
      
      {/* Landmarks layer - always visible for context */}
      {TAMBARAM_LANDMARKS.map(landmark => (
        <LandmarkMarker key={landmark.id} landmark={landmark} />
      ))}
      
      {/* Rain overlay - district-wide blue overlay for RAIN events */}
      {cityState.active_events && Object.keys(cityState.active_events).length > 0 && (
        <RainOverlay activeEvents={Object.values(cityState.active_events)} />
      )}
      
      {/* Event zones - active scenario events */}
      {cityState.active_events && Object.keys(cityState.active_events).length > 0 && 
        Object.values(cityState.active_events).map(event => (
          <EventZone key={event.event_id} event={event} nodes={cityState.nodes} />
        ))
      }
      
      {/* Crowd markers - people density at events */}
      {cityState.active_events && Object.keys(cityState.active_events).length > 0 && (
        <CrowdMarkers activeEvents={Object.values(cityState.active_events)} />
      )}
      
      {/* Traffic layer - roads with congestion */}
      {layers.traffic && cityState.roads && Array.isArray(cityState.roads) && cityState.roads.map(road => (
        <RoadPolyline key={road.id} road={road} />
      ))}
      
      {/* Vehicle routes - animated paths */}
      {layers.routes && cityState.vehicles && Array.isArray(cityState.vehicles) && cityState.vehicles.map(vehicle => (
        <RouteLine key={`route-${vehicle.id}`} vehicle={vehicle} nodes={cityState.nodes} />
      ))}
      
      {/* Violation markers - traffic violations */}
      {cityState.violations && Array.isArray(cityState.violations) && cityState.violations.map(violation => (
        <ViolationMarker key={violation.id} violation={violation} />
      ))}
      
      {/* Vehicle layer - filter emergency vehicles based on layer toggle */}
      {cityState.vehicles && Array.isArray(cityState.vehicles) && cityState.vehicles
        .filter(vehicle => layers.emergency || vehicle.type !== 'emergency')
        .map(vehicle => (
          <VehicleMarker key={vehicle.id} vehicle={vehicle} roads={cityState.roads} />
        ))
      }
    </MapContainer>
  );
}
