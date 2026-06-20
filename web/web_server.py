"""
Web服务器 - 提供REST API接口供前端调用
使用Flask框架，内嵌本地Web服务器
"""
from flask import Flask, render_template, jsonify, request
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

app = Flask(__name__)

# 全局游戏实例（延迟初始化）
_game_world = None
_game_engine = None

def get_game_engine():
    """获取或初始化游戏引擎"""
    global _game_world, _game_engine
    
    if _game_engine is None:
        print("Initializing game engine...")
        
        # 确保数据库已初始化
        from database import get_database, DataSeeder
        db = get_database()
        seeder = DataSeeder(db)
        seeder.seed_all()
        
        # 初始化三层架构
        from world.world_definition import WorldDefinition
        from simulation.simulation_engine import SimulationEngine
        
        _game_world = WorldDefinition("青溪镇")
        _game_engine = SimulationEngine(_game_world, use_database=True)
        
        # 加载游戏状态
        state = _game_engine.load_game_state()
        if state:
            _game_engine.apply_game_state(state)
        
        print(f"Game engine initialized! Time: {_game_engine.game_time.format_time_long()}")
    
    return _game_engine

def get_game_world():
    """获取游戏世界"""
    engine = get_game_engine()
    return engine.world

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/api/status')
def api_status():
    """获取游戏状态"""
    engine = get_game_engine()
    return jsonify({
        'success': True,
        'data': {
            'time': engine.game_time.format_time_long(),
            'year': engine.game_time.year,
            'month': engine.game_time.month,
            'day': engine.game_time.day,
            'hour': engine.game_time.hour,
            'season': engine.game_time.get_season(),
            'weather': engine.game_time.weather,
            'time_period': engine.game_time.get_time_period()
        }
    })

@app.route('/api/world/overview')
def api_world_overview():
    """获取世界概览"""
    world = get_game_world()
    
    locations = []
    for loc_id, loc in world.get_all_locations().items():
        char_count = len(world.get_characters_at_location(loc_id))
        locations.append({
            'id': loc_id,
            'name': loc.name,
            'type': loc.location_type,
            'description': loc.description,
            'character_count': char_count
        })
    
    characters = []
    for char in world.get_all_characters():
        faction = world.get_faction(char.faction)
        location = world.get_location(char.location)
        characters.append({
            'id': char.id,
            'name': char.name,
            'age': char.age,
            'gender': char.gender,
            'cultivation': char.cultivation_level,
            'cultivation_progress': char.cultivation_progress,
            'spirit_root': char.spirit_root,
            'faction': faction.name if faction else '无',
            'location': location.name if location else '未知',
            'location_id': char.location,
            'occupation': char.occupation,
            'personality': char.personality,
            'status': char.status,
            'profession_level': char.profession_level,
            'profession_experience': char.profession_experience,
            'profession_level_name': char.get_profession_level_name(),
            'money': char.to_dict().get('money', 0)
        })
    
    factions = []
    for faction in world.get_all_factions():
        char_count = len(world.get_characters_by_faction(faction.id))
        factions.append({
            'id': faction.id,
            'name': faction.name,
            'type': faction.faction_type,
            'description': faction.description,
            'character_count': char_count
        })
    
    return jsonify({
        'success': True,
        'data': {
            'world_name': world.name,
            'locations': locations,
            'characters': characters,
            'factions': factions,
            'stats': {
                'location_count': len(locations),
                'character_count': len(characters),
                'faction_count': len(factions)
            }
        }
    })

@app.route('/api/characters')
def api_characters():
    """获取人物列表"""
    world = get_game_world()
    
    characters = []
    for char in world.get_all_characters():
        faction = world.get_faction(char.faction)
        location = world.get_location(char.location)
        characters.append({
            'id': char.id,
            'name': char.name,
            'age': char.age,
            'gender': char.gender,
            'cultivation': char.cultivation_level,
            'cultivation_progress': char.cultivation_progress,
            'spirit_root': char.spirit_root,
            'faction': faction.name if faction else '无',
            'location': location.name if location else '未知',
            'occupation': char.occupation,
            'personality': char.personality,
            'status': char.status,
            'profession_level': char.profession_level,
            'profession_level_name': char.get_profession_level_name(),
            'money': char.to_dict().get('money', 0),
            'lifespan': char.lifespan,
            'breakthrough_items': char.breakthrough_items
        })
    return jsonify({'success': True, 'data': characters})

@app.route('/api/characters/<character_id>')
def api_character_detail(character_id):
    """获取人物详情"""
    world = get_game_world()
    char = world.get_character(character_id)
    if not char:
        return jsonify({'success': False, 'error': '人物不存在'}), 404
    
    faction = world.get_faction(char.faction)
    location = world.get_location(char.location)
    
    return jsonify({
        'success': True,
        'data': {
            'id': char.id,
            'name': char.name,
            'age': char.age,
            'gender': char.gender,
            'cultivation': char.cultivation_level,
            'cultivation_progress': char.cultivation_progress,
            'spirit_root': char.spirit_root,
            'faction': faction.name if faction else '无',
            'location': location.name if location else '未知',
            'location_id': char.location,
            'occupation': char.occupation,
            'personality': char.personality,
            'personality_moral': char.personality_moral,
            'personality_order': char.personality_order,
            'status': char.status,
            'description': char.description,
            'profession_level': char.profession_level,
            'profession_level_name': char.get_profession_level_name(),
            'profession_experience': char.profession_experience,
            'money': char.to_dict().get('money', 0),
            'lifespan': char.lifespan,
            'lifespan_extended': char.lifespan_extended,
            'breakthrough_items': char.breakthrough_items,
            'relationships': char.relationships
        }
    })

@app.route('/api/inventory/<character_id>')
def api_inventory(character_id):
    """获取人物背包"""
    from database import InventoryRepository, get_database
    
    inventory_repo = InventoryRepository(get_database())
    items = inventory_repo.get_by_character(character_id)
    
    return jsonify({'success': True, 'data': items})

@app.route('/api/shops')
def api_shops():
    """获取商店列表"""
    from database import ShopRepository, get_database
    
    shop_repo = ShopRepository(get_database())
    shops = shop_repo.get_all()
    
    return jsonify({'success': True, 'data': shops})

@app.route('/api/pills')
def api_pills():
    """获取丹药列表"""
    from database import PillRepository, get_database
    
    pill_repo = PillRepository(get_database())
    pills = pill_repo.get_all()
    
    return jsonify({'success': True, 'data': pills})

@app.route('/api/time/advance', methods=['POST'])
def api_time_advance():
    """推进时间"""
    engine = get_game_engine()
    data = request.get_json() or {}
    hours = data.get('hours', 1)
    
    engine.advance_time(hours)
    engine.save_game_state('omniscient')
    
    return jsonify({
        'success': True,
        'data': {
            'time': engine.game_time.format_time_long(),
            'year': engine.game_time.year,
            'month': engine.game_time.month,
            'day': engine.game_time.day,
            'hour': engine.game_time.hour,
            'season': engine.game_time.get_season()
        }
    })

@app.route('/api/time/set', methods=['POST'])
def api_time_set():
    """设置时间"""
    engine = get_game_engine()
    data = request.get_json()
    year = data.get('year')
    month = data.get('month')
    day = data.get('day')
    hour = data.get('hour', 8)
    
    if all([year, month, day]):
        engine.set_time(year, month, day, hour)
        engine.save_game_state('omniscient')
        return jsonify({
            'success': True,
            'data': {
                'time': engine.game_time.format_time_long()
            }
        })
    return jsonify({'success': False, 'error': '参数不完整'}), 400

@app.route('/api/simulation/advance_year')
def api_simulate_year():
    """自动推演一年"""
    engine = get_game_engine()
    result = engine.auto_advance_year()
    engine.save_game_state('omniscient')
    
    return jsonify({
        'success': True,
        'data': result
    })

@app.route('/api/events/current')
def api_events_current():
    """获取当前时刻的事件"""
    engine = get_game_engine()
    events = engine.generate_events_at_current_time()
    
    event_list = []
    for event in events:
        event_list.append({
            'id': event.id,
            'category': event.category,
            'title': event.title,
            'description': event.description,
            'importance': event.importance,
            'game_time': event.game_time.format_time_long()
        })
    
    return jsonify({'success': True, 'data': event_list})

@app.route('/api/professions')
def api_professions():
    """获取职业列表"""
    world = get_game_world()
    professions = world.get_all_professions()
    
    prof_list = []
    for pid, prof in professions.items():
        chars = world.get_characters_by_profession(pid)
        prof_list.append({
            'id': prof.id,
            'name': prof.name,
            'category': prof.category,
            'description': prof.description,
            'work_hours': f"{prof.work_hours_start}:00 - {prof.work_hours_end}:00",
            'monthly_income': f"{prof.monthly_income_min}-{prof.monthly_income_max}灵石",
            'character_count': len(chars),
            'characters': [{'id': c.id, 'name': c.name} for c in chars]
        })
    
    return jsonify({'success': True, 'data': prof_list})

@app.route('/api/locations')
def api_locations():
    """获取地点列表"""
    world = get_game_world()
    locations = []
    for loc_id, loc in world.get_all_locations().items():
        chars = world.get_characters_at_location(loc_id)
        locations.append({
            'id': loc_id,
            'name': loc.name,
            'type': loc.location_type,
            'description': loc.description,
            'character_count': len(chars),
            'characters': [{'id': c.id, 'name': c.name, 'cultivation': c.cultivation_level} for c in chars]
        })
    
    return jsonify({'success': True, 'data': locations})

def run_server(host='127.0.0.1', port=5000, debug=False):
    """运行Web服务器"""
    print(f"\n{'='*60}")
    print(f"   🏮 青溪镇仙侠世界模拟器 - Web版 🏮")
    print(f"{'='*60}")
    print(f"\n启动Web服务器: http://{host}:{port}")
    print("按 Ctrl+C 停止服务器\n")
    app.run(host=host, port=port, debug=debug)

if __name__ == '__main__':
    run_server(debug=True)
