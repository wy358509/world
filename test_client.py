"""使用Flask测试客户端测试API"""
import sys
sys.path.insert(0, '.')

print("Testing Flask API with test client...")

# 先初始化游戏引擎
print("Initializing game engine...")
from web.web_server import get_game_engine
engine = get_game_engine()
print(f"Game engine initialized! Time: {engine.game_time.format_time_long()}")

from web.web_server import app

with app.test_client() as client:
    # Test status API
    print("\n1. Testing /api/status...")
    response = client.get('/api/status')
    data = response.get_json()
    print(f"   Status: {response.status_code}")
    if data:
        print(f"   Success: {data.get('success')}")
        print(f"   Time: {data.get('data', {}).get('time')}")
    
    # Test characters API
    print("\n2. Testing /api/characters...")
    response = client.get('/api/characters')
    data = response.get_json()
    print(f"   Status: {response.status_code}")
    if data:
        print(f"   Success: {data.get('success')}")
        chars = data.get('data', [])
        print(f"   Character count: {len(chars)}")
        if chars:
            print(f"   Sample: {chars[0].get('name')}")
    
    # Test advance time API
    print("\n3. Testing /api/time/advance...")
    response = client.post('/api/time/advance', json={'hours': 24})
    data = response.get_json()
    print(f"   Status: {response.status_code}")
    if data:
        print(f"   Success: {data.get('success')}")
        print(f"   New time: {data.get('data', {}).get('time')}")

print("\nAll tests completed!")
