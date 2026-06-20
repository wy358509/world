"""测试SimulationEngine的初始化"""
import sys
sys.path.insert(0, '.')

print("1. Importing WorldDefinition...")
from world.world_definition import WorldDefinition
print("2. WorldDefinition imported")

print("3. Creating WorldDefinition instance...")
world = WorldDefinition("青溪镇")
print(f"   Characters: {len(world.get_all_characters())}")

print("4. Importing SimulationEngine...")
from simulation.simulation_engine import SimulationEngine
print("5. SimulationEngine imported")

print("6. Creating SimulationEngine instance...")
try:
    engine = SimulationEngine(world, use_database=True)
    print("7. SimulationEngine created successfully!")
    print(f"   Time: {engine.game_time.format_time_long()}")
except Exception as e:
    print(f"7. SimulationEngine creation ERROR: {e}")
    import traceback
    traceback.print_exc()

print("8. Test complete!")
