# LayerControls Component

## Overview
Interactive control panel for toggling map layer visibility in the UrbanMesh Digital Twin platform.

## Features
- ✅ Toggle buttons for 5 layer types (waste, traffic, emergency, predictions, routes)
- ✅ Persistent preferences using browser localStorage
- ✅ Smooth transitions and hover effects
- ✅ Icon-based UI with visual feedback
- ✅ Responsive design for mobile and desktop

## Requirements Validation
- **18.1**: Provides toggle buttons for each layer ✓
- **18.2**: Hides waste bin markers when disabled ✓
- **18.3**: Hides traffic road polylines when disabled ✓
- **18.4**: Hides emergency vehicles when disabled ✓
- **18.5**: Hides prediction halos when disabled ✓
- **18.6**: Hides route polylines when disabled ✓
- **18.7**: Persists layer preferences in localStorage ✓

## Usage
```tsx
import LayerControls from './components/LayerControls';

function App() {
  const [layers, setLayers] = useState<LayerConfig>({
    waste: true,
    traffic: true,
    emergency: true,
    predictions: true,
    routes: true
  });

  return (
    <>
      <MapView cityState={cityState} layers={layers} />
      <LayerControls layers={layers} onLayerToggle={setLayers} />
    </>
  );
}
```

## Layer Types
1. **Waste Bins** (🗑️) - Shows/hides waste bin markers
2. **Traffic** (🚦) - Shows/hides road congestion visualization
3. **Emergency** (🚑) - Shows/hides emergency vehicles
4. **Predictions** (⚠️) - Shows/hides overflow prediction halos
5. **Routes** (🛣️) - Shows/hides vehicle route polylines

## Styling
- Gradient header with purple theme
- Smooth hover transitions with translateX effect
- Active state with color highlighting
- Icon pulse animation on toggle
- Status indicator (● active / ○ inactive)

## localStorage Key
`urbanmesh_layer_preferences` - Stores JSON object with layer states

## Accessibility
- Keyboard navigation support
- Focus indicators
- Descriptive title attributes
- Semantic button elements
