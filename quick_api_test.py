"""快速API测试"""
import requests
r = requests.get("http://127.0.0.1:5000/api/status")
print(r.json())
