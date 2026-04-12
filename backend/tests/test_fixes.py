"""
Test script to verify:
1. Vehicles (bikes/cars) loop continuously
2. Event activation works and persists
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_vehicle_looping():
    print("\n" + "=" * 70)
    print("TEST 1: Vehicle Continuous Looping")
    print("=" * 70)
    
    # Get initial state
    response = requests.get(f"{BASE_URL}/api/state")
    state = response.json()
    
    # Find a bike
    bike = None
    for v in state['vehicles']:
        if v['type'] == 'bike':
            bike = v
            break
    
    if not bike:
        print("❌ No bike found!")
        return False
    
    print(f"\n✓ Found bike: {bike['id']}")
    print(f"  Status: {bike['status']}")
    print(f"  Route length: {len(bike['route'])}")
    print(f"  Current segment: {bike['current_segment_index']}")
    print(f"  Progress: {bike['progress']:.2f}")
    
    # Wait for 10 seconds and check again
    print("\n⏳ Waiting 10 seconds for vehicle to move...")
    time.sleep(10)
    
    response = requests.get(f"{BASE_URL}/api/state")
    state = response.json()
    
    # Find the same bike
    bike_after = None
    for v in state['vehicles']:
        if v['id'] == bike['id']:
            bike_after = v
            break
    
    print(f"\n✓ After 10 seconds:")
    print(f"  Status: {bike_after['status']}")
    print(f"  Current segment: {bike_after['current_segment_index']}")
    print(f"  Progress: {bike_after['progress']:.2f}")
    
    # Check if bike is still moving (status should be en_route)
    if bike_after['status'] == 'en_route':
        print("\n✅ SUCCESS: Bike is still moving (en_route)")
        return True
    else:
        print(f"\n❌ FAIL: Bike stopped! Status: {bike_after['status']}")
        return False


def test_event_activation():
    print("\n" + "=" * 70)
    print("TEST 2: Event Activation and Persistence")
    print("=" * 70)
    
    # Activate a concert event
    print("\n1. Activating CONCERT event at Market...")
    response = requests.post(
        f"{BASE_URL}/api/events/activate",
        json={
            "preset": "CONCERT",
            "target_nodes": ["NODE_MKT"]
        }
    )
    
    if response.status_code != 200:
        print(f"❌ Failed to activate event: {response.status_code}")
        print(f"   Response: {response.text}")
        return False
    
    result = response.json()
    event_id = result['event_id']
    print(f"✓ Event activated: {event_id}")
    
    # Check active events immediately
    print("\n2. Checking active events immediately...")
    response = requests.get(f"{BASE_URL}/api/events/active")
    active_events = response.json()
    print(f"✓ Active events count: {len(active_events)}")
    
    if len(active_events) == 0:
        print("❌ FAIL: No active events found immediately after activation!")
        return False
    
    # Check if event is in the state
    print("\n3. Checking if event is in city state...")
    response = requests.get(f"{BASE_URL}/api/state")
    state = response.json()
    active_events_in_state = state.get('active_events', {})
    print(f"✓ Active events in state: {len(active_events_in_state)}")
    
    if len(active_events_in_state) == 0:
        print("❌ FAIL: Event not in city state!")
        return False
    
    # Wait 5 seconds and check if event persists
    print("\n4. Waiting 5 seconds to check persistence...")
    time.sleep(5)
    
    response = requests.get(f"{BASE_URL}/api/state")
    state = response.json()
    active_events_after = state.get('active_events', {})
    print(f"✓ Active events after 5 seconds: {len(active_events_after)}")
    
    if len(active_events_after) == 0:
        print("❌ FAIL: Event disappeared after 5 seconds!")
        return False
    
    # Check if the specific event is still there
    if event_id in active_events_after:
        print(f"✓ Event {event_id} still active")
        event = active_events_after[event_id]
        print(f"  Elapsed time: {event.get('elapsed_minutes', 0):.2f} minutes")
        print("\n✅ SUCCESS: Event persists across simulation ticks!")
        return True
    else:
        print(f"❌ FAIL: Event {event_id} not found in active events!")
        return False


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("TESTING CRITICAL FIXES")
    print("=" * 70)
    
    # Test 1: Vehicle looping
    vehicle_test_passed = test_vehicle_looping()
    
    # Test 2: Event activation
    event_test_passed = test_event_activation()
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Vehicle Looping: {'✅ PASS' if vehicle_test_passed else '❌ FAIL'}")
    print(f"Event Activation: {'✅ PASS' if event_test_passed else '❌ FAIL'}")
    print("=" * 70)
    
    if vehicle_test_passed and event_test_passed:
        print("\n🎉 ALL TESTS PASSED!")
    else:
        print("\n❌ SOME TESTS FAILED")
