/**
 * TypeScript interfaces matching backend Pydantic models
 */

export interface Coordinates {
  lat: number;
  lon: number;
}

export interface Node {
  id: string;
  name: string;
  coords: Coordinates;
  type: 'station' | 'bus_stand' | 'market' | 'residential' | 'commercial' | 'disposal';
  time_multiplier: Record<number, number>;
}

export interface RoadSegment {
  id: string;
  from_node: string;
  to_node: string;
  coords: Coordinates[];
  base_travel_time: number;
  congestion_level: number;
  current_travel_time: number;
  vehicle_count: number;
  cv_vehicle_count?: number | null;
  has_cv_data?: boolean;
  recent_violation_count?: number;
  ml_congestion_prob?: number;
  ml_violation_prob?: number;
}

export interface Vehicle {
  id: string;
  type: 'waste_truck' | 'emergency' | 'bike' | 'car';
  coords: Coordinates;
  status: 'idle' | 'en_route' | 'collecting' | 'emergency';
  route: string[];
  current_segment_index: number;
  progress: number;
  eta: number | null;
}

export interface Alert {
  id: string;
  type: 'overflow_warning' | 'traffic_jam' | 'emergency_delay';
  severity: 'low' | 'medium' | 'high' | 'critical';
  message: string;
  entity_id: string;
  countdown: number | null;
  timestamp: string;
}

export interface ScenarioEvent {
  event_id: string;
  event_type: 'CONCERT' | 'RAIN' | 'SPORTS' | 'RUSH_HOUR' | 'INFRASTRUCTURE_FAILURE' | 'CUSTOM';
  label: string;
  icon: string;
  primary_nodes: string[];
  spillover_nodes: string[];
  spillover_factor: number;
  zone_center?: Coordinates;  // Event center coordinates
  start_sim_time: string | null;
  duration_minutes: number;
  active: boolean;
  elapsed_minutes: number;
  violation_multiplier: number;
  traffic_multiplier: number;
  speed_factor: number;
  capacity_factor: number;
  crowd_size: number | null;
  description: string | null;
  zone_color: string;
  zone_radius_meters: number;
}

export interface ViolationEvent {
  id: string;
  type: string;
  road_id: string;
  coords: [number, number];
  timestamp: number;
  severity: number;
  frame_number: number;
}

export interface CityState {
  timestamp: string;
  tick: number;
  nodes: Node[];
  roads: RoadSegment[];
  vehicles: Vehicle[];
  alerts: Alert[];
  violations: ViolationEvent[];
  simulation_speed: number;
  stress_score: number;
  active_events?: Record<string, ScenarioEvent>;  // Dictionary with event_id as key
}

export interface LayerConfig {
  waste: boolean;
  traffic: boolean;
  emergency: boolean;
  predictions: boolean;
  routes: boolean;
}

export interface WSMessage {
  type: 'state_update' | 'alert' | 'route_update' | 'simulation_control';
  payload: any;
}
