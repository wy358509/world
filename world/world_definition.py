"""
世界定义层 - World Definition Layer
定义仙侠世界的基本元素：地点、势力、人物、职业、世界规则、货币系统
支持从数据库读取数据
"""
from typing import Dict, List, Optional
from database import (
    get_database,
    CharacterRepository,
    LocationRepository,
    FactionRepository,
    ProfessionRepository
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
        self.profession_level = data.get('profession_level', 1)  # 职业等级（1-5）
        self.profession_experience = data.get('profession_experience', 0)  # 职业经验（0-100）
        self.relationships = data.get('relationships', {})
        self.status = data.get('status', 'normal')
        self.spirit_root = data.get('spirit_root', '五灵根')
        self.cultivation_progress = data.get('cultivation_progress', 0)
        self.personality_moral = data.get('personality_moral', '中立')
        self.personality_order = data.get('personality_order', '中立')
        self.lifespan = data.get('lifespan', 0)  # 总寿命（年）
        self.lifespan_extended = data.get('lifespan_extended', False)  # 是否已延寿
        
        # 突破所需物品（丹药、机缘等）
        breakthrough_items = data.get('breakthrough_items', [])
        if isinstance(breakthrough_items, str):
            try:
                import json
                breakthrough_items = json.loads(breakthrough_items)
            except:
                breakthrough_items = []
        self.breakthrough_items = breakthrough_items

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
            'profession_level': self.profession_level,
            'profession_experience': self.profession_experience,
            'relationships': self.relationships,
            'status': self.status,
            'spirit_root': self.spirit_root,
            'cultivation_progress': self.cultivation_progress,
            'personality_moral': self.personality_moral,
            'personality_order': self.personality_order,
            'lifespan': self.lifespan,
            'lifespan_extended': self.lifespan_extended,
            'breakthrough_items': self.breakthrough_items
        }
    
    def get_profession_level_name(self) -> str:
        """获取职业等级名称"""
        level_names = {
            1: "学徒",
            2: "熟练",
            3: "精通",
            4: "大师",
            5: "宗师"
        }
        return level_names.get(self.profession_level, "学徒")
    
    def can_promote_profession(self) -> bool:
        """检查是否可以职业晋级"""
        return self.profession_experience >= 100 and self.profession_level < 5
    
    def add_profession_experience(self, amount: int):
        """增加职业经验"""
        self.profession_experience += amount
        if self.profession_experience > 100:
            self.profession_experience = 100
    
    def promote_profession(self):
        """职业晋级"""
        if self.can_promote_profession():
            self.profession_level += 1
            self.profession_experience = 0
            return True
        return False
    
    def has_breakthrough_item(self, item_name: str) -> bool:
        """检查是否拥有突破物品"""
        return item_name in self.breakthrough_items
    
    def add_breakthrough_item(self, item_name: str):
        """添加突破物品"""
        if item_name not in self.breakthrough_items:
            self.breakthrough_items.append(item_name)
    
    def remove_breakthrough_item(self, item_name: str):
        """移除突破物品"""
        if item_name in self.breakthrough_items:
            self.breakthrough_items.remove(item_name)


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


class Profession:
    """职业数据模型（数据库映射）"""

    def __init__(self, data: Dict):
        self.id = data.get('id', '')
        self.name = data.get('name', '')
        self.category = data.get('category', '普通职业')
        self.description = data.get('description', '')
        # 可能活动列表
        possible_activities = data.get('possible_activities', [])
        if isinstance(possible_activities, str):
            try:
                import json
                possible_activities = json.loads(possible_activities)
            except:
                possible_activities = []
        self.possible_activities = possible_activities
        # 可能地点列表
        possible_locations = data.get('possible_locations', [])
        if isinstance(possible_locations, str):
            try:
                import json
                possible_locations = json.loads(possible_locations)
            except:
                possible_locations = []
        self.possible_locations = possible_locations
        self.monthly_income_min = data.get('monthly_income_min', 0)
        self.monthly_income_max = data.get('monthly_income_max', 0)
        self.work_hours_start = data.get('work_hours_start', 6)
        self.work_hours_end = data.get('work_hours_end', 18)
        # 居住范围
        residence_areas = data.get('residence_areas', [])
        if isinstance(residence_areas, str):
            try:
                import json
                residence_areas = json.loads(residence_areas)
            except:
                residence_areas = []
        self.residence_areas = residence_areas
        # 基础属性需求
        base_stats = data.get('base_stats_requirement', {})
        if isinstance(base_stats, str):
            try:
                import json
                base_stats = json.loads(base_stats)
            except:
                base_stats = {}
        self.base_stats_requirement = base_stats

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'description': self.description,
            'possible_activities': self.possible_activities,
            'possible_locations': self.possible_locations,
            'monthly_income_min': self.monthly_income_min,
            'monthly_income_max': self.monthly_income_max,
            'work_hours_start': self.work_hours_start,
            'work_hours_end': self.work_hours_end,
            'residence_areas': self.residence_areas,
            'base_stats_requirement': self.base_stats_requirement
        }

    def get_random_activity(self, rng) -> str:
        """获取随机活动"""
        import random
        if not self.possible_activities:
            return "休息"
        return rng.choice(self.possible_activities)

    def get_random_location(self, rng) -> str:
        """获取随机工作地点"""
        if not self.possible_locations:
            return None
        return rng.choice(self.possible_locations)

    def get_monthly_income(self, rng) -> int:
        """获取当月收入"""
        import random
        if self.monthly_income_min == 0 and self.monthly_income_max == 0:
            return 0
        return rng.randint(self.monthly_income_min, self.monthly_income_max)


class Pill:
    """
    丹药数据模型（数据库映射）
    
    用于表示修仙世界中的各种丹药，包括突破丹药、辅助丹药等
    """

    def __init__(self, data: Dict):
        """
        初始化丹药对象
        
        Args:
            data: 丹药数据字典，包含以下字段：
                - id: 丹药唯一标识
                - name: 丹药名称
                - pill_type: 丹药类型（突破丹/辅助丹/疗伤丹等）
                - target_cultivation: 目标修为境界
                - effect: 丹药效果描述
                - description: 丹药详细描述
                - ingredients: 炼制所需材料列表
                - rarity: 稀有度等级（1-5）
                - base_price: 基础价格
                - success_rate: 炼制成功率
        """
        self.id = data.get('id', '')
        self.name = data.get('name', '')
        self.pill_type = data.get('pill_type', '辅助丹')
        self.target_cultivation = data.get('target_cultivation', '')
        self.effect = data.get('effect', '')
        self.description = data.get('description', '')
        # 炼制材料列表
        ingredients = data.get('ingredients', [])
        if isinstance(ingredients, str):
            try:
                import json
                ingredients = json.loads(ingredients)
            except:
                ingredients = []
        self.ingredients = ingredients
        self.rarity = data.get('rarity', 1)
        self.base_price = data.get('base_price', 0)
        self.success_rate = data.get('success_rate', 50)

    def to_dict(self) -> Dict:
        """
        将丹药对象转换为字典
        
        Returns:
            Dict: 包含所有丹药属性的字典
        """
        return {
            'id': self.id,
            'name': self.name,
            'pill_type': self.pill_type,
            'target_cultivation': self.target_cultivation,
            'effect': self.effect,
            'description': self.description,
            'ingredients': self.ingredients,
            'rarity': self.rarity,
            'base_price': self.base_price,
            'success_rate': self.success_rate
        }


class Inventory:
    """
    背包物品数据模型（数据库映射）
    
    用于表示角色背包中的物品记录
    """

    def __init__(self, data: Dict):
        """
        初始化背包物品对象
        
        Args:
            data: 背包物品数据字典，包含以下字段：
                - id: 记录唯一标识（自增）
                - character_id: 所属角色ID
                - item_type: 物品类型（丹药/矿物/物品等）
                - item_id: 物品唯一标识
                - item_name: 物品名称
                - quantity: 物品数量
                - acquired_at: 获取时间戳
        """
        self.id = data.get('id', 0)
        self.character_id = data.get('character_id', '')
        self.item_type = data.get('item_type', '')
        self.item_id = data.get('item_id', '')
        self.item_name = data.get('item_name', '')
        self.quantity = data.get('quantity', 1)
        self.acquired_at = data.get('acquired_at', 0)

    def to_dict(self) -> Dict:
        """
        将背包物品对象转换为字典
        
        Returns:
            Dict: 包含所有背包物品属性的字典
        """
        return {
            'id': self.id,
            'character_id': self.character_id,
            'item_type': self.item_type,
            'item_id': self.item_id,
            'item_name': self.item_name,
            'quantity': self.quantity,
            'acquired_at': self.acquired_at
        }


class Shop:
    """
    商店数据模型（数据库映射）
    
    用于表示修仙世界中的各种商店，如丹药铺、法器店等
    """

    def __init__(self, data: Dict):
        """
        初始化商店对象
        
        Args:
            data: 商店数据字典，包含以下字段：
                - id: 商店唯一标识
                - name: 商店名称
                - location_id: 商店所在地点ID
                - shop_type: 商店类型（丹药铺/法器店/杂货铺等）
                - description: 商店描述
                - items: 出售的物品列表
                - pills: 出售的丹药列表
                - minerals: 出售的矿物列表
        """
        self.id = data.get('id', '')
        self.name = data.get('name', '')
        self.location_id = data.get('location_id', '')
        self.shop_type = data.get('shop_type', 'general')
        self.description = data.get('description', '')
        # 出售物品列表
        items = data.get('items', [])
        if isinstance(items, str):
            try:
                import json
                items = json.loads(items)
            except:
                items = []
        self.items = items
        # 出售丹药列表
        pills = data.get('pills', [])
        if isinstance(pills, str):
            try:
                import json
                pills = json.loads(pills)
            except:
                pills = []
        self.pills = pills
        # 出售矿物列表
        minerals = data.get('minerals', [])
        if isinstance(minerals, str):
            try:
                import json
                minerals = json.loads(minerals)
            except:
                minerals = []
        self.minerals = minerals

    def to_dict(self) -> Dict:
        """
        将商店对象转换为字典
        
        Returns:
            Dict: 包含所有商店属性的字典
        """
        return {
            'id': self.id,
            'name': self.name,
            'location_id': self.location_id,
            'shop_type': self.shop_type,
            'description': self.description,
            'items': self.items,
            'pills': self.pills,
            'minerals': self.minerals
        }


class Task:
    """
    任务数据模型（数据库映射）
    
    用于表示修仙世界中的各种任务，如采集任务、护送任务、战斗任务等
    """

    def __init__(self, data: Dict):
        """
        初始化任务对象
        
        Args:
            data: 任务数据字典，包含以下字段：
                - id: 任务唯一标识
                - name: 任务名称
                - task_type: 任务类型（采集/护送/战斗等）
                - description: 任务描述
                - difficulty: 任务难度等级（1-5）
                - requirements: 任务完成要求
                - rewards: 任务奖励
                - time_limit: 任务时限（小时）
        """
        self.id = data.get('id', '')
        self.name = data.get('name', '')
        self.task_type = data.get('task_type', '采集')
        self.description = data.get('description', '')
        self.difficulty = data.get('difficulty', 1)
        # 任务要求
        requirements = data.get('requirements', {})
        if isinstance(requirements, str):
            try:
                import json
                requirements = json.loads(requirements)
            except:
                requirements = {}
        self.requirements = requirements
        # 任务奖励
        rewards = data.get('rewards', {})
        if isinstance(rewards, str):
            try:
                import json
                rewards = json.loads(rewards)
            except:
                rewards = {}
        self.rewards = rewards
        self.time_limit = data.get('time_limit', 0)

    def to_dict(self) -> Dict:
        """
        将任务对象转换为字典
        
        Returns:
            Dict: 包含所有任务属性的字典
        """
        return {
            'id': self.id,
            'name': self.name,
            'task_type': self.task_type,
            'description': self.description,
            'difficulty': self.difficulty,
            'requirements': self.requirements,
            'rewards': self.rewards,
            'time_limit': self.time_limit
        }


class WorldDefinition:
    """
    世界定义层核心类
    统一管理地点、势力、人物、职业、世界规则
    从数据库读取数据
    """

    def __init__(self, name: str):
        self.name = name
        self.db = get_database()
        self.character_repo = CharacterRepository(self.db)
        self.location_repo = LocationRepository(self.db)
        self.faction_repo = FactionRepository(self.db)
        self.profession_repo = ProfessionRepository(self.db)
        self.rules = WorldRules()

        # 内存缓存
        self._characters_cache: List[Character] = []
        self._locations_cache: Dict[str, Location] = {}
        self._factions_cache: List[Faction] = []
        self._professions_cache: Dict[str, Profession] = {}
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

        # 加载职业
        prof_data_list = self.profession_repo.get_all()
        self._professions_cache = {prof['id']: Profession(prof) for prof in prof_data_list}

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

    def get_profession(self, profession_id: str) -> Optional[Profession]:
        """获取职业"""
        return self._professions_cache.get(profession_id)

    def get_profession_by_name(self, name: str) -> Optional[Profession]:
        """通过名称获取职业"""
        for prof in self._professions_cache.values():
            if prof.name == name:
                return prof
        return None

    def get_all_professions(self) -> Dict[str, Profession]:
        """获取所有职业"""
        return self._professions_cache

    def get_professions_by_category(self, category: str) -> List[Profession]:
        """获取某类别的所有职业"""
        return [p for p in self._professions_cache.values() if p.category == category]

    def get_characters_by_profession(self, profession_id: str) -> List[Character]:
        """获取从事某职业的所有人物"""
        return [c for c in self._characters_cache if c.occupation == profession_id]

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