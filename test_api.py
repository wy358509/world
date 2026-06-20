"""测试Web API"""
import requests

BASE_URL = "http://127.0.0.1:5000"

print("="*60)
print("Test Qingxi Town Web API")
print("="*60)

# Test 1: Get game status
print("\n[1] Get game status...")
try:
    response = requests.get(f"{BASE_URL}/api/status")
    data = response.json()
    if data.get('success'):
        status = data.get('data')
        print("   [OK] Success")
        print(f"   Time: {status.get('time')}")
        print(f"   Season: {status.get('season')}")
    else:
        print(f"   [FAIL] Error: {data.get('error')}")
except Exception as e:
    print(f"   [ERROR] {e}")

# Test 2: Get world overview
print("\n[2] Get world overview...")
try:
    response = requests.get(f"{BASE_URL}/api/world/overview")
    data = response.json()
    if data.get('success'):
        overview = data.get('data')
        print("   [OK] Success")
        print(f"   World: {overview.get('world_name')}")
        print(f"   Locations: {overview.get('stats').get('location_count')}")
        print(f"   Characters: {overview.get('stats').get('character_count')}")
    else:
        print(f"   [FAIL] Error: {data.get('error')}")
except Exception as e:
    print(f"   [ERROR] {e}")

# Test 3: Get characters
print("\n[3] Get characters...")
try:
    response = requests.get(f"{BASE_URL}/api/characters")
    data = response.json()
    if data.get('success'):
        chars = data.get('data')
        print("   [OK] Success")
        print(f"   Total: {len(chars)} characters")
        if chars:
            char = chars[0]
            print(f"   Sample: {char.get('name')} - {char.get('cultivation')}")
    else:
        print(f"   [FAIL] Error: {data.get('error')}")
except Exception as e:
    print(f"   [ERROR] {e}")

# Test 4: Get professions
print("\n[4] Get professions...")
try:
    response = requests.get(f"{BASE_URL}/api/professions")
    data = response.json()
    if data.get('success'):
        profs = data.get('data')
        print("   [OK] Success")
        print(f"   Total: {len(profs)} professions")
        for prof in profs[:3]:
            print(f"   - {prof.get('name')} ({prof.get('category')})")
    else:
        print(f"   [FAIL] Error: {data.get('error')}")
except Exception as e:
    print(f"   [ERROR] {e}")

# Test 5: Get locations
print("\n[5] Get locations...")
try:
    response = requests.get(f"{BASE_URL}/api/locations")
    data = response.json()
    if data.get('success'):
        locs = data.get('data')
        print("   [OK] Success")
        print(f"   Total: {len(locs)} locations")
        for loc in locs[:3]:
            print(f"   - {loc.get('name')} ({loc.get('type')})")
    else:
        print(f"   [FAIL] Error: {data.get('error')}")
except Exception as e:
    print(f"   [ERROR] {e}")

# Test 6: Get shops
print("\n[6] Get shops...")
try:
    response = requests.get(f"{BASE_URL}/api/shops")
    data = response.json()
    if data.get('success'):
        shops = data.get('data')
        print("   [OK] Success")
        print(f"   Total: {len(shops)} shops")
        for shop in shops:
            print(f"   - {shop.get('name')} ({shop.get('shop_type')})")
    else:
        print(f"   [FAIL] Error: {data.get('error')}")
except Exception as e:
    print(f"   [ERROR] {e}")

# Test 7: Advance time
print("\n[7] Test time advance...")
try:
    response = requests.post(f"{BASE_URL}/api/time/advance", json={'hours': 24})
    data = response.json()
    if data.get('success'):
        print("   [OK] Success")
        print(f"   New time: {data.get('data').get('time')}")
    else:
        print(f"   [FAIL] Error: {data.get('error')}")
except Exception as e:
    print(f"   [ERROR] {e}")

print("\n" + "="*60)
print("All tests completed!")
print("="*60)
print("\nOpen in browser: http://127.0.0.1:5000")
print("View the graphical interface of Qingxi Town")
