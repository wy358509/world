"""逐步测试seed_all的各个方法"""
import sys
sys.path.insert(0, '.')

print("1. Importing database and DataSeeder...")
from database import get_database, DataSeeder
print("2. Imported successfully")

print("3. Creating DataSeeder...")
seeder = DataSeeder()
print("4. DataSeeder created")

# 逐步执行
methods = [
    ('seed_locations', '播种地点'),
    ('seed_factions', '播种势力'),
    ('seed_characters', '播种人物'),
    ('seed_minerals', '播种矿物'),
    ('seed_spells', '播种法术'),
    ('seed_items', '播种物品'),
    ('seed_professions', '播种职业'),
    ('seed_pills', '播种丹药'),
    ('seed_shops', '播种商店'),
    ('seed_tasks', '播种任务'),
    ('seed_event_templates', '播种事件模板'),
    ('seed_game_state', '播种游戏状态'),
]

for method_name, desc in methods:
    print(f"\n5. {desc} ({method_name})...")
    try:
        getattr(seeder, method_name)()
        print(f"   {desc}完成!")
    except Exception as e:
        print(f"   {desc}错误: {e}")

print("\n6. All methods tested!")
