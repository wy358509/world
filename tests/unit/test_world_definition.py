"""
世界定义层单元测试
World Definition Layer Unit Tests
测试地点、势力、人物系统和世界规则的正确性
"""
import pytest


# ============================================================
# 地点系统测试
# ============================================================

class TestLocations:
    """地点系统测试类"""

    def test_locations_count(self, world_definition):
        """
        测试地点数量正确
        
        验证默认创建的地点数量为15个
        """
        all_locations = world_definition.get_all_locations()
        assert len(all_locations) == 15, f"期望15个地点，实际有{len(all_locations)}个"

    def test_location_data_structure(self, world_definition):
        """
        测试地点数据结构正确
        
        验证地点包含必要的属性：name, type, description
        """
        # 获取一个已知地点进行测试
        location = world_definition.get_location("town_center")
        
        assert location is not None, "地点 'town_center' 不存在"
        assert hasattr(location, 'name'), "地点缺少 'name' 属性"
        assert hasattr(location, 'location_type'), "地点缺少 'location_type' 属性"
        assert hasattr(location, 'description'), "地点缺少 'description' 属性"
        
        # 验证属性值不为空
        assert location.name == "镇中心广场", f"地点名称不正确，期望'镇中心广场'，实际为'{location.name}'"
        assert location.location_type == "公共区域", f"地点类型不正确，期望'公共区域'，实际为'{location.location_type}'"
        assert len(location.description) > 0, "地点描述不应为空"

    def test_get_location_method(self, world_definition):
        """
        测试地点获取方法 get_location()
        
        验证可以正确获取存在的地点，不存在的地点返回None
        """
        # 测试获取存在的地点
        location = world_definition.get_location("market")
        assert location is not None, "获取存在的地点 'market' 失败"
        assert location.name == "青云集市", f"地点名称不正确，期望'青云集市'，实际为'{location.name}'"
        
        # 测试获取不存在的地点
        non_existent = world_definition.get_location("non_existent_location")
        assert non_existent is None, "获取不存在的地点应返回None"

    def test_location_types(self, world_definition):
        """
        测试地点类型多样性
        
        验证系统中存在不同类型的地点
        """
        all_locations = world_definition.get_all_locations()
        location_types = set(loc.location_type for loc in all_locations.values())
        
        # 验证存在多种地点类型
        assert len(location_types) >= 5, f"地点类型应至少有5种，实际有{len(location_types)}种"


# ============================================================
# 势力系统测试
# ============================================================

class TestFactions:
    """势力系统测试类"""

    def test_factions_count(self, world_definition):
        """
        测试势力数量正确
        
        验证默认创建的势力数量为4个
        """
        all_factions = world_definition.get_all_factions()
        assert len(all_factions) == 4, f"期望4个势力，实际有{len(all_factions)}个"

    def test_faction_data_structure(self, world_definition):
        """
        测试势力数据结构正确
        
        验证势力包含必要的属性：name, leader, description
        """
        # 获取一个已知势力进行测试
        faction = world_definition.get_faction("qingxuan")
        
        assert faction is not None, "势力 'qingxuan' 不存在"
        assert hasattr(faction, 'name'), "势力缺少 'name' 属性"
        assert hasattr(faction, 'leader'), "势力缺少 'leader' 属性"
        assert hasattr(faction, 'description'), "势力缺少 'description' 属性"
        
        # 验证属性值
        assert faction.name == "青玄宗", f"势力名称不正确，期望'青玄宗'，实际为'{faction.name}'"
        assert faction.leader == "玄清真人", f"势力领袖不正确，期望'玄清真人'，实际为'{faction.leader}'"
        assert len(faction.description) > 0, "势力描述不应为空"

    def test_get_faction_method(self, world_definition):
        """
        测试势力获取方法 get_faction()
        
        验证可以正确获取存在的势力，不存在的势力返回None
        """
        # 测试获取存在的势力
        faction = world_definition.get_faction("shen_jia")
        assert faction is not None, "获取存在的势力 'shen_jia' 失败"
        assert faction.name == "沈家商队", f"势力名称不正确，期望'沈家商队'，实际为'{faction.name}'"
        
        # 测试获取不存在的势力
        non_existent = world_definition.get_faction("non_existent_faction")
        assert non_existent is None, "获取不存在的势力应返回None"

    def test_faction_relationships(self, world_definition):
        """
        测试势力关系数据
        
        验证势力之间的关系定义正确
        注：当前数据库设计中势力没有relationships字段，此测试改为验证influence属性
        """
        faction = world_definition.get_faction("qingxuan")
        assert hasattr(faction, 'influence'), "势力缺少 'influence' 属性"
        assert isinstance(faction.influence, int), "势力影响力应为整数类型"
        
        # 验证青玄宗的影响力
        assert faction.influence >= 5, f"青玄宗影响力应至少为5，实际为{faction.influence}"


# ============================================================
# 人物系统测试
# ============================================================

class TestCharacters:
    """人物系统测试类"""

    def test_characters_count(self, world_definition):
        """
        测试人物数量正确
        
        验证默认创建的人物数量为11个
        """
        all_characters = world_definition.get_all_characters()
        assert len(all_characters) == 11, f"期望11个人物，实际有{len(all_characters)}个"

    def test_character_data_structure(self, world_definition):
        """
        测试人物数据结构正确
        
        验证人物包含必要的属性：name, age, gender, cultivation_level
        """
        # 获取一个已知人物进行测试
        character = world_definition.get_character("xuanyuan_qing")
        
        assert character is not None, "人物 'xuanyuan_qing' 不存在"
        assert hasattr(character, 'name'), "人物缺少 'name' 属性"
        assert hasattr(character, 'age'), "人物缺少 'age' 属性"
        assert hasattr(character, 'gender'), "人物缺少 'gender' 属性"
        assert hasattr(character, 'cultivation_level'), "人物缺少 'cultivation_level' 属性"
        
        # 验证属性值
        assert character.name == "轩辕清", f"人物名称不正确，期望'轩辕清'，实际为'{character.name}'"
        assert character.age == 18, f"人物年龄不正确，期望18，实际为{character.age}"
        assert character.gender == "女", f"人物性别不正确，期望'女'，实际为'{character.gender}'"
        assert character.cultivation_level == "炼气期", f"人物境界不正确，期望'炼气期'，实际为'{character.cultivation_level}'"
        assert character.cultivation_layer == 7, f"人物境界层数不正确，期望7层，实际为{character.cultivation_layer}层"

    def test_get_character_method(self, world_definition):
        """
        测试人物获取方法 get_character()
        
        验证可以正确获取存在的人物，不存在的人物返回None
        """
        # 测试获取存在的人物
        character = world_definition.get_character("lin_chen")
        assert character is not None, "获取存在的人物 'lin_chen' 失败"
        assert character.name == "林辰", f"人物名称不正确，期望'林辰'，实际为'{character.name}'"
        
        # 测试获取不存在的人物
        non_existent = world_definition.get_character("non_existent_character")
        assert non_existent is None, "获取不存在的人物应返回None"

    def test_get_characters_at_location_method(self, world_definition):
        """
        测试人物位置查询方法 get_characters_at_location()
        
        验证可以正确获取指定地点的人物列表
        """
        # 测试获取有人物的地点
        characters_at_guild = world_definition.get_characters_at_location("guild")
        assert isinstance(characters_at_guild, list), "返回结果应为列表类型"
        assert len(characters_at_guild) > 0, "修仙者公会应有人物"
        
        # 验证人物确实在该地点
        for char in characters_at_guild:
            assert char.location == "guild", f"人物 {char.name} 的位置应为 'guild'，实际为 '{char.location}'"
        
        # 测试获取无人物的地点
        characters_at_spirit_garden = world_definition.get_characters_at_location("spirit_garden")
        assert isinstance(characters_at_spirit_garden, list), "返回结果应为列表类型"
        assert len(characters_at_spirit_garden) == 0, "灵花园应无人物"

    def test_character_faction_association(self, world_definition):
        """
        测试人物与势力的关联
        
        验证人物正确关联到其所属势力
        """
        # 测试青玄宗弟子
        character = world_definition.get_character("xuanyuan_qing")
        assert character.faction == "qingxuan", f"轩辕清应属于青玄宗，实际属于'{character.faction}'"
        
        # 测试沈家成员
        character = world_definition.get_character("shen_wancai")
        assert character.faction == "shen_jia", f"沈万财应属于沈家商队，实际属于'{character.faction}'"
        
        # 测试无势力人物
        character = world_definition.get_character("li_tiezhu")
        assert character.faction == "", f"李铁柱应无势力，实际属于'{character.faction}'"


# ============================================================
# 世界规则计算测试
# ============================================================

class TestWorldRules:
    """世界规则计算测试类"""

    def test_get_season_method(self, world_rules):
        """
        测试 get_season() 方法返回正确季节
        
        验证根据月份返回正确的季节
        """
        # 测试春季（1-3月）
        assert world_rules.get_season(1) == "春", "1月应为春季"
        assert world_rules.get_season(2) == "春", "2月应为春季"
        assert world_rules.get_season(3) == "春", "3月应为春季"
        
        # 测试夏季（4-6月）
        assert world_rules.get_season(4) == "夏", "4月应为夏季"
        assert world_rules.get_season(5) == "夏", "5月应为夏季"
        assert world_rules.get_season(6) == "夏", "6月应为夏季"
        
        # 测试秋季（7-9月）
        assert world_rules.get_season(7) == "秋", "7月应为秋季"
        assert world_rules.get_season(8) == "秋", "8月应为秋季"
        assert world_rules.get_season(9) == "秋", "9月应为秋季"
        
        # 测试冬季（10-12月）
        assert world_rules.get_season(10) == "冬", "10月应为冬季"
        assert world_rules.get_season(11) == "冬", "11月应为冬季"
        assert world_rules.get_season(12) == "冬", "12月应为冬季"

    def test_get_time_period_method(self, world_rules):
        """
        测试 get_time_period() 方法返回正确时辰
        
        验证根据小时返回正确的时辰
        """
        # 测试子时（23时、0时）
        assert world_rules.get_time_period(23) == "子时", "23时应为子时"
        assert world_rules.get_time_period(0) == "子时", "0时应为子时"
        
        # 测试卯时（5-6时）
        assert world_rules.get_time_period(5) == "卯时", "5时应为卯时"
        assert world_rules.get_time_period(6) == "卯时", "6时应为卯时"
        
        # 测试午时（11-12时）
        assert world_rules.get_time_period(11) == "午时", "11时应为午时"
        assert world_rules.get_time_period(12) == "午时", "12时应为午时"
        
        # 测试辰时（7-8时）
        assert world_rules.get_time_period(7) == "辰时", "7时应为辰时"
        assert world_rules.get_time_period(8) == "辰时", "8时应为辰时"

    def test_get_cultivation_level_for_age_method(self, world_rules):
        """
        测试 get_cultivation_level_for_age() 方法返回正确境界
        
        验证根据年龄返回正确的修为境界
        """
        # 测试炼气期（年龄 < 20）
        assert world_rules.get_cultivation_level_for_age(10) == "炼气期", "10岁应为炼气期"
        assert world_rules.get_cultivation_level_for_age(19) == "炼气期", "19岁应为炼气期"
        
        # 测试筑基期（20 <= 年龄 < 50）
        assert world_rules.get_cultivation_level_for_age(20) == "筑基期", "20岁应为筑基期"
        assert world_rules.get_cultivation_level_for_age(49) == "筑基期", "49岁应为筑基期"
        
        # 测试金丹期（50 <= 年龄 < 150）
        assert world_rules.get_cultivation_level_for_age(50) == "金丹期", "50岁应为金丹期"
        assert world_rules.get_cultivation_level_for_age(149) == "金丹期", "149岁应为金丹期"
        
        # 测试元婴期（150 <= 年龄 < 400）
        assert world_rules.get_cultivation_level_for_age(150) == "元婴期", "150岁应为元婴期"
        assert world_rules.get_cultivation_level_for_age(399) == "元婴期", "399岁应为元婴期"
        
        # 测试化神期（年龄 >= 400）
        assert world_rules.get_cultivation_level_for_age(400) == "化神期", "400岁应为化神期"
        assert world_rules.get_cultivation_level_for_age(1000) == "化神期", "1000岁应为化神期"

    def test_cultivation_levels_definition(self, world_rules):
        """
        测试修为等级定义完整性
        
        验证所有修为等级都有完整的定义
        """
        expected_levels = ["炼气期", "筑基期", "金丹期", "元婴期", "化神期"]
        
        for level in expected_levels:
            assert level in world_rules.cultivation_levels, f"缺少修为等级定义: {level}"
            assert "min_age" in world_rules.cultivation_levels[level], f"{level} 缺少 min_age 定义"
            assert "max_layer" in world_rules.cultivation_levels[level], f"{level} 缺少 max_layer 定义"
        
        # 验证寿命系统定义
        assert hasattr(world_rules, 'lifespan_rules'), "缺少寿命系统定义"
        for level in expected_levels:
            assert level in world_rules.lifespan_rules, f"缺少寿命规则定义: {level}"
            assert "base_min" in world_rules.lifespan_rules[level], f"{level} 缺少 base_min 定义"
            assert "base_max" in world_rules.lifespan_rules[level], f"{level} 缺少 base_max 定义"
            assert "extended_max" in world_rules.lifespan_rules[level], f"{level} 缺少 extended_max 定义"

    def test_seasons_definition(self, world_rules):
        """
        测试季节定义完整性
        
        验证所有月份都有对应的季节定义
        """
        # 验证1-12月都有季节定义
        for month in range(1, 13):
            season = world_rules.get_season(month)
            assert season in ["春", "夏", "秋", "冬"], f"{month}月的季节定义不正确: {season}"

    def test_time_periods_definition(self, world_rules):
        """
        测试时辰定义完整性
        
        验证所有小时都有对应的时辰定义
        """
        # 验证0-23时都有时辰定义
        expected_periods = ["子时", "丑时", "寅时", "卯时", "辰时", "巳时", 
                           "午时", "未时", "申时", "酉时", "戌时", "亥时"]
        
        for hour in range(24):
            period = world_rules.get_time_period(hour)
            assert period in expected_periods, f"{hour}时的时辰定义不正确: {period}"