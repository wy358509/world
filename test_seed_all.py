"""测试完整的seed_all方法"""
import sys
sys.path.insert(0, '.')

print("1. Importing database and DataSeeder...")
from database import get_database, DataSeeder
print("2. Imported successfully")

print("3. Creating DataSeeder...")
seeder = DataSeeder()
print("4. DataSeeder created")

print("5. Running seed_all()...")
seeder.seed_all()
print("6. seed_all() completed!")

print("\n7. Verifying data...")
db = get_database()
tables = ['characters', 'locations', 'factions', 'professions', 'pills', 'shops', 'items', 'minerals', 'spells']
for table in tables:
    try:
        rows = db.fetch_all(f"SELECT COUNT(*) as cnt FROM {table}")
        count = rows[0]['cnt'] if rows else 0
        print(f"   {table}: {count} rows")
    except Exception as e:
        print(f"   {table}: ERROR - {e}")

print("\n8. All done!")
