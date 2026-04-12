# ✅ Verification Checklist - After Restart

## Step 1: Restart Backend
```bash
Ctrl + C          # Stop
python main.py    # Start
```

Wait for: "🌐 Server ready at http://localhost:8000"

## Step 2: Refresh Frontend
```bash
F5    # In browser
```

Wait for: Green "● LIVE" indicator

## Step 3: Verify Changes

### ✅ Landmarks Visible?
Look for these labeled places on the map:

- [ ] 🚉 Tambaram Railway Station (blue badge, center-north)
- [ ] 🚌 Tambaram Bus Stand (orange badge, center)
- [ ] 🍽️ Saravana Bhavan (red badge, near station)
- [ ] 🏬 Tambaram Market (purple badge, center-south)
- [ ] 🏥 Tambaram Hospital (pink badge, south)
- [ ] 🌳 Tambaram Park (green badge, south)

**If you see these labels, landmarks are working!** ✅

### ✅ Bins Scattered?
Look at the bin distribution:

- [ ] Bins spread across WIDE area (not clustered)
- [ ] Some bins far north (near 🎡 Children Park)
- [ ] Some bins far south (near 🏥 Hospital)
- [ ] Some bins far east (near 🕉️ Murugan Temple)
- [ ] Some bins far west (near 🛕 Venkateshwara Temple)

**If bins are spread out, not grouped, it's working!** ✅

### ✅ Roads Visible?
Look for colored lines connecting areas:

- [ ] Green lines (clear roads)
- [ ] Yellow/Orange lines (congested roads)
- [ ] Lines are THICK (5-13px)
- [ ] Lines are BRIGHT (not dull)

**If you see colored lines, roads are working!** ✅

### ✅ Realistic Speed?
Watch for 1 minute:

- [ ] Bins fill SLOWLY (not instantly)
- [ ] Fill levels increase by ~0.5-1% per minute
- [ ] Market bins fill faster than residential
- [ ] Backend shows "Speed: 5.0x" in terminal

**If bins fill gradually, speed is correct!** ✅

### ✅ Map Coverage?
Check the map view:

- [ ] Can see Railway Station at top
- [ ] Can see Hospital at bottom
- [ ] Can see Market in middle
- [ ] Can see Parks on sides
- [ ] Zoom level shows street details

**If you see wide area with details, coverage is good!** ✅

## 🐛 Troubleshooting

### "I don't see landmarks"
→ Check browser console (F12) for errors
→ Make sure frontend restarted (F5)
→ Check if landmarks.ts file exists

### "Bins still grouped"
→ Backend not restarted properly
→ Stop backend (Ctrl+C), wait for "Shutting down"
→ Start again (python main.py)
→ Refresh browser (F5)

### "No roads visible"
→ Check backend terminal: should show tick updates
→ Check frontend: green "● LIVE" indicator
→ Try zooming in/out
→ Check if roads have congestion > 0

### "Speed still too fast"
→ Check backend terminal: should show "Speed: 5.0x"
→ If shows "Speed: 60.0x", backend not restarted
→ Stop and start backend again

### "Map too zoomed out"
→ Should be zoom level 14
→ Try zooming in manually
→ Refresh browser (F5)

## 📸 Screenshot Comparison

### Before (Your Screenshot)
- Bins clustered in groups
- No landmark labels
- Small coverage area
- Roads not visible
- Too fast

### After (Expected)
- Bins widely scattered
- 17 landmark labels visible
- Wide coverage (1.5km x 1km)
- Bright colored roads
- Realistic speed

## 🎯 Quick Test

1. **Find Railway Station label** (🚉 blue badge at top)
2. **Find 3 bins near it** (should be spread out, not clustered)
3. **Watch for 1 minute** (bins should increase by ~0.5-1%)
4. **Look for roads** (bright green/yellow lines)
5. **Count landmarks** (should see at least 10 labels)

If all 5 work, you're ready for demo! 🏆

## 📊 Expected Numbers

After restart, backend terminal should show:
```
✓ City state initialized: 22 bins, 12 roads, 3 vehicles
⏱️  Tick 12 | Speed: 5.0x | Time: 14:23:15
```

Frontend should show:
```
UrbanMesh Digital Twin
Tick: 12
Speed: 5.0x
Bins: 22
Alerts: 0
```

Map should show:
- 22 bins (scattered)
- 17 landmarks (labeled)
- 12 roads (colored lines)
- 3 vehicles (when moving)

## ✅ Final Check

Before demo, verify:
- [ ] Backend running (terminal shows ticks)
- [ ] Frontend connected (green "● LIVE")
- [ ] Landmarks visible (see station, bus stand, etc.)
- [ ] Bins scattered (not grouped)
- [ ] Roads visible (colored lines)
- [ ] Speed realistic (5.0x in terminal)
- [ ] Map coverage wide (see multiple landmarks)

**All checked? You're ready to impress the judges!** 🎉
