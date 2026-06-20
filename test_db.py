"""快速数据库测试"""
import sys
sys.path.insert(0, '.')

print("1. Importing database...")
from database import get_database
print("2. Database imported")

print("3. Getting database instance...")
db = get_database()
print("4. Got database instance")

print("5. Checking tables...")
tables = db.fetch_all("SELECT name FROM sqlite_master WHERE type='table'")
print(f"   Tables: {[t['name'] for t in tables]}")

print("6. Checking characters...")
rows = db.fetch_all("SELECT COUNT(*) as cnt FROM characters")
print(f"   Character count: {rows[0]['cnt'] if rows else 0}")

print("7. Database test complete!")
