# ✅ Error Fixed!

## Problem
`Error in simulation loop: name 'Coordinates' is not defined`

## Solution
Added missing import in `backend/simulation/engine.py`:
```python
from models.schemas import CityState, WasteBin, RoadSegment, Vehicle, Alert, Coordinates
```

## 🚀 Restart Backend Now

```bash
Ctrl + C          # Stop backend
python main.py    # Start backend
```

Should work now! The vehicles will start moving.
