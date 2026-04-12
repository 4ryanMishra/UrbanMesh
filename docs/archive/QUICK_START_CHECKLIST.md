# ✅ Quick Start Checklist

## Current Status
- ✅ Backend code updated (bins scattered, varied rates)
- ✅ Frontend code updated (wider map view)
- ⚠️ **Backend needs restart to apply changes**
- ⚠️ **Frontend needs refresh to see changes**

## 🚀 3-Step Restart Process

### Step 1: Restart Backend (REQUIRED)
```bash
# In backend terminal:
Ctrl + C          # Stop current backend
python main.py    # Start again
```

**OR** just double-click `START_BACKEND.bat` again

**Wait for**: "🌐 Server ready at http://localhost:8000"

### Step 2: Refresh Frontend (REQUIRED)
```bash
# In browser:
F5    # Refresh page
```

**Wait for**: Green "● LIVE" indicator in top-right

### Step 3: Verify Changes
Look for these signs:

✅ **Bins scattered** (not in groups of 4)
✅ **Different colors** (green, amber, orange)
✅ **Pulsing animations** (orange bins pulse fast)
✅ **Wider map view** (more of Tambaram visible)

## 🎯 Quick Test

1. Find **BIN_MKT_05** (Market area, East side)
   - Should be **ORANGE** (91% full)
   - Should be **PULSING FAST**
   - Hover: "Overflow in ~2 minutes"

2. Find **BIN_RES_03** (Residential area, East side)
   - Should be **GREEN** (25% full)
   - Should be **NOT PULSING**
   - Filling very slowly

3. Watch for **2 minutes**
   - BIN_MKT_05 should hit 100% (turn RED)
   - BIN_RES_03 should barely move (maybe 27%)

## 🐛 Troubleshooting

### "I don't see scattered bins"
→ Did you restart backend? (Ctrl+C then python main.py)
→ Did you refresh browser? (F5)

### "Everything is still grouped"
→ Backend is still running old code
→ Make sure you stopped it (Ctrl+C)
→ Check terminal shows "🛑 Shutting down..."
→ Then start again

### "Nothing is moving"
→ Check backend terminal: should show "Tick 12 | Speed: 60.0x"
→ Check frontend: should show green "● LIVE"
→ If red "○ DISCONNECTED", restart backend

### "I see errors in terminal"
→ Share the error message
→ Might need: `pip install -r requirements.txt`

## 📊 Expected Performance

**At 60x speed:**
- Tick updates every 5 seconds
- Market bins: +4% per real second
- Residential bins: +1% per real second
- First overflow: ~2-3 minutes

**Backend terminal should show:**
```
⏱️  Tick 12 | Speed: 60.0x | Time: 14:23:15
⏱️  Tick 24 | Speed: 60.0x | Time: 14:24:15
⏱️  Tick 36 | Speed: 60.0x | Time: 14:25:15
```

**Frontend should show:**
- Green "● LIVE" indicator
- Bins changing color as they fill
- Pulsing animations on critical bins
- Smooth updates every 5 seconds

## 🎬 Ready for Demo?

Once you see:
- ✅ Bins scattered randomly
- ✅ Different colors (green/amber/orange)
- ✅ Pulsing animations
- ✅ Fill levels changing
- ✅ Green "● LIVE" indicator

**You're ready to impress the judges!** 🏆

## 📁 Files to Keep Open

For demo presentation:
1. Browser with map (main visual)
2. Backend terminal (shows technical depth)
3. `EXPECTED_VISUALIZATION.md` (talking points)

For troubleshooting:
1. `BACKEND_CONTROL.md` (restart instructions)
2. `RESTART_INSTRUCTIONS.md` (what changed)
