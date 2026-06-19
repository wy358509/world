"""
世界定义层 - World Definition Layer
定义仙侠世界的基本元素：地点、势力、人物、世界规则、货币系统
支持从数据库读取数据
"""
from typing import Dict, List, Optional
from database import (
    get_database,
    CharacterRepository,
    LocationRepository,
    FactionRepository
)


class WorldRules:
    """世界规则定义"""

    def __init__(self):
        self.cultivation_levels = {
            "炼气期": {"min_age": 0, "max_layer": 10},
            "筑基期": {"min_age": 30, "max_layer": 10},
            "金丹期": {"min_age": 80, "max_layer": 10},
            "元婴期": {"min_age": 200, "max_layer": 10},
            "化神期": {"min_age": 500, "max_layer": 10}
        }
        
        # 寿命系统：基础寿命范围和延寿上限
        self.lifespan_rules = {
            "凡人": {
                "base_min": 60,
                "base_max": 80,
                "extended_max": 100,
                "extension_condition": "服用延寿丹"
            },
            "炼气期": {
                "base_min": 100,
                "base_max": 120,
                "extended_max": 150,
                "extension_condition": "炼气大圆满+延寿丹"
            },
            "筑基期": {
                "base_min": 200,
                "base_max": 300,
                "extended_max": 300,
                "extension_condition": "筑基圆满"
            },
            "金丹期": {
                "base_min": 500,
                "base_max": 600,
                "extended_max": 700,
                "extension_condition": "长期服用延寿丹"
            },
            "元婴期": {
                "base_min": 1000,
                "base_max": 1500,
                "extended_max": 2000,
                "extension_condition": "元婴圆满+延寿丹"
            },
            "化神期": {
                "base_min": 3000,
                "base_max": 5000,
                "extended_max": 10000,
                "extension_condition": "化神圆满+延寿丹"
            }
        }

        self.spirit_root_quality = {
            "单灵根": {"promotion_chance": 0.4, "max_level": "化神期", "description": "天纵奇才，修炼速度极快"},
            "双灵根": {"promotion_chance": 0.25, "max_level": "元婴期", "description": "天赋出众，修炼速度较快"},
            "三灵根": {"promotion_chance": 0.15, "max_level": "金丹期", "description": "资质平平，修炼速度一般"},
            "四灵根": {"promotion_chance": 0.05, "max_level": "筑基期", "description": "资质较差，修炼艰难"},
            "五灵根": {"promotion_chance": 0.0, "max_level": "炼气期", "description": "五行杂灵根，终生难以突破"}
        }

        self.seasons = {
            1: "春", 2: "春", 3: "春",
            4: "夏", 5: "夏", 6: "夏",
            7: "秋", 8: "秋", 9: "秋",
            10: "冬", 11: "冬", 12: "冬"
        }
        self.time_periods = {
            0: "子时", 1: "丑时", 2: "丑时",
            3: "寅时", 4: "寅时", 5: "卯时",
            6: "卯时", 7: "辰时", 8: "辰时",
            9: "巳时", 10: "巳时", 11: "午时",
            12: "午时", 13: "未时", 14: "未时",
            15: "申时", 16: "申时", 17: "酉时",
            18: "酉时", 19: "戌时", 20: "戌时",
            21: "亥时", 22: "亥时", 23: "子时"
        }

    def get_season(self, month: int) -> str:
        """根据月份获取季节"""
        return self.seasons.get(month, "春")

    def get_time_period(self, hour: int) -> str:
        """根据小时获取时辰"""
        return self.time_periods.get(hour, "子时")

    def get_cultivation_level_for_age(self, age: int) -> str:
        """根据年龄推算修为境界（简化模型）"""
        if age < 20:
            return "炼气期"
        elif age < 50:
            return "筑基期"
        elif age < 150:
            return "金丹期"
        elif age < 400:
            return "元婴期"
        else:
            return "化神期"

    def parse_cultivation_level(self, level_str: str) -> tuple:
        """解析修为等级字符串，返回(境界, 层数)"""
        for level in ["化神期", "元婴期", "金丹期", "筑基期", "炼气期"]:
            if level in level_str:
                layer = 1
                for i in range(1, 11):
                    if str(i) in level_str:
                        layer = i
                        break
                return (level, layer)
        return ("凡人", 0)

    def format_cultivation_level(self, level: str, layer: int) -> str:
        """格式化修为等级字符串"""
        if level == "凡人":
            return "凡人"
        return f"{level}{layer}层"

    def can_promote(self, character) -> bool:
        """检查人物是否可以提升修为"""
        if character.cultivation_level == "凡人":
            return False

        spirit_root_info = self.spirit_root_quality.get(character.spirit_root, {})
        max_level = spirit_root_info.get("max_level", "炼气期")

        current_level, current_layer = self.parse_cultivation_level(character.cultivation_level)

        if current_level == max_level:
            return False

        level_order = ["凡人", "炼气期", "筑基期", "金丹期", "元婴期", "化神期"]
        current_idx = level_order.index(current_level)
        max_idx = level_order.index(max_level)

        if current_idx >= max_idx:
            return False

        return True

    def get_promotion_chance(self, character) -> float:
        """获取人物的修为提升概率"""
        spirit_root_info = self.spirit_root_quality.get(character.spirit_root, {})
        return spirit_root_info.get("promotion_chance", 0.0)

    def promote_cultivation(self, character) -> bool:
        """提升人物修为，返回是否成功"""
        if not self.can_promote(character):
            return False

        level_order = ["凡人", "炼气期", "筑基期", "金丹期", "元婴期", "化神期"]
        current_level, current_layer = self.parse_cultivation_level(character.cultivation_level)

        max_layer = self.cultivation_levels.get(current_level, {}).get("max_layer", 10)

        if current_layer >= max_layer:
            current_idx = level_order.index(current_level)
            if current_idx < len(level_order) - 1:
                new_level = level_order[current_idx + 1]
                character.cultivation_level = self.format_cultivation_level(new_level, 1)
                return True
            return False
        else:
            character.cultivation_level = self.format_cultivation_level(current_level, current_layer + 1)
            return True
    
    def get_lifespan_range(self, cultivation_level: str) -> Dict:
        """
        获取指定修为等级的寿命范围
        
        Args:
            cultivation_level: 修为等级
            
        Returns:
            Dict: 寿命范围信息
        """
        # 解析修为等级获取境界
        level, _ = self.parse_cultivation_level(cultivation_level)
        return self.lifespan_rules.get(level, self.lifespan_rules["凡人"])
    
    def calculate_base_lifespan(self, cultivation_level: str, rng=None) -> int:
        """
        计算基础寿命（随机生成）
        
        Args:
            cultivation_level: 修为等级
            rng: 随机数生成器（可选）
            
        Returns:
            int: 基础寿命
        """
        lifespan_range = self.get_lifespan_range(cultivation_level)
        base_min = lifespan_range["base_min"]
        base_max = lifespan_range["base_max"]
        
        if rng:
            return rng.randint(base_min, base_max)
        else:
            import random
            return random.randint(base_min, base_max)
    
    def get_extended_lifespan(self, cultivation_level: str) -> int:
        """
        获取延寿上限
        
        Args:
            cultivation_level: 修为等级
            
        Returns:
            int: 延寿上限
        """
        lifespan_range = self.get_lifespan_range(cultivation_level)
        return lifespan_range["extended_max"]
    
    def can_extend_lifespan(self, character) -> bool:
        """
        检查角色是否满足延寿条件
        
        Args:
            character: 角色对象
            
        Returns:
            bool: 是否满足延寿条件
        """
        level, layer = self.parse_cultivation_level(character.cultivation_level)
        max_layer = self.cultivation_levels.get(level, {}).get("max_layer", 10)
        
        # 大圆满（达到最高层数）才可延寿
        return layer >= max_layer
    
    def get_remaining_lifespan(self, character) -> int:
        """
        计算剩余寿命
        
        Args:
            character: 角色对象
            
        Returns:
            int: 剩余寿命（年）
        """
        if hasattr(character, 'lifespan') and character.lifespan:
            return character.lifespan - character.age
        else:
            # 如果没有设定寿命，使用基础寿命上限
            lifespan_range = self.get_lifespan_range(character.cultivation_level)
            return lifespan_range["base_max"] - character.age
    
    def is_near_death(self, character, threshold: int = 10) -> bool:
        """
        检查角色是否临近寿终
        
        Args:
            character: 角色对象
            threshold: 临近死亡的年限阈值
            
        Returns:
            bool: 是否临近寿终
        """
        remaining = self.get_remaining_lifespan(character)
        return remaining <= threshold


class Character:
    """角色数据模型（数据库映射）"""

    def __init__(self, data: Dict):
        self.id = data.get('id', '')
        self.name = data.get('name', '')
        self.age = data.get('age', 0) if data.get('age') else 0
        self.age_display = data.get('age_display', '')
        self.gender = data.get('gender', '')
        self.cultivation_level = data.get('cultivation_level', '')
        self.cultivation_layer = data.get('cultivation_layer', 0)
        self.faction = data.get('faction', '')
        self.location = data.get('location', '')
        self.description = data.get('description', '')
        self.personality = data.get('personality', '')
        self.occupation = data.get('occupation', '')
        self.relationships = data.get('relationships', {})
        self.status = data.get('status', 'normal')
        self.spirit_root = data.get('spirit_root', '五灵根')
        self.cultivation_progress = data.get('cultivation_progress', 0)
        self.personality_moral = data.get('personality_moral', '中立')
        self.personality_order = data.get('personality_order', '中立')
        self.lifespan = data.get('lifespan', 0)  # 总寿命（年）
        self.lifespan_extended = data.get('lifespan_extended', False)  # 是否已延寿

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'age_display': self.age_display,
            'gender': self.gender,
            'cultivation_level': self.cultivation_level,
            'cultivation_layer': self.cultivation_layer,
            'faction': self.faction,
            'location': self.location,
            'description': self.description,
            'personality': self.personality,
            'occupation': self.occupation,
            'relationships': self.relationships,
            'status': self.status,
            'spirit_root': self.spirit_root,
            'cultivation_progress': self.cultivation_progress,
            'personality_moral': self.personality_moral,
            'personality_order': self.personality_order,
            'lifespan': self.lifespan,
            'lifespan_extended': self.lifespan_extended
        }


class Location:
    """地点数据模型（数据库映射）"""

    def __init__(self, data: Dict):
        self.id = data.get('id', '')
        self.name = data.get('name', '')
        self.location_type = data.get('location_type', '')
        self.description = data.get('description', '')
        self.capacity = data.get('capacity', 0)
        self.importance = data.get('importance', 1)


class Faction:
    """势力数据模型（数据库映射）"""

    def __init__(self, data: Dict):
        self.id = data.get('id', '')
        self.name = data.get('name', '')
        self.faction_type = data.get('faction_type', '')
        self.leader = data.get('leader', '')
        self.description = data.get('description', '')
        self.influence = data.get('influence', 1)


class Mineral:
    """矿物数据模型（数据库映射）"""

    def __init__(self, data: Dict):
        self.id = data.get('id', '')
        self.name = data.get('name', '')
        self.mineral_type = data.get('mineral_type', '普通矿物')
        self.element = data.get('element', '无')
        self.rarity = data.get('rarity', 1)
        self.description = data.get('description', '')
        self.usage = data.get('usage', '')
        self.base_price = data.get('base_price', 0)

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'mineral_type': self.mineral_type,
            'element': self.element,
            'rarity': self.rarity,
            'description': self.description,
            'usage': self.usage,
            'base_price': self.base_price
        }


class Spell:
    """仙法数据模型（数据库映射）"""

    def __init__(self, data: Dict):
        self.id = data.get('id', '')
        self.name = data.get('name', '')
        self.spell_type = data.get('spell_type', '攻击类')
        self.element = data.get('element', '无')
        self.level = data.get('level', 1)
        self.description = data.get('description', '')
        self.effect = data.get('effect', '')
        self.mana_cost = data.get('mana_cost', 10)
        self.cooldown = data.get('cooldown', 1)
        self.range = data.get('range', '近程')

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'spell_type': self.spell_type,
            'element': self.element,
            'level': self.level,
            'description': self.description,
            'effect': self.effect,
            'mana_cost': self.mana_cost,
            'cooldown': self.cooldown,
            'range': self.range
        }


class Item:
    """物品数据模型（数据库映射）"""

    def __init__(self, data: Dict):
        self.id = data.get('id', '')
        self.name = data.get('name', '')
        self.item_type = data.get('item_type', '服饰类')
        self.tier = data.get('tier', '练气期')
        self.rarity = data.get('rarity', 1)
        self.description = data.get('description', '')
        self.effect = data.get('effect', '')
        self.base_price = data.get('base_price', 0)

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'item_type': self.item_type,
            'tier': self.tier,
            'rarity': self.rarity,
            'description': self.description,
            'effect': self.effect,
            'base_price': self.base_price
        }


class WorldDefinition:
    """
    世界定义层核心类
    统一管理地点、势力、人物、世界规则
    从数据库读取数据
    """

    def __init__(self, name: str):
        self.name = name
        self.db = get_database()
        self.character_repo = CharacterRepository(self.db)
        self.location_repo = LocationRepository(self.db)
        self.faction_repo = FactionRepository(self.db)
        self.rules = WorldRules()

        # 内存缓存
        self._characters_cache: List[Character] = []
        self._locations_cache: Dict[str, Location] = {}
        self._factions_cache: List[Faction] = []
        self._load_from_database()

    def _load_from_database(self):
        """从数据库加载所有数据"""
        # 加载人物
        char_data_list = self.character_repo.get_all()
        self._characters_cache = [Character(c) for c in char_data_list]

        # 加载地点
        loc_data_list = self.location_repo.get_all()
        self._locations_cache = {loc['id']: Location(loc) for loc in loc_data_list}

        # 加载势力
        fac_data_list = self.faction_repo.get_all()
        self._factions_cache = [Faction(f) for f in fac_data_list]

    def reload(self):
        """重新从数据库加载数据"""
        self._load_from_database()

    def get_location(self, location_id: str) -> Optional[Location]:
        """获取地点"""
        return self._locations_cache.get(location_id)

    def get_faction(self, faction_id: str) -> Optional[Faction]:
        """获取势力"""
        for faction in self._factions_cache:
            if faction.id == faction_id:
                return faction
        return None

    def get_character(self, character_id: str) -> Optional[Character]:
        """获取人物"""
        for char in self._characters_cache:
            if char.id == character_id:
                return char
        return None

    def get_characters_at_location(self, location_id: str) -> List[Character]:
        """获取某地点的人物"""
        return [c for c in self._characters_cache if c.location == location_id]

    def get_characters_by_faction(self, faction_id: str) -> List[Character]:
        """获取某势力的人物"""
        return [c for c in self._characters_cache if c.faction == faction_id]

    def get_all_locations(self) -> Dict[str, Location]:
        """获取所有地点"""
        return self._locations_cache

    def get_all_factions(self) -> List[Faction]:
        """获取所有势力"""
        return self._factions_cache

    def get_all_characters(self) -> List[Character]:
        """获取所有人物"""
        return self._characters_cache

    def update_character(self, character_id: str, data: Dict) -> bool:
        """更新人物数据"""
        success = self.character_repo.update(character_id, data)
        if success:
            # 更新缓存
            self.reload()
        return success

    def describe(self) -> str:
        """描述整个世界"""
        description = f"【{self.name}】\n"
        description += "=" * 50 + "\n"
        description += "地理位置：坐落于青云山脉脚下，青溪河畔\n"
        description += "特色：修仙与世俗共存的繁华小镇\n"
        description += f"\n【地点】共 {len(self._locations_cache)} 处\n"
        for loc_id, location in self._locations_cache.items():
            description += f"  • {location.name}\n"
        description += f"\n【势力】共 {len(self._factions_cache)} 个\n"
        for faction in self._factions_cache:
            description += f"  • {faction.name}\n"
        description += f"\n【人物】共 {len(self._characters_cache)} 位\n"
        for char in self._characters_cache[:5]:
            description += f"  • {char.name}\n"
        if len(self._characters_cache) > 5:
            description += f"  ... 及其他 {len(self._characters_cache) - 5} 位\n"
        return description
