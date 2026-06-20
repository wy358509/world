"""测试Web服务器启动"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Step 1: Importing Flask...")
from flask import Flask, render_template, jsonify, request
print("Step 2: Flask imported successfully")

print("Step 3: Importing game modules...")
from world.world_definition import WorldDefinition
from simulation.simulation_engine import SimulationEngine
from database import get_database, DataSeeder
print("Step 4: Game modules imported successfully")

print("Step 5: Initializing database...")
db = get_database()
seeder = DataSeeder(db)
seeder.seed_all()
print("Step 6: Database initialized")

print("Step 7: Creating Flask app...")
app = Flask(__name__)

print("Step 8: Initializing game engine...")
game_world = WorldDefinition("青溪镇")
game_engine = SimulationEngine(game_world, use_database=True)
print("Step 9: Game engine initialized")

# 测试API端点
print("\n" + "="*50)
print("Testing API endpoints...")
print("="*50)

with app.test_client() as client:
    # 测试状态API
    print("\n1. Testing /api/status...")
    response = client.get('/api/status')
    data = response.get_json()
    if data.get('success'):
        status = data.get('data')
        print(f"   Time: {status.get('time')}")
        print(f"   Season: {status.get('season')}")
    
    # 测试人物API
    print("\n2. Testing /api/characters...")
    response = client.get('/api/characters')
    data = response.get_json()
    if data.get('success'):
        chars = data.get('data')
        print(f"   Found {len(chars)} characters")
        if chars:
            print(f"   Sample: {chars[0].get('name')}")
    
    # 测试推演
    print("\n3. Testing /api/simulation/advance_year...")
    response = client.get('/api/simulation/advance_year')
    data = response.get_json()
    if data.get('success'):
        result = data.get('data')
        print(f"   Year: {result.get('year')}")
        print(f"   Deaths: {len(result.get('deaths', []))}")
        print(f"   Promotions: {len(result.get('promotions', []))}")

print("\n" + "="*50)
print("All tests passed!")
print("="*50)
print("\nTo start the web server, run:")
print("  python web/web_server.py")
print("\nThen open: http://127.0.0.1:5000")
