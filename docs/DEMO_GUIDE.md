# UrbanMesh Demo - Quick Start Guide

## 🚀 Launch Demo (Choose One)

### Windows PowerShell
```powershell
.\start_demo.ps1
```

### Windows CMD
```cmd
start_demo.bat
```

### Linux/Mac
```bash
./start_demo.sh
```

### Manual
```bash
# Set environment variable
export DEMO_MODE=1        # Linux/Mac
set DEMO_MODE=1           # Windows CMD
$env:DEMO_MODE=1          # Windows PowerShell

# Start server
cd backend
python main.py
```

## 📋 Pre-Demo Checklist

- [ ] Run validation tests: `python backend/demo/test_scenario.py`
- [ ] Verify all tests pass (8/8)
- [ ] Check frontend is ready to connect
- [ ] Set simulation speed to 60x
- [ ] Prepare demo talking points

## 🎬 Demo Flow (20-30 seconds)

| Time | Stage | What to Show |
|------|-------|--------------|
| 0-5s | City Alive | Vehicles moving, bins filling, traffic flowing |
| 5-10s | Stress Emerges | Market bins critical (red pulse), alerts fire |
| 10-15s | System Responds | Waste truck dispatched, route animated (cyan) |
| 15-20s | Auto Adjust | Emergency vehicle reroutes around congestion |
| 20-25s | Stabilization | Truck reaches bins, overflow prevented |

## 🎯 Key Talking Points

### Predictive Capabilities
- "Notice the Market Street bins are at 83-85% capacity"
- "The system predicts overflow in 7-10 minutes"
- "Alert feed shows countdown timers for each critical bin"

### Autonomous Operations
- "Watch - the system automatically dispatches a waste truck"
- "No human intervention required"
- "VRP optimization calculates the optimal collection route"

### Traffic Intelligence
- "See the heavy congestion at Bus Stand (red roads)"
- "Emergency vehicle detects congestion ahead"
- "System automatically reroutes around the bottleneck"

### Real-Time Adaptation
- "All decisions happen in real-time"
- "System continuously monitors 22 bins, 12 roads, 8 vehicles"
- "Prevents infrastructure failures before they occur"

## 🎨 Visual Highlights to Point Out

- 🔴 **Market bins pulsing red** - Critical status
- 🔴 **Bus Stand roads glowing red** - Heavy congestion
- 💠 **Cyan animated route** - Waste truck path
- 💙 **Blue glowing route** - Emergency vehicle path
- ⏱️ **Countdown timers** - Time until overflow
- 🌊 **Flowing dashes** - Route animation
- 📍 **Smooth movement** - Vehicle interpolation

## 📊 Demo Metrics

### Initial State
- 3 critical bins (Market Street)
- 4 warning bins (Market + Bus Stand)
- 4 congested roads (Bus Stand area)
- 4 idle trucks (ready for dispatch)
- 2 emergency vehicles (1 will reroute)

### Expected Outcomes
- Overflow predictions: 7-10 minutes
- Truck dispatch: Within 5-10 seconds
- Route calculation: Instant
- Emergency reroute: Automatic
- Overflow prevention: Successful

## 🐛 Troubleshooting

### Demo not loading
```bash
# Check environment variable
echo $DEMO_MODE  # Should be "1"

# Verify scenario works
python backend/demo/test_scenario.py
```

### Bins not critical
- Wait 5-10 seconds for simulation to start
- Check simulation speed is 60x
- Verify time-of-day multipliers are active

### Trucks not dispatching
- Ensure 3+ bins reach critical (>85%)
- Check trucks are in idle status
- Wait for VRP optimization trigger

### No rerouting
- Verify Bus Stand roads >60% congestion
- Check emergency vehicle route passes through area
- Ensure Dijkstra algorithm is enabled

## 📱 Frontend Connection

### Default URLs
- Backend API: `http://localhost:8000`
- WebSocket: `ws://localhost:8000`
- API Docs: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
# Opens at http://localhost:5173
```

## ⚙️ Configuration

### Simulation Speed
- Demo mode: 60x (fast demo)
- Standard mode: 5x (realistic)
- Adjustable via API: `POST /api/simulation/speed`

### Time-of-Day Multipliers
- Market: 3.0x (11am-1pm)
- Station: 2.5x (7-8am, 6-7pm)
- Bus Stand: 2.0x (7-9am, 5-7pm)
- Commercial: 2.0x (10am-3pm)
- Residential: 1.5x (7-9pm)

## 📈 Success Indicators

### Demo is Working When:
- ✅ Map loads with dark theme
- ✅ 22 bins visible across city
- ✅ Market bins pulsing red
- ✅ Bus Stand roads showing red
- ✅ Vehicles moving smoothly
- ✅ Alert feed showing warnings
- ✅ Truck receives route and moves
- ✅ Emergency vehicle reroutes

### Demo is Impressive When:
- ✅ Overflow predicted 7-10 min ahead
- ✅ Truck dispatches automatically
- ✅ Route animates with flowing dashes
- ✅ Emergency vehicle avoids congestion
- ✅ All animations smooth at 60 FPS
- ✅ Complete narrative in 20-30 seconds

## 🎓 Demo Script

### Opening (5 seconds)
"This is UrbanMesh - a real-time predictive digital twin for urban infrastructure. You're looking at Tambaram, Chennai, with 22 waste bins, 8 vehicles, and a complete road network, all simulated in real-time."

### Problem Emerges (5 seconds)
"Notice these Market Street bins turning red - they're at 83-85% capacity. The system predicts they'll overflow in just 7 minutes. See the countdown timers in the alert feed."

### System Responds (5 seconds)
"Watch what happens - without any human input, the system automatically dispatches the nearest waste truck. It calculates the optimal route using VRP optimization. See the cyan animated path."

### Autonomous Adaptation (5 seconds)
"Now look at this emergency vehicle. It's heading toward the Bus Stand, but there's heavy congestion ahead - those red roads. The system detects this and automatically reroutes around the bottleneck."

### Resolution (5 seconds)
"The truck reaches the critical bins, collects the waste, and prevents the overflow. The system stabilizes. All of this happened autonomously - predictive, intelligent, and real-time."

### Closing
"This is the future of urban infrastructure management - systems that predict problems before they occur and respond autonomously to prevent failures."

## 📞 Support

### Issues During Demo
1. Check console for errors
2. Verify DEMO_MODE=1 is set
3. Run test suite to validate
4. Restart server if needed
5. Check frontend connection

### Post-Demo
- Review logs for any warnings
- Check performance metrics
- Gather feedback
- Document any issues
- Plan improvements

---

**Demo Duration**: 20-30 seconds  
**Simulation Speed**: 60x  
**Status**: ✅ Ready for deployment  
**Last Updated**: 2026-03-13
