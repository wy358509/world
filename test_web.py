"""
测试Web服务器的脚本
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入Flask应用
from web.web_server import app, game_engine

# 使用测试客户端
with app.test_client() as client:
    print("=" * 50)
    print("测试青溪镇Web API")
    print("=" * 50)
    
    # 测试1: 获取游戏状态
    print("\n[1] 测试 /api/status")
    response = client.get('/api/status')
    data = response.get_json()
    print(f"状态: {data.get('success')}")
    if data.get('success'):
        status = data.get('data')
        print(f"时间: {status.get('time')}")
        print(f"季节: {status.get('season')}")
    
    # 测试2: 获取世界概览
    print("\n[2] 测试 /api/world/overview")
    response = client.get('/api/world/overview')
    data = response.get_json()
    print(f"状态: {data.get('success')}")
    if data.get('success'):
        overview = data.get('data')
        print(f"世界名: {overview.get('world_name')}")
        print(f"地点数: {overview.get('stats').get('location_count')}")
        print(f"人物数: {overview.get('stats').get('character_count')}")
    
    # 测试3: 获取人物列表
    print("\n[3] 测试 /api/characters")
    response = client.get('/api/characters')
    data = response.get_json()
    print(f"状态: {data.get('success')}")
    if data.get('success'):
        chars = data.get('data')
        print(f"人物总数: {len(chars)}")
        if chars:
            char = chars[0]
            print(f"第一个: {char.get('name')} - {char.get('cultivation')}")
    
    # 测试4: 获取职业列表
    print("\n[4] 测试 /api/professions")
    response = client.get('/api/professions')
    data = response.get_json()
    print(f"状态: {data.get('success')}")
    if data.get('success'):
        profs = data.get('data')
        print(f"职业总数: {len(profs)}")
        for prof in profs[:3]:
            print(f"  - {prof.get('name')} ({prof.get('category')})")
    
    # 测试5: 获取商店列表
    print("\n[5] 测试 /api/shops")
    response = client.get('/api/shops')
    data = response.get_json()
    print(f"状态: {data.get('success')}")
    if data.get('success'):
        shops = data.get('data')
        print(f"商店总数: {len(shops)}")
        for shop in shops:
            print(f"  - {shop.get('name')} ({shop.get('shop_type')})")
    
    # 测试6: 获取丹药列表
    print("\n[6] 测试 /api/pills")
    response = client.get('/api/pills')
    data = response.get_json()
    print(f"状态: {data.get('success')}")
    if data.get('success'):
        pills = data.get('data')
        print(f"丹药总数: {len(pills)}")
        for pill in pills[:3]:
            print(f"  - {pill.get('name')} ({pill.get('pill_type')})")
    
    # 测试7: 获取当前事件
    print("\n[7] 测试 /api/events/current")
    response = client.get('/api/events/current')
    data = response.get_json()
    print(f"状态: {data.get('success')}")
    if data.get('success'):
        events = data.get('data')
        print(f"事件数: {len(events)}")
    
    print("\n" + "=" * 50)
    print("所有API测试完成！")
    print("=" * 50)
    
    # 启动服务器提示
    print("\n要启动Web服务器，请运行:")
    print("  python web/web_server.py")
    print("或双击: 启动Web版.bat")
    print("\n然后在浏览器中打开: http://127.0.0.1:5000")
