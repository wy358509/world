"""
仓库模块 - Repository
提供各实体的数据库操作类
"""
import json
import sqlite3
from typing import Dict, List, Optional, Any
from database.database import Database, get_database


class CharacterRepository:
    """
    角色数据仓库
    处理角色数据的数据库CRUD操作
    """

    def __init__(self, db: Database = None):
        """
        初始化角色仓库

        Args:
            db: 数据库实例
        """
        self.db = db or get_database()

    def create(self, character_data: Dict[str, Any]) -> bool:
        """
        创建角色

        Args:
            character_data: 角色数据字典

        Returns:
            bool: 是否成功
        """
        # 处理relationships字段
        if 'relationships' in character_data and isinstance(character_data['relationships'], dict):
            character_data['relationships'] = json.dumps(character_data['relationships'])

        # 处理age字段
        age = character_data.get('age', 0)
        if isinstance(age, str):
            character_data['age_display'] = age
            character_data['age'] = 0
        else:
            character_data['age_display'] = str(age)

        return self.db.insert("characters", character_data)

    def get(self, character_id: str) -> Optional[Dict[str, Any]]:
        """
        获取角色

        Args:
            character_id: 角色ID

        Returns:
            Optional[Dict[str, Any]]: 角色数据或None
        """
        row = self.db.fetch_one("SELECT * FROM characters WHERE id = ?", (character_id,))
        if row:
            data = self.db.row_to_dict(row)
            # 解析relationships
            if 'relationships' in data and data['relationships']:
                try:
                    data['relationships'] = json.loads(data['relationships'])
                except:
                    data['relationships'] = {}
            return data
        return None

    def get_all(self) -> List[Dict[str, Any]]:
        """
        获取所有角色

        Returns:
            List[Dict[str, Any]]: 角色列表
        """
        rows = self.db.fetch_all("SELECT * FROM characters ORDER BY id")
        result = []
        for row in rows:
            data = self.db.row_to_dict(row)
            if 'relationships' in data and data['relationships']:
                try:
                    data['relationships'] = json.loads(data['relationships'])
                except:
                    data['relationships'] = {}
            result.append(data)
        return result

    def get_by_location(self, location_id: str) -> List[Dict[str, Any]]:
        """
        获取某地点的角色

        Args:
            location_id: 地点ID

        Returns:
            List[Dict[str, Any]]: 角色列表
        """
        rows = self.db.fetch_all("SELECT * FROM characters WHERE location = ?", (location_id,))
        result = []
        for row in rows:
            data = self.db.row_to_dict(row)
            if 'relationships' in data and data['relationships']:
                try:
                    data['relationships'] = json.loads(data['relationships'])
                except:
                    data['relationships'] = {}
            result.append(data)
        return result

    def get_by_faction(self, faction_id: str) -> List[Dict[str, Any]]:
        """
        获取某势力的角色

        Args:
            faction_id: 势力ID

        Returns:
            List[Dict[str, Any]]: 角色列表
        """
        rows = self.db.fetch_all("SELECT * FROM characters WHERE faction = ?", (faction_id,))
        result = []
        for row in rows:
            data = self.db.row_to_dict(row)
            if 'relationships' in data and data['relationships']:
                try:
                    data['relationships'] = json.loads(data['relationships'])
                except:
                    data['relationships'] = {}
            result.append(data)
        return result

    def update(self, character_id: str, character_data: Dict[str, Any]) -> bool:
        """
        更新角色

        Args:
            character_id: 角色ID
            character_data: 更新的数据

        Returns:
            bool: 是否成功
        """
        # 处理relationships字段
        if 'relationships' in character_data and isinstance(character_data['relationships'], dict):
            character_data['relationships'] = json.dumps(character_data['relationships'])

        return self.db.update("characters", character_data, "id = ?", (character_id,))

    def increment_age_all(self) -> bool:
        """
        所有角色年龄+1（年度更新）

        Returns:
            bool: 是否成功
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE characters
                    SET age = age + 1,
                        age_display = CAST(age + 1 AS TEXT),
                        updated_at = strftime('%s', 'now')
                    WHERE age_display != '不详' AND CAST(age_display AS INTEGER) > 0
                """)
            return True
        except Exception as e:
            print(f"Increment age error: {e}")
            return False

    def delete(self, character_id: str) -> bool:
        """
        删除角色

        Args:
            character_id: 角色ID

        Returns:
            bool: 是否成功
        """
        return self.db.delete("characters", "id = ?", (character_id,))


class LocationRepository:
    """
    地点数据仓库
    """

    def __init__(self, db: Database = None):
        self.db = db or get_database()

    def create(self, location_data: Dict[str, Any]) -> bool:
        """创建地点"""
        return self.db.insert("locations", location_data)

    def get(self, location_id: str) -> Optional[Dict[str, Any]]:
        """获取地点"""
        row = self.db.fetch_one("SELECT * FROM locations WHERE id = ?", (location_id,))
        return self.db.row_to_dict(row) if row else None

    def get_all(self) -> List[Dict[str, Any]]:
        """获取所有地点"""
        rows = self.db.fetch_all("SELECT * FROM locations ORDER BY importance DESC, id")
        return [self.db.row_to_dict(row) for row in rows]

    def update(self, location_id: str, location_data: Dict[str, Any]) -> bool:
        """更新地点"""
        return self.db.update("locations", location_data, "id = ?", (location_id,))


class FactionRepository:
    """
    势力数据仓库
    """

    def __init__(self, db: Database = None):
        self.db = db or get_database()

    def create(self, faction_data: Dict[str, Any]) -> bool:
        """创建势力"""
        return self.db.insert("factions", faction_data)

    def get(self, faction_id: str) -> Optional[Dict[str, Any]]:
        """获取势力"""
        row = self.db.fetch_one("SELECT * FROM factions WHERE id = ?", (faction_id,))
        return self.db.row_to_dict(row) if row else None

    def get_all(self) -> List[Dict[str, Any]]:
        """获取所有势力"""
        rows = self.db.fetch_all("SELECT * FROM factions ORDER BY influence DESC, id")
        return [self.db.row_to_dict(row) for row in rows]

    def update(self, faction_id: str, faction_data: Dict[str, Any]) -> bool:
        """更新势力"""
        return self.db.update("factions", faction_data, "id = ?", (faction_id,))


class EventRepository:
    """
    事件数据仓库
    """

    def __init__(self, db: Database = None):
        self.db = db or get_database()

    def create(self, event_data: Dict[str, Any]) -> bool:
        """
        创建事件

        Args:
            event_data: 事件数据字典

        Returns:
            bool: 是否成功
        """
        # 处理character_ids和event_tags字段
        if 'character_ids' in event_data and isinstance(event_data['character_ids'], list):
            event_data['character_ids'] = json.dumps(event_data['character_ids'])
        if 'event_tags' in event_data and isinstance(event_data['event_tags'], list):
            event_data['event_tags'] = json.dumps(event_data['event_tags'])

        return self.db.insert("events", event_data)

    def get(self, event_id: str) -> Optional[Dict[str, Any]]:
        """获取事件"""
        row = self.db.fetch_one("SELECT * FROM events WHERE id = ?", (event_id,))
        if row:
            data = self.db.row_to_dict(row)
            if 'character_ids' in data and data['character_ids']:
                try:
                    data['character_ids'] = json.loads(data['character_ids'])
                except:
                    data['character_ids'] = []
            if 'event_tags' in data and data['event_tags']:
                try:
                    data['event_tags'] = json.loads(data['event_tags'])
                except:
                    data['event_tags'] = []
            return data
        return None

    def get_by_time(self, year: int, month: int = None, day: int = None, hour: int = None) -> List[Dict[str, Any]]:
        """
        按时间获取事件

        Args:
            year: 年份
            month: 月份（可选）
            day: 日期（可选）
            hour: 时辰（可选）

        Returns:
            List[Dict[str, Any]]: 事件列表
        """
        sql = "SELECT * FROM events WHERE event_year = ?"
        params = [year]

        if month is not None:
            sql += " AND event_month = ?"
            params.append(month)
        if day is not None:
            sql += " AND event_day = ?"
            params.append(day)
        if hour is not None:
            sql += " AND event_hour = ?"
            params.append(hour)

        sql += " ORDER BY event_month, event_day, event_hour"

        rows = self.db.fetch_all(sql, tuple(params))
        result = []
        for row in rows:
            data = self.db.row_to_dict(row)
            if 'character_ids' in data and data['character_ids']:
                try:
                    data['character_ids'] = json.loads(data['character_ids'])
                except:
                    data['character_ids'] = []
            if 'event_tags' in data and data['event_tags']:
                try:
                    data['event_tags'] = json.loads(data['event_tags'])
                except:
                    data['event_tags'] = []
            result.append(data)
        return result

    def get_all(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """获取所有事件（限制数量）"""
        rows = self.db.fetch_all(f"SELECT * FROM events ORDER BY event_year DESC, event_month DESC, event_day DESC LIMIT {limit}")
        result = []
        for row in rows:
            data = self.db.row_to_dict(row)
            if 'character_ids' in data and data['character_ids']:
                try:
                    data['character_ids'] = json.loads(data['character_ids'])
                except:
                    data['character_ids'] = []
            if 'event_tags' in data and data['event_tags']:
                try:
                    data['event_tags'] = json.loads(data['event_tags'])
                except:
                    data['event_tags'] = []
            result.append(data)
        return result

    def get_year_count(self, year: int) -> int:
        """获取某年事件数量"""
        row = self.db.fetch_one("SELECT COUNT(*) as cnt FROM events WHERE event_year = ?", (year,))
        return row['cnt'] if row else 0


class GameStateRepository:
    """
    游戏状态数据仓库
    """

    def __init__(self, db: Database = None):
        self.db = db or get_database()

    def save_time(self, year: int, month: int, day: int, hour: int) -> bool:
        """
        保存时间状态

        Args:
            year: 年份
            month: 月份
            day: 日期
            hour: 时辰

        Returns:
            bool: 是否成功
        """
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO game_state (id, current_year, current_month, current_day, current_hour, updated_at)
                VALUES (1, ?, ?, ?, ?, strftime('%s', 'now'))
            """, (year, month, day, hour))
        return True

    def get_time(self) -> Optional[Dict[str, int]]:
        """
        获取时间状态

        Returns:
            Optional[Dict[str, int]]: 时间状态或None
        """
        row = self.db.fetch_one("SELECT * FROM game_state WHERE id = 1")
        if row:
            return {
                'year': row['current_year'],
                'month': row['current_month'],
                'day': row['current_day'],
                'hour': row['current_hour']
            }
        return None

    def save_perspective(self, perspective_type: str, perspective_target_id: str = None) -> bool:
        """
        保存视角状态

        Args:
            perspective_type: 视角类型
            perspective_target_id: 视角目标ID

        Returns:
            bool: 是否成功
        """
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO game_state (id, perspective_type, perspective_target_id, updated_at)
                VALUES (1, ?, ?, strftime('%s', 'now'))
            """, (perspective_type, perspective_target_id))
        return True

    def get_perspective(self) -> Optional[Dict[str, str]]:
        """获取视角状态"""
        row = self.db.fetch_one("SELECT perspective_type, perspective_target_id FROM game_state WHERE id = 1")
        if row:
            return {
                'type': row['perspective_type'],
                'target_id': row['perspective_target_id']
            }
        return None


class EventTemplateRepository:
    """
    事件模板数据仓库
    """

    def __init__(self, db: Database = None):
        self.db = db or get_database()

    def create(self, template_data: Dict[str, Any]) -> bool:
        """创建事件模板"""
        if 'possible_locations' in template_data and isinstance(template_data['possible_locations'], list):
            template_data['possible_locations'] = json.dumps(template_data['possible_locations'])
        if 'possible_characters' in template_data and isinstance(template_data['possible_characters'], list):
            template_data['possible_characters'] = json.dumps(template_data['possible_characters'])
        if 'event_tags' in template_data and isinstance(template_data['event_tags'], list):
            template_data['event_tags'] = json.dumps(template_data['event_tags'])

        return self.db.insert("event_templates", template_data)

    def get(self, template_id: str) -> Optional[Dict[str, Any]]:
        """获取事件模板"""
        row = self.db.fetch_one("SELECT * FROM event_templates WHERE id = ?", (template_id,))
        if row:
            return self._parse_template(self.db.row_to_dict(row))
        return None

    def get_all(self) -> List[Dict[str, Any]]:
        """获取所有事件模板"""
        rows = self.db.fetch_all("SELECT * FROM event_templates ORDER BY category, id")
        return [self._parse_template(self.db.row_to_dict(row)) for row in rows]

    def get_by_trigger_type(self, trigger_type: str) -> List[Dict[str, Any]]:
        """按触发类型获取模板"""
        rows = self.db.fetch_all("SELECT * FROM event_templates WHERE trigger_type = ?", (trigger_type,))
        return [self._parse_template(self.db.row_to_dict(row)) for row in rows]

    def _parse_template(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """解析模板数据"""
        if 'possible_locations' in data and data['possible_locations']:
            try:
                data['possible_locations'] = json.loads(data['possible_locations'])
            except:
                data['possible_locations'] = []
        if 'possible_characters' in data and data['possible_characters']:
            try:
                data['possible_characters'] = json.loads(data['possible_characters'])
            except:
                data['possible_characters'] = []
        if 'event_tags' in data and data['event_tags']:
            try:
                data['event_tags'] = json.loads(data['event_tags'])
            except:
                data['event_tags'] = []
        return data


class DataSeeder:
    """
    数据播种器
    用于初始化数据库的默认数据
    """

    def __init__(self, db: Database = None):
        self.db = db or get_database()
        self.character_repo = CharacterRepository(self.db)
        self.location_repo = LocationRepository(self.db)
        self.faction_repo = FactionRepository(self.db)
        self.event_template_repo = EventTemplateRepository(self.db)

    def seed_all(self):
        """播种所有默认数据"""
        self.seed_locations()
        self.seed_factions()
        self.seed_characters()
        self.seed_event_templates()
        self.seed_game_state()

    def seed_locations(self):
        """播种地点数据"""
        locations = [
            {"id": "town_center", "name": "镇中心广场", "location_type": "公共区域", "description": "青溪镇的核心广场，青石板铺就的开阔地带。", "capacity": 100, "importance": 5},
            {"id": "market", "name": "青云集市", "location_type": "商业区", "description": "镇上最热闹的商业区，商贩云集。", "capacity": 200, "importance": 5},
            {"id": "inn", "name": "清风客栈", "location_type": "住宿", "description": "镇上最好的客栈，环境清幽。", "capacity": 50, "importance": 4},
            {"id": "guild", "name": "修仙者公会", "location_type": "组织", "description": "修士们接任务、交换情报的地方。", "capacity": 80, "importance": 5},
            {"id": "temple", "name": "青云观", "location_type": "宗教", "description": "供奉青云仙尊的道观，香火鼎盛。", "capacity": 60, "importance": 4},
            {"id": "alchemist", "name": "百草堂", "location_type": "商业", "description": "镇上唯一的丹药店，出售各种丹药。", "capacity": 30, "importance": 4},
            {"id": "blacksmith", "name": "铁剑坊", "location_type": "商业", "description": "著名的法器锻造铺。", "capacity": 20, "importance": 3},
            {"id": "training_ground", "name": "演武场", "location_type": "训练", "description": "修士切磋武艺的地方。", "capacity": 100, "importance": 4},
            {"id": "mine", "name": "灵石矿洞", "location_type": "资源", "description": "重要的灵石来源。", "capacity": 50, "importance": 4},
            {"id": "spirit_garden", "name": "灵花园", "location_type": "特殊", "description": "种植灵草灵药的园子。", "capacity": 30, "importance": 3},
            {"id": "river", "name": "青溪河", "location_type": "自然", "description": "穿镇而过的灵河。", "capacity": 50, "importance": 3},
            {"id": "slum", "name": "棚户区", "location_type": "居住", "description": "简陋的居住区，租金低廉。", "capacity": 200, "importance": 2},
            {"id": "gate", "name": "镇门", "location_type": "地标", "description": "进入青溪镇的主要入口。", "capacity": 20, "importance": 3},
            {"id": "clinic", "name": "济世堂", "location_type": "医疗", "description": "为民看病的医馆。", "capacity": 20, "importance": 3},
            {"id": "library", "name": "藏经阁", "location_type": "文化", "description": "存放功法和典籍的地方。", "capacity": 30, "importance": 3},
        ]

        for loc in locations:
            self.location_repo.create(loc)

    def seed_factions(self):
        """播种势力数据"""
        factions = [
            {"id": "qingxuan", "name": "青玄宗", "faction_type": "宗门", "leader": "玄清真人", "description": "千里内最大的修仙宗门，以剑法闻名。", "influence": 10},
            {"id": "shen_jia", "name": "沈家商队", "faction_type": "商队", "leader": "沈万财", "description": "镇上最大的商业势力，控制着大部分贸易。", "influence": 7},
            {"id": "sanxiu", "name": "散修联盟", "faction_type": "联盟", "leader": "赵铁刀", "description": "散修互助组织，为散落各地的修士提供支持。", "influence": 5},
            {"id": "yinghuo", "name": "萤火阁", "faction_type": "神秘", "leader": "不详", "description": "神秘的情报组织，来历不明。", "influence": 6},
        ]

        for fac in factions:
            self.faction_repo.create(fac)

    def seed_characters(self):
        """播种角色数据"""
        from world.world_definition import WorldRules
        rules = WorldRules()
        
        characters = [
            {"id": "xuanyuan_qing", "name": "轩辕清", "age": 18, "gender": "女", "cultivation_level": "炼气期", "cultivation_layer": 7, "faction": "qingxuan", "location": "training_ground", "description": "青玄宗外门弟子，天资聪颖，容貌清丽。", "personality": "勤奋刻苦，有些倔强", "occupation": "青玄宗外门弟子", "relationships": {"lin_chen": "同门师兄", "zhang_danfeng": "师父"}, "status": "修炼中", "spirit_root": "单灵根", "personality_moral": "善良", "personality_order": "秩序"},
            {"id": "lin_chen", "name": "林辰", "age": 22, "gender": "男", "cultivation_level": "筑基期", "cultivation_layer": 1, "faction": "qingxuan", "location": "guild", "description": "青玄宗外门弟子，相貌英俊，性格温和。", "personality": "沉稳内敛，乐于助人", "occupation": "青玄宗外门弟子", "relationships": {"xuanyuan_qing": "同门师妹", "zhang_danfeng": "师父"}, "status": "接取任务", "spirit_root": "双灵根", "personality_moral": "善良", "personality_order": "中立"},
            {"id": "zhang_danfeng", "name": "张丹峰", "age": 120, "gender": "男", "cultivation_level": "金丹期", "cultivation_layer": 3, "faction": "qingxuan", "location": "guild", "description": "青玄宗外门执事，面容清癯，留有长须。", "personality": "威严但公正", "occupation": "青玄宗外门执事", "relationships": {"xuanyuan_qing": "弟子", "lin_chen": "弟子"}, "status": "处理事务", "spirit_root": "单灵根", "personality_moral": "善良", "personality_order": "秩序"},
            {"id": "shen_wancai", "name": "沈万财", "age": 45, "gender": "男", "cultivation_level": "筑基期", "cultivation_layer": 5, "faction": "shen_jia", "location": "inn", "description": "沈家商队掌柜，身材微胖，面带和善的笑容。", "personality": "精明圆滑，善于交际", "occupation": "商人", "relationships": {"shen_yun": "女儿"}, "status": "会客中", "spirit_root": "三灵根", "personality_moral": "中立", "personality_order": "秩序"},
            {"id": "shen_yun", "name": "沈云", "age": 16, "gender": "女", "cultivation_level": "炼气期", "cultivation_layer": 3, "faction": "shen_jia", "location": "market", "description": "沈万财的女儿，活泼可爱，喜欢逛街。", "personality": "天真烂漫，好奇心强", "occupation": "商人之女", "relationships": {"shen_wancai": "父亲", "xuanyuan_qing": "朋友"}, "status": "逛街中", "spirit_root": "三灵根", "personality_moral": "善良", "personality_order": "中立"},
            {"id": "zhao_tiedao", "name": "赵铁刀", "age": 50, "gender": "男", "cultivation_level": "筑基期", "cultivation_layer": 9, "faction": "sanxiu", "location": "training_ground", "description": "散修联盟首领，身材魁梧，满脸络腮胡。", "personality": "豪爽仗义，不拘小节", "occupation": "散修", "relationships": {}, "status": "修炼中", "spirit_root": "双灵根", "personality_moral": "善良", "personality_order": "混乱"},
            {"id": "sun_baicao", "name": "孙百草", "age": 200, "gender": "男", "cultivation_level": "金丹期", "cultivation_layer": 1, "faction": "qingxuan", "location": "alchemist", "description": "百草堂店主，须发皆白，但精神矍铄。", "personality": "温和慈祥，有些固执", "occupation": "丹师", "relationships": {}, "status": "炼丹中", "spirit_root": "双灵根", "personality_moral": "善良", "personality_order": "中立"},
            {"id": "li_tiezhu", "name": "李铁柱", "age": 35, "gender": "男", "cultivation_level": "凡人", "cultivation_layer": 0, "faction": "", "location": "blacksmith", "description": "铁剑坊的铁匠，皮肤黝黑，手臂上肌肉虬结。", "personality": "憨厚老实，勤劳肯干", "occupation": "铁匠", "relationships": {}, "status": "工作中", "spirit_root": "五灵根", "personality_moral": "善良", "personality_order": "秩序"},
            {"id": "wu_jianguo", "name": "吴建国", "age": 40, "gender": "男", "cultivation_level": "凡人", "cultivation_layer": 0, "faction": "", "location": "gate", "description": "镇门守卫，身材高大，面容严肃。", "personality": "尽职尽责，不苟言笑", "occupation": "守卫", "relationships": {}, "status": "值守中", "spirit_root": "五灵根", "personality_moral": "中立", "personality_order": "秩序"},
            {"id": "ying_huo", "name": "萤火", "age": 0, "age_display": "不详", "gender": "女", "cultivation_level": "筑基期", "cultivation_layer": 7, "faction": "yinghuo", "location": "market", "description": "萤火阁成员，容貌艳丽，眼神深邃。", "personality": "神秘莫测，心思缜密", "occupation": "情报人员", "relationships": {}, "status": "收集情报", "spirit_root": "双灵根", "personality_moral": "邪恶", "personality_order": "中立"},
            {"id": "chen_lao", "name": "陈老", "age": 60, "gender": "男", "cultivation_level": "凡人", "cultivation_layer": 0, "faction": "", "location": "river", "description": "镇上的老渔民，满脸皱纹，慈祥可亲。", "personality": "和蔼可亲，喜欢讲故事", "occupation": "渔民", "relationships": {}, "status": "劳作中", "spirit_root": "五灵根", "personality_moral": "善良", "personality_order": "中立"},
        ]

        # 为每个角色计算寿命
        for char in characters:
            cultivation_full = f"{char['cultivation_level']}{char['cultivation_layer']}层" if char['cultivation_layer'] > 0 else char['cultivation_level']
            lifespan = rules.calculate_base_lifespan(cultivation_full)
            char['lifespan'] = lifespan
            char['lifespan_extended'] = False

        for char in characters:
            self.character_repo.create(char)

    def seed_event_templates(self):
        """播种事件模板数据"""
        templates = [
            {"id": "yearly_cultivation_check", "category": "修炼突破", "title": "年度修为突破检查", "description_template": "每年年底，所有修士会进行修为突破检查。", "trigger_type": "MANDATORY", "trigger_probability": 1.0, "importance": 5, "event_tags": "['修炼相关']"},
            {"id": "spring_start", "category": "季节变化", "title": "春季来临", "description_template": "春风拂面，万物复苏，青溪镇迎来新的季节。", "trigger_type": "MANDATORY", "trigger_probability": 1.0, "importance": 3, "event_tags": "['日常活动']"},
            {"id": "summer_start", "category": "季节变化", "title": "夏季来临", "description_template": "夏日炎炎，青溪河畔凉风习习。", "trigger_type": "MANDATORY", "trigger_probability": 1.0, "importance": 3, "event_tags": "['日常活动']"},
            {"id": "autumn_start", "category": "季节变化", "title": "秋季来临", "description_template": "秋风送爽，灵米丰收的季节。", "trigger_type": "MANDATORY", "trigger_probability": 1.0, "importance": 3, "event_tags": "['日常活动']"},
            {"id": "winter_start", "category": "季节变化", "title": "冬季来临", "description_template": "寒风凛冽，修士们纷纷闭关修炼。", "trigger_type": "MANDATORY", "trigger_probability": 1.0, "importance": 3, "event_tags": "['修炼相关']"},
            {"id": "daily_chat", "category": "日常活动", "title": "镇民闲聊", "description_template": "镇中心广场上，几位镇民正悠闲地聊天。", "trigger_type": "RANDOM", "trigger_probability": 0.4, "possible_locations": "['town_center']", "importance": 1, "event_tags": "['日常活动', '社交互动']"},
            {"id": "market_bustle", "category": "日常活动", "title": "集市繁忙", "description_template": "青云集市上，商贩的吆喝声此起彼伏。", "trigger_type": "RANDOM", "trigger_probability": 0.35, "possible_locations": "['market']", "importance": 1, "event_tags": "['日常活动', '商业交易']"},
            {"id": "children_play", "category": "日常活动", "title": "孩童嬉戏", "description_template": "巷子里传来孩子们嬉戏的笑声。", "trigger_type": "RANDOM", "trigger_probability": 0.3, "importance": 1, "event_tags": "['日常活动']"},
            {"id": "cultivation_spar", "category": "修炼相关", "title": "修士切磋", "description_template": "演武场上，{character_name}正在与另一名修士切磋比试。", "trigger_type": "RANDOM", "trigger_probability": 0.25, "possible_locations": "['training_ground']", "possible_characters": "['xuanyuan_qing', 'lin_chen', 'zhao_tiedao']", "importance": 2, "event_tags": "['修炼相关', '冲突事件']"},
            {"id": "meditation", "category": "修炼相关", "title": "静心打坐", "description_template": "青云观内，{character_name}正在静心打坐修炼。", "trigger_type": "RANDOM", "trigger_probability": 0.2, "possible_locations": "['temple']", "possible_characters": "['xuanyuan_qing', 'lin_chen']", "importance": 2, "event_tags": "['修炼相关']"},
            {"id": "spirit_garden_collect", "category": "修炼相关", "title": "采集灵气", "description_template": "灵花园中，一名散修正在采集晨露灵气。", "trigger_type": "RANDOM", "trigger_probability": 0.15, "possible_locations": "['spirit_garden']", "importance": 2, "event_tags": "['修炼相关']"},
            {"id": "spirit_stone_trade", "category": "商业交易", "title": "灵石交易", "description_template": "一名商人在修仙者公会进行灵石交易。", "trigger_type": "RANDOM", "trigger_probability": 0.2, "possible_locations": "['guild']", "importance": 2, "event_tags": "['商业交易', '自利事件']"},
            {"id": "buy_pills", "category": "商业交易", "title": "购买丹药", "description_template": "百草堂内，{character_name}正在挑选丹药。", "trigger_type": "RANDOM", "trigger_probability": 0.15, "possible_locations": "['alchemist']", "possible_characters": "['xuanyuan_qing', 'lin_chen', 'zhao_tiedao']", "importance": 2, "event_tags": "['商业交易', '修炼相关']"},
            {"id": "custom_weapon", "category": "商业交易", "title": "定制法器", "description_template": "铁剑坊中，顾客正在与李铁柱商议定制法器。", "trigger_type": "RANDOM", "trigger_probability": 0.1, "possible_locations": "['blacksmith']", "importance": 2, "event_tags": "['商业交易', '自利事件']"},
            {"id": "friends_meet", "category": "社交互动", "title": "朋友相聚", "description_template": "清风客栈里，{character_name}与几位朋友正在相聚闲聊。", "trigger_type": "RANDOM", "trigger_probability": 0.25, "possible_locations": "['inn']", "importance": 2, "event_tags": "['社交互动', '善行事件']"},
            {"id": "guild_discussion", "category": "社交互动", "title": "交流心得", "description_template": "修仙者公会中，修士们正在交流修炼心得。", "trigger_type": "RANDOM", "trigger_probability": 0.2, "possible_locations": "['guild']", "importance": 2, "event_tags": "['社交互动', '修炼相关']"},
            {"id": "river_wash", "category": "社交互动", "title": "河边洗衣", "description_template": "青溪河边，几位妇人有说有笑地洗着衣物。", "trigger_type": "RANDOM", "trigger_probability": 0.15, "possible_locations": "['river']", "importance": 1, "event_tags": "['日常活动', '社交互动']"},
            {"id": "spirit_beast_appear", "category": "突发事件", "title": "灵兽出现", "description_template": "灵石矿洞附近出现了一只低阶灵兽，引起修士们的注意。", "trigger_type": "RANDOM", "trigger_probability": 0.05, "possible_locations": "['mine']", "importance": 4, "event_tags": "['突发事件', '意外事件']"},
            {"id": "treasure_found", "category": "突发事件", "title": "发现宝物", "description_template": "有人在青溪河边发现了一块蕴含灵气的玉石。", "trigger_type": "RANDOM", "trigger_probability": 0.03, "possible_locations": "['river', 'spirit_garden']", "importance": 4, "event_tags": "['突发事件', '意外事件', '善行事件']"},
            {"id": "faction_conflict", "category": "突发事件", "title": "势力冲突", "description_template": "青玄宗与散修联盟在修仙者公会发生了争执。", "trigger_type": "RANDOM", "trigger_probability": 0.02, "possible_locations": "['guild']", "importance": 5, "event_tags": "['突发事件', '冲突事件', '权谋事件']"},
            {"id": "traveler_arrive", "category": "突发事件", "title": "外来修士", "description_template": "一位外来修士来到青溪镇，引起了众人的好奇。", "trigger_type": "RANDOM", "trigger_probability": 0.08, "possible_locations": "['gate', 'inn']", "importance": 3, "event_tags": "['突发事件', '意外事件']"},
            {"id": "price_fluctuation", "category": "经济事件", "title": "物价波动", "description_template": "青云集市的灵米价格今日有所波动。", "trigger_type": "RANDOM", "trigger_probability": 0.1, "possible_locations": "['market']", "importance": 2, "event_tags": "['经济事件', '自利事件']"},
            {"id": "merchant_deal", "category": "经济事件", "title": "商人交易", "description_template": "沈家商队与外来商人达成了一笔大交易。", "trigger_type": "RANDOM", "trigger_probability": 0.05, "possible_locations": "['inn', 'market']", "possible_characters": "['shen_wancai']", "importance": 3, "event_tags": "['经济事件', '商业交易', '自利事件']"},
        ]

        for tmpl in templates:
            self.event_template_repo.create(tmpl)

    def seed_game_state(self):
        """播种游戏状态"""
        state_repo = GameStateRepository(self.db)
        state_repo.save_time(328, 1, 1, 8)
        state_repo.save_perspective("omniscient", None)