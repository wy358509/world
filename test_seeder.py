"""测试DataSeeder的各个seed方法"""
import sys
sys.path.insert(0, '.')

print("1. Importing database and DataSeeder...")
from database import get_database, DataSeeder
print("2. Imported successfully")

print("3. Creating DataSeeder...")
seeder = DataSeeder()
print("4. DataSeeder created")

print("5. Testing seed_locations...")
try:
    seeder.seed_locations()
    print("   seed_locations() OK")
except Exception as e:
    print(f"   seed_locations() ERROR: {e}")

print("6. Testing seed_factions...")
try:
    seeder.seed_factions()
    print("   seed_factions() OK")
except Exception as e:
    print(f"   seed_factions() ERROR: {e}")

print("7. Testing seed_characters...")
try:
    seeder.seed_characters()
    print("   seed_characters() OK")
except Exception as e:
    print(f"   seed_characters() ERROR: {e}")

print("8. Testing seed_professions...")
try:
    seeder.seed_professions()
    print("   seed_professions() OK")
except Exception as e:
    print(f"   seed_professions() ERROR: {e}")

print("9. Testing seed_pills...")
try:
    seeder.seed_pills()
    print("   seed_pills() OK")
except Exception as e:
    print(f"   seed_pills() ERROR: {e}")

print("10. Testing seed_shops...")
try:
    seeder.seed_shops()
    print("   seed_shops() OK")
except Exception as e:
    print(f"   seed_shops() ERROR: {e}")

print("11. All seed methods tested!")
