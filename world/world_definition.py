"""
世界定义层 - World Definition Layer
定义仙侠世界的基本元素：地点、势力、人物、世界规则、货币系统
"""
from typing import Dict, List, Optional
from .locations import TownLocations, create_default_locations
from .factions import TownFactions, create_default_factions
from .characters import TownCharacters, create_default_characters
from .currency import CurrencySystem, create_default_currency_system


class WorldRules:
    """世界规则定义"""

    def __init__(self):
        self.cultivation_levels = {
            "炼气期": {"min_age": 0, "max_age": 100, "max_layer": 10},
            "筑基期": {"min_age": 30, "max_age": 200, "max_layer": 10},
            "金丹期": {"min_age": 80, "max_age": 500, "max_layer": 10},
            "元婴期": {"min_age": 200, "max_age": 1000, "max_layer": 10},
            "化神期": {"min_age": 500, "max_age": 5000, "max_layer": 10}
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


class WorldDefinition:
    """
    世界定义层核心类
    统一管理地点、势力、人物、世界规则和货币系统
    """

    def __init__(self, name: str):
        self.name = name
        self.locations: TownLocations = create_default_locations()
        self.factions: TownFactions = create_default_factions()
        self.characters: TownCharacters = create_default_characters()
        self.rules: WorldRules = WorldRules()
        self.currency_system: CurrencySystem = create_default_currency_system()

    def get_location(self, location_id: str):
        """获取地点"""
        return self.locations.get_location(location_id)

    def get_faction(self, faction_id: str):
        """获取势力"""
        return self.factions.get_faction(faction_id)

    def get_character(self, character_id: str):
        """获取人物"""
        return self.characters.get_character(character_id)

    def get_characters_at_location(self, location_id: str):
        """获取某地点的人物"""
        return self.characters.get_characters_at_location(location_id)

    def get_all_locations(self) -> Dict[str, any]:
        """获取所有地点"""
        return self.locations.locations

    def get_all_factions(self) -> List:
        """获取所有势力"""
        return self.factions.get_all_factions()

    def get_all_characters(self) -> List:
        """获取所有人物"""
        return self.characters.get_all_characters()

    def describe(self) -> str:
        """描述整个世界"""
        description = f"【{self.name}】\n"
        description += "=" * 50 + "\n"
        description += "地理位置：坐落于青云山脉脚下，青溪河畔\n"
        description += "特色：修仙与世俗共存的繁华小镇\n"
        description += f"\n【地点】共 {len(self.locations.locations)} 处\n"
        for loc_id, location in self.locations.locations.items():
            description += f"  • {location.name}\n"
        description += f"\n【势力】共 {len(self.factions.get_all_factions())} 个\n"
        for faction in self.factions.get_all_factions():
            description += f"  • {faction.name}\n"
        description += f"\n【人物】共 {len(self.characters.get_all_characters())} 位\n"
        for char in self.characters.get_all_characters()[:5]:
            description += f"  • {char.name}\n"
        if len(self.characters.get_all_characters()) > 5:
            description += f"  ... 及其他 {len(self.characters.get_all_characters()) - 5} 位\n"
        return description
