/**
 * Real Tambaram landmarks - makes map look like Google Maps
 * Includes stations, restaurants, parks, shops, hospitals, schools, temples
 */
import { Landmark } from '../components/LandmarkMarker';

export const TAMBARAM_LANDMARKS: Landmark[] = [
  // === MAJOR TRANSPORT HUBS ===
  {
    id: 'landmark_station',
    name: 'Tambaram Railway Station',
    type: 'station',
    coords: { lat: 12.9309, lon: 80.0973 },
    icon: '🚉'
  },
  {
    id: 'landmark_bus',
    name: 'Tambaram Bus Stand',
    type: 'bus_stand',
    coords: { lat: 12.9255, lon: 80.0983 },
    icon: '🚌'
  },
  
  // === RESTAURANTS & FOOD ===
  {
    id: 'landmark_saravana',
    name: 'Saravana Bhavan',
    type: 'restaurant',
    coords: { lat: 12.9268, lon: 80.0978 },
    icon: '🍽️'
  },
  {
    id: 'landmark_kfc',
    name: 'KFC Tambaram',
    type: 'restaurant',
    coords: { lat: 12.9245, lon: 80.1005 },
    icon: '🍗'
  },
  {
    id: 'landmark_dominos',
    name: 'Dominos Pizza',
    type: 'restaurant',
    coords: { lat: 12.9280, lon: 80.0995 },
    icon: '🍕'
  },
  {
    id: 'landmark_ananda',
    name: 'Ananda Bhavan',
    type: 'restaurant',
    coords: { lat: 12.9235, lon: 80.0968 },
    icon: '☕'
  },
  
  // === SHOPPING ===
  {
    id: 'landmark_reliance',
    name: 'Reliance Fresh',
    type: 'shop',
    coords: { lat: 12.9252, lon: 80.1012 },
    icon: '🛒'
  },
  {
    id: 'landmark_more',
    name: 'More Supermarket',
    type: 'shop',
    coords: { lat: 12.9225, lon: 80.0958 },
    icon: '🏪'
  },
  {
    id: 'landmark_market',
    name: 'Tambaram Market',
    type: 'shop',
    coords: { lat: 12.9241, lon: 80.0965 },
    icon: '🏬'
  },
  
  // === HEALTHCARE ===
  {
    id: 'landmark_hospital',
    name: 'Tambaram Hospital',
    type: 'hospital',
    coords: { lat: 12.9195, lon: 80.0985 },
    icon: '🏥'
  },
  {
    id: 'landmark_clinic',
    name: 'Apollo Clinic',
    type: 'hospital',
    coords: { lat: 12.9275, lon: 80.1020 },
    icon: '⚕️'
  },
  
  // === EDUCATION ===
  {
    id: 'landmark_school1',
    name: 'St. Johns School',
    type: 'school',
    coords: { lat: 12.9210, lon: 80.1015 },
    icon: '🏫'
  },
  {
    id: 'landmark_school2',
    name: 'DAV School',
    type: 'school',
    coords: { lat: 12.9290, lon: 80.0960 },
    icon: '📚'
  },
  
  // === PARKS & RECREATION ===
  {
    id: 'landmark_park1',
    name: 'Tambaram Park',
    type: 'park',
    coords: { lat: 12.9200, lon: 80.0995 },
    icon: '🌳'
  },
  {
    id: 'landmark_park2',
    name: 'Children Park',
    type: 'park',
    coords: { lat: 12.9320, lon: 80.0990 },
    icon: '🎡'
  },
  
  // === TEMPLES ===
  {
    id: 'landmark_temple1',
    name: 'Venkateshwara Temple',
    type: 'temple',
    coords: { lat: 12.9215, lon: 80.0945 },
    icon: '🛕'
  },
  {
    id: 'landmark_temple2',
    name: 'Murugan Temple',
    type: 'temple',
    coords: { lat: 12.9285, lon: 80.1030 },
    icon: '🕉️'
  }
];
