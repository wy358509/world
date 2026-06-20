"""测试WorldDefinition的导入和初始化"""
import sys
sys.path.insert(0, '.')

print("1. Importing WorldDefinition...")
from world.world_definition import WorldDefinition
print("2. WorldDefinition imported")

print("3. Creating WorldDefinition instance...")
try:
    world = WorldDefinition("青溪镇")
    print("4. WorldDefinition created successfully")
    print(f"   Characters: {len(world.get_all_characters())}")
    print(f"   Locations: {len(world.get_all_locations())}")
except Exception as e:
    print(f"4. WorldDefinition creation ERROR: {e}")
    import traceback
    traceback.print_exc()

print("5. Test complete!")
