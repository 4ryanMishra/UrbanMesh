"""
Test event activation to debug the issue
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_event_activation():
    print("Testing Event Activation")
    print("=" * 60)
    
    # Get initial state
    print("\n1. Getting initial state...")
    response = requests.get(f"{BASE_URL}/api/state")
    if response.status_code == 200:
        state = response.json()
        print(f"   ✓ Active events before: {len(state.get('active_events', {}))}")
        print(f"   ✓ Active events: {list(state.get('active_events', {}).keys())}")
    else:
        print(f"   ✗ Failed: {response.status_code}")
        return
    
    # Activate a concert event
    print("\n2. Activating CONCERT event at Market...")
    response = requests.post(
        f"{BASE_URL}/api/events/activate",
        json={
            "preset": "CONCERT",
            "target_nodes": ["NODE_MKT"]
        }
    )
    if response.status_code == 200:
        result = response.json()
        print(f"   ✓ Event activated: {result['event_id']}")
        print(f"   ✓ Event type: {result['event']['event_type']}")
    else:
        print(f"   ✗ Failed: {response.status_code}")
        print(f"   ✗ Response: {response.text}")
        return
    
    # Wait a moment
    print("\n3. Waiting 2 seconds...")
    time.sleep(2)
    
    # Check state again
    print("\n4. Checking state after activation...")
    response = requests.get(f"{BASE_URL}/api/state")
    if response.status_code == 200:
        state = response.json()
        active_events = state.get('active_events', {})
        print(f"   ✓ Active events after: {len(active_events)}")
        print(f"   ✓ Active events: {list(active_events.keys())}")
        
        if len(active_events) > 0:
            for event_id, event in active_events.items():
                print(f"\n   Event {event_id[:8]}:")
                print(f"     - Type: {event.get('event_type')}")
                print(f"     - Primary nodes: {event.get('primary_nodes')}")
                print(f"     - Active: {event.get('active')}")
                print(f"     - Elapsed: {event.get('elapsed_minutes')} min")
        else:
            print("   ✗ NO ACTIVE EVENTS FOUND!")
    else:
        print(f"   ✗ Failed: {response.status_code}")
        return
    
    # Check active events endpoint
    print("\n5. Checking /api/events/active endpoint...")
    response = requests.get(f"{BASE_URL}/api/events/active")
    if response.status_code == 200:
        events = response.json()
        print(f"   ✓ Active events from endpoint: {len(events)}")
        for event in events:
            print(f"     - {event.get('event_type')} at {event.get('primary_nodes')}")
    else:
        print(f"   ✗ Failed: {response.status_code}")
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("=" * 60)

if __name__ == "__main__":
    test_event_activation()
