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
        if 'trigger_conditions' in template_data and isinstance(template_data['trigger_conditions'], list):
            template_data['trigger_conditions'] = json.dumps(template_data['trigger_conditions'])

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
        if 'trigger_conditions' in data and data['trigger_conditions']:
            try:
                data['trigger_conditions'] = json.loads(data['trigger_conditions'])
            except:
                data['trigger_conditions'] = []
        return data


class MineralRepository:
    """
    矿物数据仓库
    处理矿物数据的数据库CRUD操作
    """

    def __init__(self, db: Database = None):
        """
        初始化矿物仓库
        
        Args:
            db: 数据库实例
        """
        self.db = db or get_database()

    def create(self, mineral_data: Dict[str, Any]) -> bool:
        """
        创建矿物
        
        Args:
            mineral_data: 矿物数据字典
            
        Returns:
            bool: 是否成功
        """
        return self.db.insert("minerals", mineral_data)

    def get(self, mineral_id: str) -> Optional[Dict[str, Any]]:
        """
        获取矿物
        
        Args:
            mineral_id: 矿物ID
            
        Returns:
            Optional[Dict]: 矿物数据字典
        """
        row = self.db.fetch_one("SELECT * FROM minerals WHERE id = ?", (mineral_id,))
        if row:
            return self.db.row_to_dict(row)
        return None

    def get_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        通过名称获取矿物
        
        Args:
            name: 矿物名称
            
        Returns:
            Optional[Dict]: 矿物数据字典
        """
        row = self.db.fetch_one("SELECT * FROM minerals WHERE name = ?", (name,))
        if row:
            return self.db.row_to_dict(row)
        return None

    def get_all(self) -> List[Dict[str, Any]]:
        """
        获取所有矿物
        
        Returns:
            List[Dict]: 矿物数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM minerals ORDER BY mineral_type, rarity, name")
        return [self.db.row_to_dict(row) for row in rows]

    def get_by_type(self, mineral_type: str) -> List[Dict[str, Any]]:
        """
        按类型获取矿物
        
        Args:
            mineral_type: 矿物类型（普通矿物/灵矿）
            
        Returns:
            List[Dict]: 矿物数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM minerals WHERE mineral_type = ? ORDER BY rarity, name", (mineral_type,))
        return [self.db.row_to_dict(row) for row in rows]

    def get_by_element(self, element: str) -> List[Dict[str, Any]]:
        """
        按元素属性获取矿物
        
        Args:
            element: 元素属性
            
        Returns:
            List[Dict]: 矿物数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM minerals WHERE element = ? ORDER BY rarity, name", (element,))
        return [self.db.row_to_dict(row) for row in rows]

    def get_by_rarity(self, rarity: int) -> List[Dict[str, Any]]:
        """
        按稀有度获取矿物
        
        Args:
            rarity: 稀有度等级
            
        Returns:
            List[Dict]: 矿物数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM minerals WHERE rarity = ? ORDER BY name", (rarity,))
        return [self.db.row_to_dict(row) for row in rows]

    def update(self, mineral_id: str, mineral_data: Dict[str, Any]) -> bool:
        """
        更新矿物
        
        Args:
            mineral_id: 矿物ID
            mineral_data: 矿物数据字典
            
        Returns:
            bool: 是否成功
        """
        return self.db.update("minerals", mineral_data, "id = ?", (mineral_id,))

    def delete(self, mineral_id: str) -> bool:
        """
        删除矿物
        
        Args:
            mineral_id: 矿物ID
            
        Returns:
            bool: 是否成功
        """
        return self.db.delete("minerals", "id = ?", (mineral_id,))

    def count(self) -> int:
        """
        获取矿物总数
        
        Returns:
            int: 矿物数量
        """
        row = self.db.fetch_one("SELECT COUNT(*) as count FROM minerals")
        return row['count'] if row else 0


class SpellRepository:
    """
    仙法数据仓库
    处理仙法数据的数据库CRUD操作
    """

    def __init__(self, db: Database = None):
        """
        初始化仙法仓库
        
        Args:
            db: 数据库实例
        """
        self.db = db or get_database()

    def create(self, spell_data: Dict[str, Any]) -> bool:
        """
        创建仙法
        
        Args:
            spell_data: 仙法数据字典
            
        Returns:
            bool: 是否成功
        """
        return self.db.insert("spells", spell_data)

    def get(self, spell_id: str) -> Optional[Dict[str, Any]]:
        """
        获取仙法
        
        Args:
            spell_id: 仙法ID
            
        Returns:
            Optional[Dict]: 仙法数据字典
        """
        row = self.db.fetch_one("SELECT * FROM spells WHERE id = ?", (spell_id,))
        if row:
            return self.db.row_to_dict(row)
        return None

    def get_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        通过名称获取仙法
        
        Args:
            name: 仙法名称
            
        Returns:
            Optional[Dict]: 仙法数据字典
        """
        row = self.db.fetch_one("SELECT * FROM spells WHERE name = ?", (name,))
        if row:
            return self.db.row_to_dict(row)
        return None

    def get_all(self) -> List[Dict[str, Any]]:
        """
        获取所有仙法
        
        Returns:
            List[Dict]: 仙法数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM spells ORDER BY spell_type, level, name")
        return [self.db.row_to_dict(row) for row in rows]

    def get_by_type(self, spell_type: str) -> List[Dict[str, Any]]:
        """
        按类型获取仙法
        
        Args:
            spell_type: 仙法类型（攻击类/防御类/辅助类/特殊能力类/团队协作类）
            
        Returns:
            List[Dict]: 仙法数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM spells WHERE spell_type = ? ORDER BY level, name", (spell_type,))
        return [self.db.row_to_dict(row) for row in rows]

    def get_by_element(self, element: str) -> List[Dict[str, Any]]:
        """
        按元素属性获取仙法
        
        Args:
            element: 元素属性
            
        Returns:
            List[Dict]: 仙法数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM spells WHERE element = ? ORDER BY level, name", (element,))
        return [self.db.row_to_dict(row) for row in rows]

    def get_by_level(self, level: int) -> List[Dict[str, Any]]:
        """
        按等级获取仙法
        
        Args:
            level: 仙法等级
            
        Returns:
            List[Dict]: 仙法数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM spells WHERE level = ? ORDER BY name", (level,))
        return [self.db.row_to_dict(row) for row in rows]

    def update(self, spell_id: str, spell_data: Dict[str, Any]) -> bool:
        """
        更新仙法
        
        Args:
            spell_id: 仙法ID
            spell_data: 仙法数据字典
            
        Returns:
            bool: 是否成功
        """
        return self.db.update("spells", spell_data, "id = ?", (spell_id,))

    def delete(self, spell_id: str) -> bool:
        """
        删除仙法
        
        Args:
            spell_id: 仙法ID
            
        Returns:
            bool: 是否成功
        """
        return self.db.delete("spells", "id = ?", (spell_id,))

    def count(self) -> int:
        """
        获取仙法总数
        
        Returns:
            int: 仙法数量
        """
        row = self.db.fetch_one("SELECT COUNT(*) as count FROM spells")
        return row['count'] if row else 0


class ItemRepository:
    """
    物品数据仓库
    处理物品数据的数据库CRUD操作
    """

    def __init__(self, db: Database = None):
        """
        初始化物品仓库
        
        Args:
            db: 数据库实例
        """
        self.db = db or get_database()

    def create(self, item_data: Dict[str, Any]) -> bool:
        """
        创建物品
        
        Args:
            item_data: 物品数据字典
            
        Returns:
            bool: 是否成功
        """
        return self.db.insert("items", item_data)

    def get(self, item_id: str) -> Optional[Dict[str, Any]]:
        """
        获取物品
        
        Args:
            item_id: 物品ID
            
        Returns:
            Optional[Dict]: 物品数据字典
        """
        row = self.db.fetch_one("SELECT * FROM items WHERE id = ?", (item_id,))
        if row:
            return self.db.row_to_dict(row)
        return None

    def get_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        通过名称获取物品
        
        Args:
            name: 物品名称
            
        Returns:
            Optional[Dict]: 物品数据字典
        """
        row = self.db.fetch_one("SELECT * FROM items WHERE name = ?", (name,))
        if row:
            return self.db.row_to_dict(row)
        return None

    def get_all(self) -> List[Dict[str, Any]]:
        """
        获取所有物品
        
        Returns:
            List[Dict]: 物品数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM items ORDER BY item_type, tier, rarity, name")
        return [self.db.row_to_dict(row) for row in rows]

    def get_by_type(self, item_type: str) -> List[Dict[str, Any]]:
        """
        按类型获取物品
        
        Args:
            item_type: 物品类型（服饰类/饮食类/居所类/出行类/其他类）
            
        Returns:
            List[Dict]: 物品数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM items WHERE item_type = ? ORDER BY tier, rarity, name", (item_type,))
        return [self.db.row_to_dict(row) for row in rows]

    def get_by_tier(self, tier: str) -> List[Dict[str, Any]]:
        """
        按品阶获取物品
        
        Args:
            tier: 品阶（练气期/筑基期）
            
        Returns:
            List[Dict]: 物品数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM items WHERE tier = ? ORDER BY item_type, rarity, name", (tier,))
        return [self.db.row_to_dict(row) for row in rows]

    def get_by_rarity(self, rarity: int) -> List[Dict[str, Any]]:
        """
        按稀有度获取物品
        
        Args:
            rarity: 稀有度等级
            
        Returns:
            List[Dict]: 物品数据列表
        """
        rows = self.db.fetch_all("SELECT * FROM items WHERE rarity = ? ORDER BY name", (rarity,))
        return [self.db.row_to_dict(row) for row in rows]

    def update(self, item_id: str, item_data: Dict[str, Any]) -> bool:
        """
        更新物品
        
        Args:
            item_id: 物品ID
            item_data: 物品数据字典
            
        Returns:
            bool: 是否成功
        """
        return self.db.update("items", item_data, "id = ?", (item_id,))

    def delete(self, item_id: str) -> bool:
        """
        删除物品
        
        Args:
            item_id: 物品ID
            
        Returns:
            bool: 是否成功
        """
        return self.db.delete("items", "id = ?", (item_id,))

    def count(self) -> int:
        """
        获取物品总数
        
        Returns:
            int: 物品数量
        """
        row = self.db.fetch_one("SELECT COUNT(*) as count FROM items")
        return row['count'] if row else 0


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
        self.mineral_repo = MineralRepository(self.db)
        self.spell_repo = SpellRepository(self.db)
        self.item_repo = ItemRepository(self.db)

    def seed_all(self):
        """播种所有默认数据"""
        self.seed_locations()
        self.seed_factions()
        self.seed_characters()
        self.seed_minerals()
        self.seed_spells()
        self.seed_items()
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

    def seed_minerals(self):
        """播种矿物数据"""
        minerals = [
            # 普通矿物（21种）
            {"id": "qing_iron", "name": "青铁", "mineral_type": "普通矿物", "element": "金", "rarity": 1, "description": "坚硬如铁，适合制作低级法器。", "usage": "制作低级法器", "base_price": 5},
            {"id": "chi_copper", "name": "赤铜", "mineral_type": "普通矿物", "element": "火", "rarity": 1, "description": "导热性好，适合制作火属性法宝。", "usage": "制作火属性法宝", "base_price": 8},
            {"id": "white_jade_stone", "name": "白玉石", "mineral_type": "普通矿物", "element": "无", "rarity": 1, "description": "质地温润，常用于雕刻护身符。", "usage": "雕刻护身符", "base_price": 10},
            {"id": "black_obsidian", "name": "黑曜石", "mineral_type": "普通矿物", "element": "阴", "rarity": 1, "description": "蕴含微弱阴气，适合制作冥器。", "usage": "制作冥器", "base_price": 12},
            {"id": "mica_stone", "name": "云母石", "mineral_type": "普通矿物", "element": "风", "rarity": 1, "description": "轻盈透明，适合制作飞行法器。", "usage": "制作飞行法器", "base_price": 15},
            {"id": "purple_crystal_stone", "name": "紫晶石", "mineral_type": "普通矿物", "element": "灵", "rarity": 1, "description": "蕴含微弱灵气，可炼制低级丹药。", "usage": "炼制低级丹药", "base_price": 20},
            {"id": "cold_iron", "name": "寒铁", "mineral_type": "普通矿物", "element": "冰", "rarity": 1, "description": "冰冷刺骨，适合制作冰属性法宝。", "usage": "制作冰属性法宝", "base_price": 18},
            {"id": "chi_iron_ore", "name": "赤铁矿", "mineral_type": "普通矿物", "element": "火", "rarity": 1, "description": "蕴含火属性气息，适合炼制火系符箓。", "usage": "炼制火系符箓", "base_price": 10},
            {"id": "qing_lapis", "name": "青金石", "mineral_type": "普通矿物", "element": "无", "rarity": 1, "description": "色泽艳丽，常用于装饰法器。", "usage": "装饰法器", "base_price": 8},
            {"id": "yellow_copper_ore", "name": "黄铜矿", "mineral_type": "普通矿物", "element": "金", "rarity": 1, "description": "质地柔软，适合制作低级护甲。", "usage": "制作低级护甲", "base_price": 6},
            {"id": "bi_jade_stone", "name": "碧玉石", "mineral_type": "普通矿物", "element": "木", "rarity": 1, "description": "蕴含微弱木属性灵气，可炼制疗伤丹药。", "usage": "炼制疗伤丹药", "base_price": 15},
            {"id": "xuan_iron", "name": "玄铁", "mineral_type": "普通矿物", "element": "金", "rarity": 2, "description": "坚硬沉重，适合制作重型武器。", "usage": "制作重型武器", "base_price": 30},
            {"id": "white_iron_ore", "name": "白铁矿", "mineral_type": "普通矿物", "element": "金", "rarity": 1, "description": "质地轻盈，适合制作低级飞剑。", "usage": "制作低级飞剑", "base_price": 25},
            {"id": "chi_sand_stone", "name": "赤砂石", "mineral_type": "普通矿物", "element": "火", "rarity": 1, "description": "蕴含火属性气息，适合炼制火系法器。", "usage": "炼制火系法器", "base_price": 12},
            {"id": "qing_steel_stone", "name": "青钢石", "mineral_type": "普通矿物", "element": "金", "rarity": 2, "description": "坚硬锋利，适合制作剑刃。", "usage": "制作剑刃", "base_price": 35},
            {"id": "purple_sand_stone", "name": "紫砂石", "mineral_type": "普通矿物", "element": "雷", "rarity": 1, "description": "蕴含微弱雷属性气息，适合制作雷系符箓。", "usage": "制作雷系符箓", "base_price": 20},
            {"id": "black_iron", "name": "黑铁", "mineral_type": "普通矿物", "element": "金", "rarity": 2, "description": "沉重坚硬，适合制作防御类法宝。", "usage": "制作防御类法宝", "base_price": 40},
            {"id": "white_jade_sand", "name": "白玉砂", "mineral_type": "普通矿物", "element": "无", "rarity": 1, "description": "细腻柔软，适合制作符纸。", "usage": "制作符纸", "base_price": 5},
            {"id": "chi_crystal_stone", "name": "赤晶石", "mineral_type": "普通矿物", "element": "火", "rarity": 2, "description": "蕴含火属性灵气，适合炼制火系丹药。", "usage": "炼制火系丹药", "base_price": 30},
            {"id": "qing_jade", "name": "青玉", "mineral_type": "普通矿物", "element": "木", "rarity": 1, "description": "蕴含微弱木属性灵气，适合制作疗伤法器。", "usage": "制作疗伤法器", "base_price": 18},
            {"id": "cold_jade_stone", "name": "寒玉石", "mineral_type": "普通矿物", "element": "冰", "rarity": 2, "description": "冰冷刺骨，适合制作冰属性符箓。", "usage": "制作冰属性符箓", "base_price": 25},
            
            # 灵矿（30种）
            {"id": "geng_gold", "name": "庚金", "mineral_type": "灵矿", "element": "金", "rarity": 3, "description": "锋利无比，适合制作攻击类法宝。", "usage": "制作攻击类法宝", "base_price": 100},
            {"id": "qing_wood_stone", "name": "青木石", "mineral_type": "灵矿", "element": "木", "rarity": 3, "description": "蕴含生命之力，可炼制延寿丹。", "usage": "炼制延寿丹", "base_price": 150},
            {"id": "ice_crystal_stone", "name": "冰晶石", "mineral_type": "灵矿", "element": "冰", "rarity": 3, "description": "蕴含寒冰之力，适合炼制水系法宝。", "usage": "炼制水系法宝", "base_price": 120},
            {"id": "chi_flame_stone", "name": "赤炎石", "mineral_type": "灵矿", "element": "火", "rarity": 3, "description": "蕴含火焰之力，适合炼制火属性法宝。", "usage": "炼制火属性法宝", "base_price": 130},
            {"id": "earth_pulse_stone", "name": "地脉石", "mineral_type": "灵矿", "element": "土", "rarity": 3, "description": "蕴含地脉之力，适合炼制防御类法宝。", "usage": "炼制防御类法宝", "base_price": 110},
            {"id": "star_iron", "name": "星辰铁", "mineral_type": "灵矿", "element": "星", "rarity": 4, "description": "从天外陨石中提取，可炼制极品法宝。", "usage": "炼制极品法宝", "base_price": 500},
            {"id": "nine_turn_xuan_iron", "name": "九转玄铁", "mineral_type": "灵矿", "element": "金", "rarity": 4, "description": "经历九次淬炼，坚硬无比。", "usage": "制作极品武器", "base_price": 400},
            {"id": "tian_ling_stone", "name": "天灵石", "mineral_type": "灵矿", "element": "灵", "rarity": 4, "description": "蕴含纯净灵气，可快速提升修为。", "usage": "提升修为", "base_price": 300},
            {"id": "purple_lei_crystal", "name": "紫雷晶", "mineral_type": "灵矿", "element": "雷", "rarity": 3, "description": "蕴含雷属性灵气，适合炼制雷系法宝。", "usage": "炼制雷系法宝", "base_price": 140},
            {"id": "you_ming_iron", "name": "幽冥铁", "mineral_type": "灵矿", "element": "阴", "rarity": 3, "description": "蕴含阴气，适合制作魔器。", "usage": "制作魔器", "base_price": 160},
            {"id": "shi_hun_stone", "name": "噬魂石", "mineral_type": "灵矿", "element": "阴", "rarity": 4, "description": "可吸收魂魄，炼制邪器。", "usage": "炼制邪器", "base_price": 200},
            {"id": "chi_yang_stone", "name": "赤阳石", "mineral_type": "灵矿", "element": "阳", "rarity": 3, "description": "蕴含纯阳之气，适合炼制阳属性法宝。", "usage": "炼制阳属性法宝", "base_price": 150},
            {"id": "cold_moon_stone", "name": "寒月石", "mineral_type": "灵矿", "element": "阴", "rarity": 3, "description": "蕴含月华之力，适合炼制阴属性法宝。", "usage": "炼制阴属性法宝", "base_price": 140},
            {"id": "jiao_blood_stone", "name": "蛟血石", "mineral_type": "灵矿", "element": "龙", "rarity": 4, "description": "蕴含龙族亚族血脉之力，可增强肉身强度。", "usage": "增强肉身强度", "base_price": 250},
            {"id": "feng_feather_stone", "name": "凤羽石", "mineral_type": "灵矿", "element": "凤", "rarity": 4, "description": "蕴含凤凰之力，适合炼制飞行法宝。", "usage": "炼制飞行法宝", "base_price": 280},
            {"id": "tian_star_sand", "name": "天星砂", "mineral_type": "灵矿", "element": "星", "rarity": 3, "description": "蕴含星辰之力，适合炼制占卜类法宝。", "usage": "炼制占卜类法宝", "base_price": 180},
            {"id": "earth_core_jade", "name": "地心玉", "mineral_type": "灵矿", "element": "火", "rarity": 4, "description": "蕴含地心之火，适合炼制火属性法宝。", "usage": "炼制火属性法宝", "base_price": 350},
            {"id": "nine_you_ming_iron", "name": "九幽冥铁", "mineral_type": "灵矿", "element": "阴", "rarity": 5, "description": "蕴含幽冥之力，适合炼制冥器。", "usage": "炼制冥器", "base_price": 600},
            {"id": "chi_flame_crystal", "name": "赤焰晶", "mineral_type": "灵矿", "element": "火", "rarity": 4, "description": "蕴含火焰之力，适合炼制火系法宝。", "usage": "炼制火系法宝", "base_price": 320},
            {"id": "bing_po_stone", "name": "冰魄石", "mineral_type": "灵矿", "element": "冰", "rarity": 4, "description": "蕴含极寒之力，适合炼制冰属性法宝。", "usage": "炼制冰属性法宝", "base_price": 340},
            {"id": "qing_ming_stone", "name": "青冥石", "mineral_type": "灵矿", "element": "阴", "rarity": 3, "description": "蕴含幽冥之力，适合炼制冥器。", "usage": "炼制冥器", "base_price": 170},
            {"id": "chi_yang_crystal", "name": "赤阳晶", "mineral_type": "灵矿", "element": "阳", "rarity": 4, "description": "蕴含纯阳之气，适合炼制阳属性法宝。", "usage": "炼制阳属性法宝", "base_price": 300},
            {"id": "cold_moon_crystal", "name": "寒月晶", "mineral_type": "灵矿", "element": "阴", "rarity": 4, "description": "蕴含月华之力，适合炼制阴属性法宝。", "usage": "炼制阴属性法宝", "base_price": 290},
            {"id": "long_blood_crystal", "name": "龙血晶", "mineral_type": "灵矿", "element": "龙", "rarity": 5, "description": "蕴含龙族血脉之力，可增强肉身强度。", "usage": "增强肉身强度", "base_price": 500},
            {"id": "feng_feather_crystal", "name": "凤羽晶", "mineral_type": "灵矿", "element": "凤", "rarity": 5, "description": "蕴含凤凰之力，适合炼制飞行法宝。", "usage": "炼制飞行法宝", "base_price": 550},
            {"id": "tian_star_crystal", "name": "天星晶", "mineral_type": "灵矿", "element": "星", "rarity": 4, "description": "蕴含星辰之力，适合炼制占卜类法宝。", "usage": "炼制占卜类法宝", "base_price": 380},
            {"id": "earth_core_crystal", "name": "地心晶", "mineral_type": "灵矿", "element": "火", "rarity": 5, "description": "蕴含地心之火，适合炼制火属性法宝。", "usage": "炼制火属性法宝", "base_price": 450},
            {"id": "nine_you_ming_crystal", "name": "九幽冥晶", "mineral_type": "灵矿", "element": "阴", "rarity": 5, "description": "蕴含幽冥之力，适合炼制冥器。", "usage": "炼制冥器", "base_price": 700},
            {"id": "bing_po_crystal", "name": "冰魄晶", "mineral_type": "灵矿", "element": "冰", "rarity": 5, "description": "蕴含极寒之力，适合炼制冰属性法宝。", "usage": "炼制冰属性法宝", "base_price": 600},
            {"id": "qing_ming_crystal", "name": "青冥晶", "mineral_type": "灵矿", "element": "阴", "rarity": 4, "description": "蕴含幽冥之力，适合炼制冥器。", "usage": "炼制冥器", "base_price": 350},
        ]

        for mineral in minerals:
            self.mineral_repo.create(mineral)

    def seed_spells(self):
        """播种仙法数据"""
        spells = [
            # 一、攻击类仙法（10种）
            {"id": "fireball", "name": "火球术", "spell_type": "攻击类", "element": "火", "level": 1, "description": "凝聚灵力于掌心，化为一颗燃烧着赤色火焰的火球，可远程抛出攻击敌人，爆炸后产生高温火焰，对敌人造成灼烧伤害。修炼到高深处，可同时凝聚多个火球，进行范围攻击。", "effect": "造成火属性伤害+灼烧效果", "mana_cost": 15, "cooldown": 1, "range": "远程"},
            {"id": "wind_blade", "name": "风灵刃", "spell_type": "攻击类", "element": "风", "level": 1, "description": "以灵力驱动空气，形成一道道锋利的风刃，可切割敌人肉体和法器。风刃速度极快，难以躲避，且具有一定的追踪能力，能自动调整方向攻击敌人。", "effect": "造成风属性伤害+切割效果", "mana_cost": 12, "cooldown": 1, "range": "中程"},
            {"id": "ice_arrow", "name": "冰晶箭", "spell_type": "攻击类", "element": "冰", "level": 1, "description": "聚集寒冰灵力，凝聚成一支支冰晶箭矢，射向敌人。冰晶箭矢射中敌人后会爆炸，产生冰冻效果，减缓敌人行动速度，并对其造成伤害。", "effect": "造成冰属性伤害+减速效果", "mana_cost": 15, "cooldown": 1, "range": "远程"},
            {"id": "thunder_flash", "name": "雷霆闪", "spell_type": "攻击类", "element": "雷", "level": 2, "description": "引动雷电之力，化为一道道闪电攻击敌人。闪电具有强大的穿透力和破坏力，可瞬间击穿敌人的防御，对其造成重创。同时，雷电之力还能麻痹敌人，使其短时间内失去行动能力。", "effect": "造成雷属性伤害+麻痹效果", "mana_cost": 25, "cooldown": 2, "range": "远程"},
            {"id": "earth_spike", "name": "土刺术", "spell_type": "攻击类", "element": "土", "level": 1, "description": "操控地面的土元素，使其迅速隆起，形成尖锐的土刺攻击敌人。土刺可从敌人脚下或周围地面突然出现，具有出其不意的攻击效果，能对敌人造成穿刺伤害。", "effect": "造成土属性伤害+穿刺效果", "mana_cost": 10, "cooldown": 1, "range": "近程"},
            {"id": "golden_sword_qi", "name": "金光剑气", "spell_type": "攻击类", "element": "金", "level": 2, "description": "将灵力注入剑中，挥剑时可发出一道道金色的剑气，剑气凌厉无匹，可切割一切阻碍。剑气的攻击距离较远，且具有一定的破防能力，能轻易撕裂敌人的护盾和防御法器。", "effect": "造成金属性伤害+破防效果", "mana_cost": 20, "cooldown": 2, "range": "远程"},
            {"id": "wood_whip", "name": "木灵鞭", "spell_type": "攻击类", "element": "木", "level": 1, "description": "以木属性灵力凝聚成一条鞭子，可伸长缩短，灵活攻击敌人。木灵鞭具有强大的缠绕能力，可将敌人束缚住，使其无法动弹，然后对其进行攻击。", "effect": "造成木属性伤害+束缚效果", "mana_cost": 15, "cooldown": 1, "range": "中程"},
            {"id": "water_curtain", "name": "水幕术", "spell_type": "攻击类", "element": "水", "level": 1, "description": "召唤出一道巨大的水幕，可抵挡敌人的攻击。水幕具有很强的防御能力，能吸收和化解敌人的法术和物理攻击。同时，水幕还可化为水箭、水球等进行反击。", "effect": "造成水属性伤害+防御", "mana_cost": 18, "cooldown": 2, "range": "中程"},
            
            # 二、防御类仙法（10种）
            {"id": "spirit_shield", "name": "灵力护盾", "spell_type": "防御类", "element": "无", "level": 1, "description": "将自身的灵力凝聚成一个护盾，环绕在身体周围，可抵挡敌人的攻击。灵力护盾具有很强的防御能力，能吸收和化解大部分法术和物理攻击，保护修士的安全。", "effect": "吸收伤害+灵力消耗", "mana_cost": 20, "cooldown": 3, "range": "自身"},
            {"id": "golden_bell", "name": "金钟罩", "spell_type": "防御类", "element": "金", "level": 2, "description": "以灵力形成一个金色的钟罩，将自己或队友笼罩其中。金钟罩具有极强的防御能力，可抵挡强大的攻击，且具有一定的反弹效果，能将部分攻击反弹给敌人。", "effect": "高额减伤+反弹效果", "mana_cost": 30, "cooldown": 5, "range": "自身/队友"},
            {"id": "ice_armor", "name": "冰晶护甲", "spell_type": "防御类", "element": "冰", "level": 2, "description": "召唤出一层由冰晶组成的护甲，覆盖在身体表面。冰晶护甲不仅具有防御作用，还能吸收敌人的攻击能量，转化为自身的灵力。同时，冰晶护甲还能释放出冰冻气息，减缓敌人的行动速度。", "effect": "减伤+灵力转化+减速", "mana_cost": 25, "cooldown": 4, "range": "自身"},
            {"id": "earth_wall", "name": "土灵壁障", "spell_type": "防御类", "element": "土", "level": 1, "description": "操控土元素，在身前形成一道坚固的土墙，可抵挡敌人的攻击。土灵壁障具有很强的防御能力，能挡住强大的法术和物理攻击，且具有一定的反弹效果，能将部分攻击反弹给敌人。", "effect": "减伤+反弹效果", "mana_cost": 18, "cooldown": 3, "range": "近程"},
            {"id": "wind_shield", "name": "风影盾", "spell_type": "防御类", "element": "风", "level": 2, "description": "以风属性灵力凝聚成一个盾牌，可抵挡敌人的攻击。风影盾具有很强的灵活性和机动性，能快速移动到需要防御的位置，且具有一定的反弹效果，能将部分攻击反弹给敌人。", "effect": "减伤+机动防御", "mana_cost": 22, "cooldown": 3, "range": "近程"},
            {"id": "water_barrier", "name": "水幕屏障", "spell_type": "防御类", "element": "水", "level": 1, "description": "召唤出一道道水幕，形成一个屏障，可抵挡敌人的攻击。水幕屏障具有很强的防御能力和吸收能力，能吸收和化解大部分法术和物理攻击，保护修士的安全。", "effect": "减伤+伤害吸收", "mana_cost": 20, "cooldown": 4, "range": "近程"},
            {"id": "wood_body", "name": "木灵护体", "spell_type": "防御类", "element": "木", "level": 2, "description": "以木属性灵力凝聚成一层护体灵光，环绕在身体周围。木灵护体具有很强的防御能力和恢复能力，能吸收敌人的攻击能量，转化为自身的灵力，同时还能恢复自身的伤势。", "effect": "减伤+灵力转化+自愈", "mana_cost": 25, "cooldown": 4, "range": "自身"},
            {"id": "fire_shield", "name": "火灵盾", "spell_type": "防御类", "element": "火", "level": 2, "description": "召唤出一团火焰，形成一个盾牌，可抵挡敌人的攻击。火灵盾具有很强的防御能力和攻击能力，能吸收敌人的攻击能量，转化为自身的灵力，同时还能释放出火焰攻击敌人。", "effect": "减伤+灵力转化+灼烧", "mana_cost": 28, "cooldown": 3, "range": "自身"},
            {"id": "thunder_aura", "name": "雷电护罩", "spell_type": "防御类", "element": "雷", "level": 3, "description": "引动雷电之力，在身体周围形成一个雷电护罩。雷电护罩具有很强的防御能力和攻击能力，能吸收敌人的攻击能量，转化为自身的灵力，同时还能释放出雷电攻击敌人。", "effect": "减伤+灵力转化+麻痹", "mana_cost": 35, "cooldown": 4, "range": "自身"},
            {"id": "five_element_shield", "name": "五行护盾", "spell_type": "防御类", "element": "无", "level": 3, "description": "同时操控金、木、水、火、土五种元素，形成一个五行护盾，环绕在身体周围。五行护盾具有很强的防御能力和平衡能力，能吸收和化解各种属性的攻击，保护修士的安全。", "effect": "全属性减伤+平衡", "mana_cost": 50, "cooldown": 6, "range": "自身"},
            
            # 三、辅助类仙法（10种）
            {"id": "spirit_recovery", "name": "灵力恢复术", "spell_type": "辅助类", "element": "无", "level": 1, "description": "通过特定的口诀和手势，引导天地灵气进入体内，快速恢复自身的灵力。灵力恢复术可在战斗中或休息时使用，帮助修士迅速恢复灵力，以便继续施展仙法。", "effect": "恢复灵力", "mana_cost": -30, "cooldown": 5, "range": "自身"},
            {"id": "lightness", "name": "轻身术", "spell_type": "辅助类", "element": "风", "level": 1, "description": "以灵力调整身体的比重，使身体变得轻盈，行动更加敏捷。轻身术可提高修士的移动速度和跳跃能力，使其在战斗中更容易躲避敌人的攻击和追击。", "effect": "增加移动速度", "mana_cost": 10, "cooldown": 10, "range": "自身"},
            {"id": "wind_step", "name": "疾风步", "spell_type": "辅助类", "element": "风", "level": 2, "description": "借助风属性灵力，加快自身的移动速度，如疾风般快速移动。疾风步可在战斗中迅速接近敌人或逃离危险区域，具有很强的机动性和灵活性。", "effect": "大幅增加移速", "mana_cost": 15, "cooldown": 8, "range": "自身"},
            {"id": "stealth", "name": "隐匿术", "spell_type": "辅助类", "element": "无", "level": 2, "description": "收敛自身的气息和灵力波动，使自己隐藏在周围环境中，难以被敌人发现。隐匿术可在战斗中或探索时使用，帮助修士躲避敌人的视线和感知，进行偷袭或潜入。", "effect": "隐身+降低存在感", "mana_cost": 20, "cooldown": 15, "range": "自身"},
            {"id": "smoke_screen", "name": "迷烟术", "spell_type": "辅助类", "element": "无", "level": 1, "description": "释放出一团带有迷惑效果的烟雾，使敌人陷入短暂的昏迷或混乱状态。迷烟术可在战斗中干扰敌人的行动和判断，为修士创造攻击或逃跑的机会。", "effect": "致盲+混乱", "mana_cost": 15, "cooldown": 5, "range": "中程"},
            {"id": "phantom", "name": "幻影术", "spell_type": "辅助类", "element": "无", "level": 2, "description": "制造出一个或多个与自己相似的幻影，迷惑敌人，使其难以判断自己的真实位置。幻影术可在战斗中分散敌人的注意力，为自己创造攻击或逃跑的机会。", "effect": "制造幻影", "mana_cost": 25, "cooldown": 8, "range": "自身"},
            {"id": "spirit_sense", "name": "灵力探测术", "spell_type": "辅助类", "element": "无", "level": 1, "description": "以灵力感知周围环境中的灵气波动和生命气息，可探测到隐藏的敌人或危险。灵力探测术可在探索和战斗中使用，帮助修士提前发现潜在的威胁，做好应对准备。", "effect": "探测周围", "mana_cost": 10, "cooldown": 10, "range": "大范围"},
            {"id": "heal", "name": "治愈术", "spell_type": "辅助类", "element": "木", "level": 1, "description": "运用木属性灵力，治愈自身的伤势和疾病。治愈术可在战斗中或受伤后使用，帮助修士恢复体力和战斗力，继续进行战斗或任务。", "effect": "恢复生命", "mana_cost": 20, "cooldown": 5, "range": "自身/队友"},
            {"id": "cure_poison", "name": "解毒术", "spell_type": "辅助类", "element": "木", "level": 1, "description": "以灵力化解体内的毒素，解除中毒状态。解毒术可在误食毒物或被敌人毒伤后使用，帮助修士恢复健康，避免毒素对身体的进一步伤害。", "effect": "解除中毒", "mana_cost": 15, "cooldown": 3, "range": "自身/队友"},
            {"id": "spirit_empower", "name": "灵力加持术", "spell_type": "辅助类", "element": "无", "level": 2, "description": "将自身的灵力加持在武器或法宝上，增强其威力和效果。灵力加持术可在战斗中提高武器或法宝的攻击力和防御力，使其发挥出更强的作用。", "effect": "增加武器伤害", "mana_cost": 25, "cooldown": 10, "range": "武器"},
            
            # 四、特殊能力类仙法（10种）
            {"id": "mind_probe", "name": "灵识探查术", "spell_type": "特殊能力类", "element": "无", "level": 2, "description": "以灵识感知周围环境和物体的信息，可探查到隐藏的物品、机关和陷阱。灵识探查术可在探索和冒险中使用，帮助修士发现有价值的物品和避开危险。", "effect": "探测物品/陷阱", "mana_cost": 15, "cooldown": 10, "range": "大范围"},
            {"id": "illusion", "name": "幻术", "spell_type": "特殊能力类", "element": "无", "level": 3, "description": "制造出各种幻觉，使敌人陷入其中，无法自拔。幻术可在战斗中迷惑敌人，使其失去战斗意志和行动能力，为修士创造胜利的机会。", "effect": "精神控制+混乱", "mana_cost": 40, "cooldown": 10, "range": "中程"},
            {"id": "soul_strike", "name": "灵魂冲击", "spell_type": "特殊能力类", "element": "阴", "level": 3, "description": "以强大的灵魂力量冲击敌人的灵魂，使其陷入短暂的昏迷或混乱状态。灵魂冲击可在战斗中直接攻击敌人的灵魂，对其造成严重的伤害和干扰。", "effect": "灵魂伤害+眩晕", "mana_cost": 35, "cooldown": 8, "range": "远程"},
            {"id": "spirit_transfer", "name": "灵力转移术", "spell_type": "特殊能力类", "element": "无", "level": 2, "description": "将自身的灵力转移到他人或物体上，可帮助他人恢复灵力或增强其能力。灵力转移术可在团队合作中使用，帮助队友恢复战斗力，共同应对敌人。", "effect": "转移灵力", "mana_cost": 30, "cooldown": 5, "range": "队友"},
            {"id": "space_jump", "name": "空间跳跃", "spell_type": "特殊能力类", "element": "无", "level": 4, "description": "以强大的灵力撕裂空间，进行短距离的空间跳跃，瞬间移动到指定位置。空间跳跃可在战斗中或探索时使用，帮助修士快速接近敌人或逃离危险区域，具有很强的机动性和灵活性。", "effect": "瞬间移动", "mana_cost": 50, "cooldown": 15, "range": "指定位置"},
            {"id": "time_stop", "name": "时间暂停术", "spell_type": "特殊能力类", "element": "无", "level": 5, "description": "在极小的范围内，暂时停止时间的流动，使敌人陷入短暂的停滞状态。时间暂停术可在战斗中创造瞬间的优势，让修士有机会发动致命一击或逃离危险。", "effect": "时间停止", "mana_cost": 80, "cooldown": 30, "range": "小范围"},
            {"id": "spirit_clone", "name": "灵力复制术", "spell_type": "特殊能力类", "element": "无", "level": 4, "description": "复制自身的灵力和仙法，制造出一个或多个分身，与自己共同作战。灵力复制术可在战斗中增加自身的战斗力和生存能力，分散敌人的注意力，提高战斗的胜算。", "effect": "制造分身", "mana_cost": 60, "cooldown": 20, "range": "自身"},
            {"id": "soul_exit", "name": "灵魂出窍", "spell_type": "特殊能力类", "element": "阴", "level": 4, "description": "将自己的灵魂脱离肉体，以灵魂形态进行探索和战斗。灵魂出窍可在特殊情况下使用，如肉体受到严重伤害或被困时，以灵魂形态继续行动，寻找解决问题的方法。", "effect": "灵魂形态", "mana_cost": 50, "cooldown": 25, "range": "自身"},
            {"id": "spirit_devour", "name": "灵力吞噬术", "spell_type": "特殊能力类", "element": "阴", "level": 3, "description": "吞噬敌人的灵力，转化为自身的灵力，增强自身的能力。灵力吞噬术可在战斗中削弱敌人的实力，同时增强自己的实力，具有很强的对抗性和实用性。", "effect": "吸取灵力", "mana_cost": 30, "cooldown": 8, "range": "近程"},
            {"id": "five_element_escape", "name": "五行遁术", "spell_type": "特殊能力类", "element": "无", "level": 3, "description": "掌握金、木、水、火、土五种元素的遁术，可分别化为金光、木影、水波、火焰、土石进行遁行，躲避敌人的攻击和追击。五行遁术具有很强的机动性和灵活性，可在各种环境中使用，帮助修士快速移动和逃脱。", "effect": "元素遁形", "mana_cost": 40, "cooldown": 12, "range": "指定位置"},
            
            # 五、团队协作类仙法（10种）
            {"id": "spirit_share", "name": "灵力共享术", "spell_type": "团队协作类", "element": "无", "level": 2, "description": "将自身的灵力与队友共享，帮助队友恢复灵力或增强其能力。灵力共享术可在团队战斗中使用，提高团队的整体战斗力和生存能力，共同应对强大的敌人。", "effect": "团队灵力共享", "mana_cost": 35, "cooldown": 10, "range": "团队"},
            {"id": "formation_blessing", "name": "阵法加持术", "spell_type": "团队协作类", "element": "无", "level": 3, "description": "在团队作战时，布置特定的阵法，为队友提供各种加持效果，如增加攻击力、防御力、速度等。阵法加持术可提高团队的协作能力和战斗力，使团队在战斗中发挥出更强的实力。", "effect": "阵法增益", "mana_cost": 50, "cooldown": 20, "range": "阵法范围"},
            {"id": "spirit_guard", "name": "灵力护佑术", "spell_type": "团队协作类", "element": "无", "level": 2, "description": "将自身的灵力凝聚成一个护佑光环，环绕在队友周围，为队友提供防御和保护。灵力护佑术可在团队战斗中保护队友的安全，降低队友受到的伤害，提高团队的生存能力。", "effect": "团队护盾", "mana_cost": 40, "cooldown": 12, "range": "团队"},
            {"id": "spirit_conduit", "name": "灵力传递术", "spell_type": "团队协作类", "element": "无", "level": 3, "description": "将自身的灵力传递给队友，帮助队友施展强大的仙法或技能。灵力传递术可在团队战斗中发挥关键作用，使队友能够发挥出超越自身实力的攻击或防御，扭转战局。", "effect": "灵力传递", "mana_cost": 45, "cooldown": 10, "range": "队友"},
            {"id": "spirit_resonance", "name": "灵力共鸣术", "spell_type": "团队协作类", "element": "无", "level": 3, "description": "与队友的灵力产生共鸣，提高团队的整体灵力水平和战斗力。灵力共鸣术可在团队战斗中增强团队的协作能力和战斗力，使团队在战斗中发挥出更强的实力。", "effect": "团队灵力增强", "mana_cost": 40, "cooldown": 15, "range": "团队"},
            {"id": "spirit_fusion", "name": "灵力融合术", "spell_type": "团队协作类", "element": "无", "level": 4, "description": "将自身与队友的灵力融合在一起，形成更强大的灵力，共同施展强大的仙法或技能。灵力融合术可在团队战斗中发挥巨大的威力，对敌人造成毁灭性的打击，但对修士的灵力和默契程度要求较高。", "effect": "灵力融合攻击", "mana_cost": 70, "cooldown": 25, "range": "团队"},
            {"id": "spirit_support", "name": "灵力支援术", "spell_type": "团队协作类", "element": "无", "level": 2, "description": "在队友受到攻击或陷入困境时，迅速提供灵力支援，帮助队友摆脱困境。灵力支援术可在团队战斗中发挥关键作用，保护队友的安全，提高团队的生存能力。", "effect": "紧急支援", "mana_cost": 30, "cooldown": 8, "range": "队友"},
            {"id": "spirit_guide", "name": "灵力引导术", "spell_type": "团队协作类", "element": "无", "level": 2, "description": "引导队友的灵力，使其更有效地施展仙法或技能，提高团队的战斗力。灵力引导术可在团队战斗中发挥辅助作用，帮助队友更好地发挥自己的实力，提高团队的整体战斗力。", "effect": "引导增益", "mana_cost": 25, "cooldown": 10, "range": "队友"},
            {"id": "spirit_barrier", "name": "灵力屏障术", "spell_type": "团队协作类", "element": "无", "level": 3, "description": "与队友共同施展灵力屏障，形成一个强大的防御屏障，保护整个团队免受敌人的攻击。灵力屏障术可在团队战斗中提供强大的防御能力，保护团队成员的安全，提高团队的生存能力。", "effect": "团队屏障", "mana_cost": 55, "cooldown": 15, "range": "团队"},
            {"id": "spirit_burst", "name": "灵力爆发术", "spell_type": "团队协作类", "element": "无", "level": 4, "description": "在团队战斗的关键时刻，激发自身和队友的灵力潜能，瞬间爆发出强大的灵力，对敌人造成巨大的伤害。灵力爆发术可在团队战斗中发挥决定性的作用，扭转战局，但对修士的灵力和身体承受能力要求极高。", "effect": "团队爆发", "mana_cost": 80, "cooldown": 30, "range": "团队"},
        ]

        for spell in spells:
            self.spell_repo.create(spell)

    def seed_items(self):
        """播种物品数据"""
        items = [
            # 一、服饰类（20种）
            # 练气期服饰
            {"id": "qing_shan", "name": "青衫", "item_type": "服饰类", "tier": "练气期", "rarity": 1, "description": "材质普通，款式简洁，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "防御力+5, 修炼效率+5%", "base_price": 10},
            {"id": "bai_pao", "name": "白袍", "item_type": "服饰类", "tier": "练气期", "rarity": 1, "description": "材质普通，款式简洁，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "防御力+5, 修炼效率+5%", "base_price": 10},
            {"id": "hei_pao", "name": "黑袍", "item_type": "服饰类", "tier": "练气期", "rarity": 1, "description": "材质普通，款式简洁，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "防御力+5, 灵力恢复+5%", "base_price": 12},
            {"id": "zi_yi", "name": "紫衣", "item_type": "服饰类", "tier": "练气期", "rarity": 1, "description": "材质普通，款式简洁，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "防御力+6, 魅力+2", "base_price": 15},
            {"id": "huang_shan", "name": "黄衫", "item_type": "服饰类", "tier": "练气期", "rarity": 1, "description": "材质普通，款式简洁，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "防御力+5, 修炼效率+5%", "base_price": 10},
            {"id": "lan_qun", "name": "蓝裙", "item_type": "服饰类", "tier": "练气期", "rarity": 1, "description": "材质普通，款式简洁，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "防御力+5, 水属性抗性+5%", "base_price": 12},
            {"id": "hong_chang", "name": "红裳", "item_type": "服饰类", "tier": "练气期", "rarity": 1, "description": "材质普通，款式简洁，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "防御力+5, 火属性抗性+5%", "base_price": 12},
            {"id": "lv_ao", "name": "绿袄", "item_type": "服饰类", "tier": "练气期", "rarity": 1, "description": "材质普通，款式简洁，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "防御力+5, 木属性抗性+5%", "base_price": 10},
            {"id": "hui_gua", "name": "灰褂", "item_type": "服饰类", "tier": "练气期", "rarity": 1, "description": "材质普通，款式简洁，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "防御力+5, 速度+5%", "base_price": 8},
            {"id": "he_ku", "name": "褐裤", "item_type": "服饰类", "tier": "练气期", "rarity": 1, "description": "材质普通，款式简洁，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "防御力+5, 移动速度+5%", "base_price": 8},
            # 筑基期服饰
            {"id": "qing_yun_pao", "name": "青云袍", "item_type": "服饰类", "tier": "筑基期", "rarity": 2, "description": "材质上乘，款式精美，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "防御力+20, 修炼效率+15%, 灵力上限+50", "base_price": 100},
            {"id": "bai_he_chang", "name": "白鹤氅", "item_type": "服饰类", "tier": "筑基期", "rarity": 2, "description": "材质上乘，款式精美，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "防御力+22, 速度+10%, 魅力+5", "base_price": 120},
            {"id": "hei_long_jia", "name": "黑龙甲", "item_type": "服饰类", "tier": "筑基期", "rarity": 2, "description": "材质上乘，款式精美，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "防御力+25, 生命上限+100", "base_price": 150},
            {"id": "zi_xia_yi", "name": "紫霞衣", "item_type": "服饰类", "tier": "筑基期", "rarity": 2, "description": "材质上乘，款式精美，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "防御力+20, 雷属性抗性+20%, 灵力恢复+15%", "base_price": 130},
            {"id": "huang_long_pao", "name": "黄龙袍", "item_type": "服饰类", "tier": "筑基期", "rarity": 2, "description": "材质上乘，款式精美，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "防御力+22, 土属性抗性+20%, 生命恢复+10%", "base_price": 140},
            {"id": "lan_shui_qun", "name": "蓝水裙", "item_type": "服饰类", "tier": "筑基期", "rarity": 2, "description": "材质上乘，款式精美，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "防御力+20, 水属性抗性+20%, 灵力上限+80", "base_price": 125},
            {"id": "chi_yan_jia", "name": "赤焰甲", "item_type": "服饰类", "tier": "筑基期", "rarity": 2, "description": "材质上乘，款式精美，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "防御力+25, 火属性抗性+20%, 攻击力+10%", "base_price": 160},
            {"id": "lv_luo_shang", "name": "绿萝裳", "item_type": "服饰类", "tier": "筑基期", "rarity": 2, "description": "材质上乘，款式精美，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "防御力+20, 木属性抗性+20%, 生命恢复+15%", "base_price": 130},
            {"id": "hui_he_chang", "name": "灰鹤氅", "item_type": "服饰类", "tier": "筑基期", "rarity": 2, "description": "材质上乘，款式精美，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "防御力+22, 速度+15%, 闪避+5%", "base_price": 145},
            {"id": "he_long_jia", "name": "褐龙甲", "item_type": "服饰类", "tier": "筑基期", "rarity": 2, "description": "材质上乘，款式精美，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "防御力+28, 全属性抗性+10%", "base_price": 180},
            
            # 二、饮食类（20种）
            # 练气期饮食
            {"id": "ling_mi", "name": "灵米", "item_type": "饮食类", "tier": "练气期", "rarity": 1, "description": "蕴含微弱灵气，可辅助修炼、恢复体力、疗伤解毒。", "effect": "恢复体力, 修炼效率+2%", "base_price": 5},
            {"id": "ling_mian", "name": "灵面", "item_type": "饮食类", "tier": "练气期", "rarity": 1, "description": "蕴含微弱灵气，可辅助修炼、恢复体力、疗伤解毒。", "effect": "恢复体力, 修炼效率+2%", "base_price": 5},
            {"id": "ling_rou", "name": "灵肉", "item_type": "饮食类", "tier": "练气期", "rarity": 1, "description": "蕴含微弱灵气，可辅助修炼、恢复体力、疗伤解毒。", "effect": "恢复体力+50, 生命上限+10", "base_price": 8},
            {"id": "ling_guo", "name": "灵果", "item_type": "饮食类", "tier": "练气期", "rarity": 1, "description": "蕴含微弱灵气，可辅助修炼、恢复体力、疗伤解毒。", "effect": "恢复灵力+30, 修炼效率+3%", "base_price": 6},
            {"id": "ling_cha", "name": "灵茶", "item_type": "饮食类", "tier": "练气期", "rarity": 1, "description": "蕴含微弱灵气，可辅助修炼、恢复体力、疗伤解毒。", "effect": "恢复灵力+20, 清醒效果", "base_price": 4},
            {"id": "ling_jiu", "name": "灵酒", "item_type": "饮食类", "tier": "练气期", "rarity": 1, "description": "蕴含微弱灵气，可辅助修炼、恢复体力、疗伤解毒。", "effect": "恢复体力+30, 攻击力+5%", "base_price": 10},
            {"id": "ling_dan", "name": "灵丹", "item_type": "饮食类", "tier": "练气期", "rarity": 1, "description": "蕴含微弱灵气，可辅助修炼、恢复体力、疗伤解毒。", "effect": "恢复生命+100, 恢复灵力+50", "base_price": 15},
            {"id": "ling_yao", "name": "灵药", "item_type": "饮食类", "tier": "练气期", "rarity": 1, "description": "蕴含微弱灵气，可辅助修炼、恢复体力、疗伤解毒。", "effect": "疗伤效果, 生命恢复+10/秒", "base_price": 12},
            {"id": "ling_shan", "name": "灵膳", "item_type": "饮食类", "tier": "练气期", "rarity": 1, "description": "蕴含微弱灵气，可辅助修炼、恢复体力、疗伤解毒。", "effect": "恢复体力+80, 全属性+5", "base_price": 20},
            {"id": "ling_tang", "name": "灵汤", "item_type": "饮食类", "tier": "练气期", "rarity": 1, "description": "蕴含微弱灵气，可辅助修炼、恢复体力、疗伤解毒。", "effect": "恢复灵力+60, 修炼效率+5%", "base_price": 8},
            # 筑基期饮食
            {"id": "long_ya_mi", "name": "龙牙米", "item_type": "饮食类", "tier": "筑基期", "rarity": 2, "description": "蕴含精纯灵气，可大幅提升修为、突破瓶颈、增强体质。", "effect": "修为+100, 生命上限+50", "base_price": 50},
            {"id": "feng_xue_mian", "name": "凤血面", "item_type": "饮食类", "tier": "筑基期", "rarity": 2, "description": "蕴含精纯灵气，可大幅提升修为、突破瓶颈、增强体质。", "effect": "修为+100, 灵力上限+100", "base_price": 55},
            {"id": "qi_lin_rou", "name": "麒麟肉", "item_type": "饮食类", "tier": "筑基期", "rarity": 2, "description": "蕴含精纯灵气，可大幅提升修为、突破瓶颈、增强体质。", "effect": "修为+150, 攻击力+15%", "base_price": 80},
            {"id": "jiu_ye_guo", "name": "九叶果", "item_type": "饮食类", "tier": "筑基期", "rarity": 2, "description": "蕴含精纯灵气，可大幅提升修为、突破瓶颈、增强体质。", "effect": "修为+120, 突破成功率+10%", "base_price": 70},
            {"id": "qi_se_cha", "name": "七色茶", "item_type": "饮食类", "tier": "筑基期", "rarity": 2, "description": "蕴含精纯灵气，可大幅提升修为、突破瓶颈、增强体质。", "effect": "修为+80, 灵力恢复+20%", "base_price": 45},
            {"id": "wu_hang_jiu", "name": "五行酒", "item_type": "饮食类", "tier": "筑基期", "rarity": 2, "description": "蕴含精纯灵气，可大幅提升修为、突破瓶颈、增强体质。", "effect": "修为+100, 全属性+10", "base_price": 60},
            {"id": "tian_lei_dan", "name": "天雷丹", "item_type": "饮食类", "tier": "筑基期", "rarity": 2, "description": "蕴含精纯灵气，可大幅提升修为、突破瓶颈、增强体质。", "effect": "修为+200, 雷属性攻击+20%", "base_price": 100},
            {"id": "di_huo_dan", "name": "地火丹", "item_type": "饮食类", "tier": "筑基期", "rarity": 2, "description": "蕴含精纯灵气，可大幅提升修为、突破瓶颈、增强体质。", "effect": "修为+200, 火属性攻击+20%", "base_price": 100},
            {"id": "xuan_bing_dan", "name": "玄冰丹", "item_type": "饮食类", "tier": "筑基期", "rarity": 2, "description": "蕴含精纯灵气，可大幅提升修为、突破瓶颈、增强体质。", "effect": "修为+200, 冰属性攻击+20%", "base_price": 100},
            {"id": "yin_yang_dan", "name": "阴阳丹", "item_type": "饮食类", "tier": "筑基期", "rarity": 2, "description": "蕴含精纯灵气，可大幅提升修为、突破瓶颈、增强体质。", "effect": "修为+300, 突破成功率+20%", "base_price": 150},
            
            # 三、居所类（20种）
            # 练气期居所
            {"id": "mao_wu", "name": "茅屋", "item_type": "居所类", "tier": "练气期", "rarity": 1, "description": "简单朴素，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "休息效果+10%, 修炼效率+5%", "base_price": 50},
            {"id": "zhu_lou", "name": "竹楼", "item_type": "居所类", "tier": "练气期", "rarity": 1, "description": "简单朴素，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "休息效果+12%, 木属性亲和+5%", "base_price": 60},
            {"id": "mu_wu", "name": "木屋", "item_type": "居所类", "tier": "练气期", "rarity": 1, "description": "简单朴素，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "休息效果+10%, 防御力+5", "base_price": 55},
            {"id": "shi_wu", "name": "石屋", "item_type": "居所类", "tier": "练气期", "rarity": 1, "description": "简单朴素，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "休息效果+15%, 防御力+10", "base_price": 80},
            {"id": "dong_fu", "name": "洞府", "item_type": "居所类", "tier": "练气期", "rarity": 1, "description": "简单朴素，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "休息效果+20%, 修炼效率+10%", "base_price": 100},
            {"id": "ting_yuan", "name": "庭院", "item_type": "居所类", "tier": "练气期", "rarity": 1, "description": "简单朴素，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "休息效果+12%, 魅力+3", "base_price": 70},
            {"id": "zhuang_yuan", "name": "庄园", "item_type": "居所类", "tier": "练气期", "rarity": 1, "description": "简单朴素，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "休息效果+15%, 社交成功率+10%", "base_price": 120},
            {"id": "ke_zhan", "name": "客栈", "item_type": "居所类", "tier": "练气期", "rarity": 1, "description": "简单朴素，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "休息效果+10%, 情报获取+5%", "base_price": 40},
            {"id": "jiu_lou", "name": "酒楼", "item_type": "居所类", "tier": "练气期", "rarity": 1, "description": "简单朴素，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "休息效果+8%, 社交成功率+15%", "base_price": 60},
            {"id": "cha_guan", "name": "茶馆", "item_type": "居所类", "tier": "练气期", "rarity": 1, "description": "简单朴素，注重实用性，可附加简单阵法，提升防御力或辅助修炼。", "effect": "休息效果+8%, 情报获取+10%", "base_price": 45},
            # 筑基期居所
            {"id": "qing_yun_ge", "name": "青云阁", "item_type": "居所类", "tier": "筑基期", "rarity": 2, "description": "富丽堂皇，注重美观性，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "休息效果+50%, 修炼效率+25%, 灵力恢复+20%", "base_price": 500},
            {"id": "bai_he_lou", "name": "白鹤楼", "item_type": "居所类", "tier": "筑基期", "rarity": 2, "description": "富丽堂皇，注重美观性，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "休息效果+55%, 速度+10%, 魅力+10", "base_price": 550},
            {"id": "hei_long_dian", "name": "黑龙殿", "item_type": "居所类", "tier": "筑基期", "rarity": 2, "description": "富丽堂皇，注重美观性，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "休息效果+60%, 生命上限+200, 防御力+30", "base_price": 600},
            {"id": "zi_xia_gong", "name": "紫霞宫", "item_type": "居所类", "tier": "筑基期", "rarity": 2, "description": "富丽堂皇，注重美观性，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "休息效果+50%, 雷属性修炼+30%, 灵力上限+150", "base_price": 580},
            {"id": "huang_long_fu", "name": "黄龙府", "item_type": "居所类", "tier": "筑基期", "rarity": 2, "description": "富丽堂皇，注重美观性，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "休息效果+55%, 土属性修炼+30%, 生命恢复+20%", "base_price": 560},
            {"id": "lan_shui_xuan", "name": "蓝水轩", "item_type": "居所类", "tier": "筑基期", "rarity": 2, "description": "富丽堂皇，注重美观性，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "休息效果+50%, 水属性修炼+30%, 灵力上限+200", "base_price": 520},
            {"id": "chi_yan_dian", "name": "赤焰殿", "item_type": "居所类", "tier": "筑基期", "rarity": 2, "description": "富丽堂皇，注重美观性，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "休息效果+60%, 火属性修炼+30%, 攻击力+15%", "base_price": 620},
            {"id": "lv_luo_gong", "name": "绿萝宫", "item_type": "居所类", "tier": "筑基期", "rarity": 2, "description": "富丽堂皇，注重美观性，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "休息效果+55%, 木属性修炼+30%, 生命恢复+25%", "base_price": 540},
            {"id": "hui_he_lou", "name": "灰鹤楼", "item_type": "居所类", "tier": "筑基期", "rarity": 2, "description": "富丽堂皇，注重美观性，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "休息效果+55%, 速度+20%, 闪避+10%", "base_price": 580},
            {"id": "he_long_dian", "name": "褐龙殿", "item_type": "居所类", "tier": "筑基期", "rarity": 2, "description": "富丽堂皇，注重美观性，可附加复杂阵法，提升防御力、攻击力或辅助修炼。", "effect": "休息效果+65%, 全属性抗性+15%, 防御力+40", "base_price": 650},
            
            # 四、出行类（20种）
            # 练气期出行
            {"id": "ma_che", "name": "马车", "item_type": "出行类", "tier": "练气期", "rarity": 1, "description": "速度较慢，注重实用性，可附加简单阵法，提升速度或防御力。", "effect": "移动速度+20%, 载货量+50", "base_price": 30},
            {"id": "niu_che", "name": "牛车", "item_type": "出行类", "tier": "练气期", "rarity": 1, "description": "速度较慢，注重实用性，可附加简单阵法，提升速度或防御力。", "effect": "移动速度+10%, 载货量+100", "base_price": 20},
            {"id": "lv_che", "name": "驴车", "item_type": "出行类", "tier": "练气期", "rarity": 1, "description": "速度较慢，注重实用性，可附加简单阵法，提升速度或防御力。", "effect": "移动速度+15%, 载货量+80", "base_price": 25},
            {"id": "jiao_zi", "name": "轿子", "item_type": "出行类", "tier": "练气期", "rarity": 1, "description": "速度较慢，注重实用性，可附加简单阵法，提升速度或防御力。", "effect": "移动速度+15%, 舒适度+10", "base_price": 35},
            {"id": "hua_gan", "name": "滑竿", "item_type": "出行类", "tier": "练气期", "rarity": 1, "description": "速度较慢，注重实用性，可附加简单阵法，提升速度或防御力。", "effect": "移动速度+25%, 隐蔽性+10%", "base_price": 15},
            {"id": "zhu_fa", "name": "竹筏", "item_type": "出行类", "tier": "练气期", "rarity": 1, "description": "速度较慢，注重实用性，可附加简单阵法，提升速度或防御力。", "effect": "水上移动速度+30%, 载货量+60", "base_price": 18},
            {"id": "mu_chuan", "name": "木船", "item_type": "出行类", "tier": "练气期", "rarity": 1, "description": "速度较慢，注重实用性，可附加简单阵法，提升速度或防御力。", "effect": "水上移动速度+40%, 载货量+150", "base_price": 40},
            {"id": "fei_zhou", "name": "飞舟", "item_type": "出行类", "tier": "练气期", "rarity": 1, "description": "速度较慢，注重实用性，可附加简单阵法，提升速度或防御力。", "effect": "飞行移动速度+50%, 灵力消耗+10/分钟", "base_price": 100},
            {"id": "fei_jian", "name": "飞剑", "item_type": "出行类", "tier": "练气期", "rarity": 1, "description": "速度较慢，注重实用性，可附加简单阵法，提升速度或防御力。", "effect": "飞行移动速度+80%, 攻击力+5%", "base_price": 80},
            {"id": "ling_shou", "name": "灵兽", "item_type": "出行类", "tier": "练气期", "rarity": 1, "description": "速度较慢，注重实用性，可附加简单阵法，提升速度或防御力。", "effect": "移动速度+60%, 可骑乘战斗", "base_price": 150},
            # 筑基期出行
            {"id": "qing_yun_zhou", "name": "青云舟", "item_type": "出行类", "tier": "筑基期", "rarity": 2, "description": "速度极快，注重美观性，可附加复杂阵法，提升速度、防御力或攻击力。", "effect": "飞行移动速度+150%, 灵力消耗+20/分钟, 防御力+20", "base_price": 500},
            {"id": "bai_he_che", "name": "白鹤车", "item_type": "出行类", "tier": "筑基期", "rarity": 2, "description": "速度极快，注重美观性，可附加复杂阵法，提升速度、防御力或攻击力。", "effect": "飞行移动速度+160%, 速度+15%, 魅力+10", "base_price": 550},
            {"id": "hei_long_chuan", "name": "黑龙船", "item_type": "出行类", "tier": "筑基期", "rarity": 2, "description": "速度极快，注重美观性，可附加复杂阵法，提升速度、防御力或攻击力。", "effect": "水上移动速度+200%, 载货量+500, 防御力+30", "base_price": 600},
            {"id": "zi_xia_jiao", "name": "紫霞轿", "item_type": "出行类", "tier": "筑基期", "rarity": 2, "description": "速度极快，注重美观性，可附加复杂阵法，提升速度、防御力或攻击力。", "effect": "飞行移动速度+140%, 雷属性抗性+20%, 舒适度+30", "base_price": 480},
            {"id": "huang_long_che", "name": "黄龙车", "item_type": "出行类", "tier": "筑基期", "rarity": 2, "description": "速度极快，注重美观性，可附加复杂阵法，提升速度、防御力或攻击力。", "effect": "飞行移动速度+150%, 土属性抗性+20%, 载货量+300", "base_price": 520},
            {"id": "lan_shui_zhou", "name": "蓝水舟", "item_type": "出行类", "tier": "筑基期", "rarity": 2, "description": "速度极快，注重美观性，可附加复杂阵法，提升速度、防御力或攻击力。", "effect": "水上移动速度+220%, 水属性亲和+20%, 灵力恢复+10/分钟", "base_price": 560},
            {"id": "chi_yan_chuan", "name": "赤焰船", "item_type": "出行类", "tier": "筑基期", "rarity": 2, "description": "速度极快，注重美观性，可附加复杂阵法，提升速度、防御力或攻击力。", "effect": "水上移动速度+200%, 火属性攻击+15%, 攻击力+10%", "base_price": 580},
            {"id": "lv_luo_jiao", "name": "绿萝轿", "item_type": "出行类", "tier": "筑基期", "rarity": 2, "description": "速度极快，注重美观性，可附加复杂阵法，提升速度、防御力或攻击力。", "effect": "飞行移动速度+145%, 木属性亲和+20%, 隐蔽性+20%", "base_price": 490},
            {"id": "hui_he_che", "name": "灰鹤车", "item_type": "出行类", "tier": "筑基期", "rarity": 2, "description": "速度极快，注重美观性，可附加复杂阵法，提升速度、防御力或攻击力。", "effect": "飞行移动速度+165%, 速度+20%, 闪避+10%", "base_price": 540},
            {"id": "he_long_chuan2", "name": "褐龙船", "item_type": "出行类", "tier": "筑基期", "rarity": 2, "description": "速度极快，注重美观性，可附加复杂阵法，提升速度、防御力或攻击力。", "effect": "水上移动速度+250%, 全属性抗性+10%, 载货量+400", "base_price": 620},
            
            # 五、其他类（20种）
            {"id": "lian_dan_lu", "name": "炼丹炉", "item_type": "其他类", "tier": "通用", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "炼丹成功率+20%, 丹药品质+1级", "base_price": 200},
            {"id": "lian_qi_lu", "name": "炼器炉", "item_type": "其他类", "tier": "通用", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "炼器成功率+20%, 装备品质+1级", "base_price": 250},
            {"id": "fu_lu_bi", "name": "符箓笔", "item_type": "其他类", "tier": "通用", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "制符成功率+25%, 符箓威力+15%", "base_price": 150},
            {"id": "zhen_fa_pan", "name": "阵法盘", "item_type": "其他类", "tier": "通用", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "布阵速度+30%, 阵法威力+20%", "base_price": 180},
            {"id": "ling_shou_dai", "name": "灵兽袋", "item_type": "其他类", "tier": "通用", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "可容纳灵兽3只, 灵兽忠诚度+10", "base_price": 120},
            {"id": "chu_cun_dai", "name": "储物袋", "item_type": "其他类", "tier": "通用", "rarity": 1, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "储物空间+100格", "base_price": 50},
            {"id": "chuan_fu_fu", "name": "传音符", "item_type": "其他类", "tier": "通用", "rarity": 1, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "通讯范围+50里, 一次性使用", "base_price": 10},
            {"id": "fei_xing_fu", "name": "飞行符", "item_type": "其他类", "tier": "通用", "rarity": 1, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "飞行速度+100%, 持续1小时", "base_price": 30},
            {"id": "yin_shen_fu", "name": "隐身符", "item_type": "其他类", "tier": "通用", "rarity": 1, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "隐身效果, 持续30分钟", "base_price": 40},
            {"id": "du_di_fu", "name": "遁地符", "item_type": "其他类", "tier": "通用", "rarity": 1, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "土遁效果, 持续30分钟", "base_price": 35},
            {"id": "bu_zhan_lu", "name": "布阵炉", "item_type": "其他类", "tier": "筑基期", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "布阵速度+50%, 阵法范围+30%", "base_price": 300},
            {"id": "qi_tian_dou", "name": "齐天兜", "item_type": "其他类", "tier": "筑基期", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "储物空间+500格, 物品保鲜", "base_price": 400},
            {"id": "hu_huan_tu", "name": "护身符", "item_type": "其他类", "tier": "筑基期", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "自动抵挡致命一击1次/日", "base_price": 350},
            {"id": "su_sheng_jiu", "name": "素生酒", "item_type": "其他类", "tier": "筑基期", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "每日恢复生命+500", "base_price": 200},
            {"id": "ling_jing_ping", "name": "灵镜瓶", "item_type": "其他类", "tier": "筑基期", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "自动收集灵气, 修炼效率+15%", "base_price": 450},
            {"id": "chi_hua_chi", "name": "赤华池", "item_type": "其他类", "tier": "筑基期", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "浸泡恢复生命+1000, 灵力+500", "base_price": 380},
            {"id": "qing_lian_zhou", "name": "清莲舟", "item_type": "其他类", "tier": "筑基期", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "水上移动速度+180%, 水下呼吸", "base_price": 320},
            {"id": "xuan_tian_mao", "name": "玄天帽", "item_type": "其他类", "tier": "筑基期", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "隐蔽性+30%, 感知范围+20%", "base_price": 280},
            {"id": "wan_bao_chong", "name": "万宝囊", "item_type": "其他类", "tier": "筑基期", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "储物空间+1000格, 自动分类", "base_price": 500},
            {"id": "qi_sheng_ling", "name": "七星铃", "item_type": "其他类", "tier": "筑基期", "rarity": 2, "description": "辅助修炼、战斗、生活，是修士必备的工具。", "effect": "警戒范围+100里, 警报效果", "base_price": 250},
        ]

        for item in items:
            self.item_repo.create(item)

    def seed_event_templates(self):
        """播种事件模板数据"""
        templates = [
            {"id": "yearly_cultivation_check", "category": "修炼突破", "title": "年度修为突破检查", "description_template": "每年年底，所有修士会进行修为突破检查。", "trigger_type": "MANDATORY", "trigger_probability": 1.0, "importance": 5, "event_tags": "['修炼相关']"},
            # 季节来临事件（每年只触发一次）
            {"id": "spring_start", "category": "季节变化", "title": "春季来临", "description_template": "春风拂面，万物复苏，青溪镇迎来新的季节。", "trigger_type": "MANDATORY", "trigger_probability": 1.0, "importance": 3, "event_tags": "['日常活动']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 1}, {"condition_type": "time", "condition_key": "day", "condition_value": 1}]},
            {"id": "summer_start", "category": "季节变化", "title": "夏季来临", "description_template": "夏日炎炎，青溪河畔凉风习习。", "trigger_type": "MANDATORY", "trigger_probability": 1.0, "importance": 3, "event_tags": "['日常活动']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 4}, {"condition_type": "time", "condition_key": "day", "condition_value": 1}]},
            {"id": "autumn_start", "category": "季节变化", "title": "秋季来临", "description_template": "秋风送爽，灵米丰收的季节。", "trigger_type": "MANDATORY", "trigger_probability": 1.0, "importance": 3, "event_tags": "['日常活动']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 7}, {"condition_type": "time", "condition_key": "day", "condition_value": 1}]},
            {"id": "winter_start", "category": "季节变化", "title": "冬季来临", "description_template": "寒风凛冽，修士们纷纷闭关修炼。", "trigger_type": "MANDATORY", "trigger_probability": 1.0, "importance": 3, "event_tags": "['修炼相关']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 10}, {"condition_type": "time", "condition_key": "day", "condition_value": 1}]},
            # 春季细节事件（1-3月触发）
            {"id": "spring_plants_grow", "category": "季节变化", "title": "植物开始生长", "description_template": "春雨滋润大地，青溪镇周围的灵草灵药开始抽芽生长。", "trigger_type": "RANDOM", "trigger_probability": 0.5, "importance": 2, "event_tags": "['日常活动', '自然变化']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 1}]},
            {"id": "spring_herb_sprout", "category": "季节变化", "title": "野外灵药生产", "description_template": "灵花园中，各种珍稀灵药纷纷破土而出，吸引修士前来采集。", "trigger_type": "RANDOM", "trigger_probability": 0.4, "possible_locations": "['spirit_garden', 'river']", "importance": 2, "event_tags": "['日常活动', '修炼相关']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 2}]},
            # 夏季细节事件（4-6月触发）
            {"id": "summer_river_rise", "category": "季节变化", "title": "溪水变多", "description_template": "夏日雨水充沛，青溪河水上涨，水流湍急，河边的灵植更加繁茂。", "trigger_type": "RANDOM", "trigger_probability": 0.5, "possible_locations": "['river']", "importance": 2, "event_tags": "['日常活动', '自然变化']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 4}]},
            {"id": "summer_thunderstorm", "category": "季节变化", "title": "夏日雷雨", "description_template": "天空中乌云密布，雷声轰鸣，一场雷阵雨即将来临。", "trigger_type": "RANDOM", "trigger_probability": 0.3, "importance": 2, "event_tags": "['日常活动', '自然变化']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 5}]},
            # 秋季细节事件（7-9月触发）
            {"id": "autumn_fruit_ripe", "category": "季节变化", "title": "果实成熟", "description_template": "秋高气爽，青溪镇周边的灵果树结满了饱满的果实，散发着诱人的香气。", "trigger_type": "RANDOM", "trigger_probability": 0.5, "importance": 2, "event_tags": "['日常活动', '自然变化']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 7}]},
            {"id": "autumn_animal_birth", "category": "季节变化", "title": "动物生小崽", "description_template": "灵石矿洞附近的灵兽群迎来了新生命，几只毛茸茸的小灵兽在母兽身边嬉戏。", "trigger_type": "RANDOM", "trigger_probability": 0.3, "possible_locations": "['mine', 'spirit_garden']", "importance": 2, "event_tags": "['日常活动', '自然变化']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 8}]},
            {"id": "autumn_harvest", "category": "季节变化", "title": "灵米丰收", "description_template": "灵田里的灵米一片金黄，农夫们忙着收割，今年又是一个丰收年。", "trigger_type": "RANDOM", "trigger_probability": 0.6, "possible_locations": "['market', 'spirit_garden']", "importance": 2, "event_tags": "['日常活动', '经济事件']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 9}]},
            # 冬季细节事件（10-12月触发）
            {"id": "winter_snowfall", "category": "季节变化", "title": "下雪", "description_template": "天空飘起了鹅毛大雪，青溪镇银装素裹，屋顶和树枝上都积满了白雪。", "trigger_type": "RANDOM", "trigger_probability": 0.5, "importance": 2, "event_tags": "['日常活动', '自然变化']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 10}]},
            {"id": "winter_animals_hide", "category": "季节变化", "title": "野外动物变少", "description_template": "天寒地冻，野外的灵兽们纷纷躲入洞穴冬眠，山林间显得格外寂静。", "trigger_type": "RANDOM", "trigger_probability": 0.4, "possible_locations": "['mine', 'spirit_garden', 'river']", "importance": 2, "event_tags": "['日常活动', '自然变化']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 11}]},
            {"id": "winter_seclusion", "category": "季节变化", "title": "修士闭关", "description_template": "寒冬腊月，不少修士选择闭关修炼，潜心参悟功法，街道上行人稀少。", "trigger_type": "RANDOM", "trigger_probability": 0.4, "possible_locations": "['temple', 'training_ground']", "importance": 2, "event_tags": "['修炼相关']", "trigger_conditions": [{"condition_type": "time", "condition_key": "month", "condition_value": 12}]},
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