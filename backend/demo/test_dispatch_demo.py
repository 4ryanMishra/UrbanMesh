"""
Demo script to showcase the dispatch system in action.

This demonstrates the "System Intervention" stage of the demo where UrbanMesh
autonomously dispatches a waste truck when bins reach critical levels.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.schemas import CityState, Vehicle, WasteBin, Node, RoadSegment, Coordinates
from simulation.engine import run_simulation_tick
from datetime import datetime
import time


def create_demo_state():
    """Create a demo city state with bins approaching critical levels."""
    # Create nodes
    nodes = [
        Node(id="NODE_STN", name="Railway Station", coords=Coordinates(lat=12.9309, lon=80.0973), 
             type="station", time_multiplier={7: 2.5, 8: 2.5}),
        Node(id="NODE_BUS", name="Bus Stand", coords=Coordinates(lat=12.9255, lon=80.0983), 
             type="bus_stand", time_multiplier={7: 2.0, 8: 2.0}),
        Node(id="NODE_MKT", name="Market Road", coords=Coordinates(lat=12.9241, lon=80.0965), 
             type="market", time_multiplier={11: 3.0, 12: 3.0}),
        Node(id="NODE_DSP", name="Disposal Point", coords=Coordinates(lat=12.9195, lon=80.0950), 
             type="disposal", time_multiplier={})
    ]
    
    # Create bins - 3 at critical levels to trigger dispatch
    bins = [
        WasteBin(id="BIN_STN_01", node_id="NODE_STN", coords=Coordinates(lat=12.9309, lon=80.0973),
                 fill_level=87.0, base_fill_rate=0.5, current_fill_rate=0.5),  # CRITICAL
        WasteBin(id="BIN_BUS_01", node_id="NODE_BUS", coords=Coordinates(lat=12.9255, lon=80.0983),
                 fill_level=90.0, base_fill_rate=0.6, current_fill_rate=0.6),  # CRITICAL
        WasteBin(id="BIN_MKT_01", node_id="NODE_MKT", coords=Coordinates(lat=12.9241, lon=80.0965),
                 fill_level=88.0, base_fill_rate=0.7, current_fill_rate=0.7),  # CRITICAL
        WasteBin(id="BIN_MKT_02", node_id="NODE_MKT", coords=Coordinates(lat=12.9241, lon=80.0965),
                 fill_level=65.0, base_fill_rate=0.4, current_fill_rate=0.4),  # Normal
    ]
    
    # Create road network
    roads = [
        RoadSegment(id="ROAD_STN_BUS", from_node="NODE_STN", to_node="NODE_BUS",
                   coords=[Coordinates(lat=12.9309, lon=80.0973), Coordinates(lat=12.9255, lon=80.0983)],
                   base_travel_time=3.0, current_travel_time=3.0, congestion_level=0.0),
        RoadSegment(id="ROAD_BUS_MKT", from_node="NODE_BUS", to_node="NODE_MKT",
                   coords=[Coordinates(lat=12.9255, lon=80.0983), Coordinates(lat=12.9241, lon=80.0965)],
                   base_travel_time=2.5, current_travel_time=2.5, congestion_level=0.0),
        RoadSegment(id="ROAD_MKT_DSP", from_node="NODE_MKT", to_node="NODE_DSP",
                   coords=[Coordinates(lat=12.9241, lon=80.0965), Coordinates(lat=12.9195, lon=80.0950)],
                   base_travel_time=4.0, current_travel_time=4.0, congestion_level=0.0),
        RoadSegment(id="ROAD_STN_MKT", from_node="NODE_STN", to_node="NODE_MKT",
                   coords=[Coordinates(lat=12.9309, lon=80.0973), Coordinates(lat=12.9241, lon=80.0965)],
                   base_travel_time=5.0, current_travel_time=5.0, congestion_level=0.0),
    ]
    
    # Create idle waste truck - ready to be dispatched
    vehicles = [
        Vehicle(id="TRUCK_01", type="waste_truck", coords=Coordinates(lat=12.9309, lon=80.0973),
                status="idle", route=[], current_segment_index=0, progress=0.0),
        Vehicle(id="EMERGENCY_01", type="emergency", coords=Coordinates(lat=12.9255, lon=80.0983),
                status="idle", route=[], current_segment_index=0, progress=0.0)
    ]
    
    # Create city state
    state = CityState(
        timestamp=datetime.now(),
        tick=0,
        nodes=nodes,
        bins=bins,
        roads=roads,
        vehicles=vehicles,
        alerts=[],
        simulation_speed=1.0
    )
    
    return state


def print_state_summary(state: CityState, tick_num: int):
    """Print a summary of the current state."""
    print(f"\n{'='*70}")
    print(f"TICK {tick_num} - {state.timestamp.strftime('%H:%M:%S')}")
    print(f"{'='*70}")
    
    # Print bin status
    print("\n📦 BIN STATUS:")
    critical_count = 0
    for bin in state.bins:
        status_emoji = "🟢" if bin.fill_level < 70 else "🟡" if bin.fill_level < 85 else "🔴"
        print(f"  {status_emoji} {bin.id}: {bin.fill_level:.1f}% ({bin.status})")
        if bin.fill_level > 85:
            critical_count += 1
    
    print(f"\n⚠️  CRITICAL BINS: {critical_count}")
    
    # Print vehicle status
    print("\n🚛 VEHICLE STATUS:")
    for vehicle in state.vehicles:
        emoji = "🚛" if vehicle.type == "waste_truck" else "🚑"
        status_text = f"{vehicle.status.upper()}"
        if vehicle.status == "en_route" and len(vehicle.route) > 0:
            route_str = " → ".join(vehicle.route)
            status_text += f" | Route: {route_str}"
            if vehicle.target_bins:
                status_text += f" | Targets: {len(vehicle.target_bins)} bins"
        print(f"  {emoji} {vehicle.id}: {status_text}")
    
    # Print alerts
    if state.alerts:
        print("\n🚨 ALERTS:")
        for alert in state.alerts:
            print(f"  ⚠️  {alert.message}")


def run_demo():
    """Run the dispatch demo."""
    print("\n" + "="*70)
    print("🏙️  URBANMESH DISPATCH SYSTEM DEMO")
    print("="*70)
    print("\nThis demo shows the autonomous dispatch system in action.")
    print("Watch as the system detects critical bins and dispatches a truck!")
    print("\nPress Ctrl+C to stop the demo.\n")
    
    # Create initial state
    state = create_demo_state()
    
    # Print initial state
    print_state_summary(state, 0)
    
    print("\n⏳ Starting simulation...")
    time.sleep(2)
    
    # Run simulation for several ticks
    for tick in range(1, 6):
        print(f"\n⏱️  Running tick {tick}...")
        time.sleep(1)
        
        # Run simulation tick
        state = run_simulation_tick(state, delta_time=5.0)
        
        # Print updated state
        print_state_summary(state, tick)
        
        # Check if truck was dispatched
        truck = state.vehicles[0]
        if truck.status == "en_route" and tick == 1:
            print("\n" + "="*70)
            print("✅ SUCCESS! TRUCK DISPATCHED AUTONOMOUSLY!")
            print("="*70)
            print(f"\n🎯 The system detected {len([b for b in state.bins if b.fill_level > 85])} critical bins")
            print(f"🚛 Truck {truck.id} was automatically dispatched")
            print(f"📍 Route: {' → '.join(truck.route)}")
            print(f"🎯 Target bins: {truck.target_bins}")
            print("\n💡 This is the 'wow moment' - the system prevents failure before it occurs!")
        
        time.sleep(2)
    
    print("\n" + "="*70)
    print("✅ DEMO COMPLETE")
    print("="*70)
    print("\nKey Takeaways:")
    print("  1. System detected 3+ critical bins (>85% full)")
    print("  2. Automatically triggered VRP optimization")
    print("  3. Dispatched idle truck with optimal route")
    print("  4. Route prioritizes critical bins and ends at disposal")
    print("  5. All autonomous - no human intervention needed!")
    print("\n🎉 This is Stage 3 of the demo - System Intervention!\n")


if __name__ == "__main__":
    try:
        run_demo()
    except KeyboardInterrupt:
        print("\n\n⏹️  Demo stopped by user.\n")
