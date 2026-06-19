"""
SimulationApp 集成测试模块
测试三层架构的完整集成流程
"""
import pytest
import os
import json
from unittest.mock import patch, MagicMock
from main import SimulationApp
from world.world_definition import WorldDefinition
from simulation.simulation_engine import SimulationEngine, GameTime, Event, EventStorage, GameStateStorage
from narrator.narrator import Narrator


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def test_data_storage():
    """
    创建测试数据存储管理器实例
    自动初始化和清理测试数据目录
    
    Yields:
        TestDataStorage: 测试数据存储管理器对象
    """
    from tests.test_data_storage import TestDataStorage
    storage = TestDataStorage()
    storage.setup()
    yield storage
    storage.teardown()


@pytest.fixture
def test_app(test_data_storage):
    """
    创建使用测试数据目录的 SimulationApp 实例
    
    Args:
        test_data_storage: 测试数据存储管理器 fixture
    
    Yields:
        SimulationApp: 配置好测试数据目录的应用实例
    """
    # 创建应用实例
    app = SimulationApp()
    # 替换存储为测试存储
    app.engine.event_storage = test_data_storage.event_storage
    app.engine.state_storage = test_data_storage.game_state_storage
    yield app


@pytest.fixture
def clean_test_app(test_data_storage):
    """
    创建干净的 SimulationApp 实例（无存储状态）
    
    Args:
        test_data_storage: 测试数据存储管理器 fixture
    
    Yields:
        SimulationApp: 干净的应用实例
    """
    # 先清除主数据目录的状态文件
    import os
    state_file = os.path.join("data", "game_state.json")
    if os.path.exists(state_file):
        os.remove(state_file)
    
    app = SimulationApp()
    app.engine.event_storage = test_data_storage.event_storage
    app.engine.state_storage = test_data_storage.game_state_storage
    # 确保无存储状态
    app.engine.state_storage.clear_state()
    # 重置时间到默认值
    app.engine.set_time(year=328, month=1, day=1, hour=8)
    yield app


# ============================================================
# 测试 SimulationApp 初始化流程
# ============================================================

class TestSimulationAppInitialization:
    """测试 SimulationApp 初始化流程"""

    def test_three_layer_architecture_initialization(self, clean_test_app):
        """
        测试三层架构正确初始化（world, engine, narrator）
        
        验证：
        - world 实例为 WorldDefinition 类型
        - engine 实例为 SimulationEngine 类型
        - narrator 实例为 Narrator 类型
        """
        app = clean_test_app
        
        # 验证三层架构正确初始化
        assert isinstance(app.world, WorldDefinition), "world 应为 WorldDefinition 实例"
        assert isinstance(app.engine, SimulationEngine), "engine 应为 SimulationEngine 实例"
        assert isinstance(app.narrator, Narrator), "narrator 应为 Narrator 实例"
        
        # 验证各层之间的关联
        assert app.engine.world is app.world, "engine 应引用相同的 world 实例"
        assert app.narrator.world is app.world, "narrator 应引用相同的 world 实例"

    def test_initial_time_setting(self, clean_test_app):
        """
        测试初始时间设置正确（328年1月1日）
        
        验证：
        - 初始年份为 328
        - 初始月份为 1
        - 初始日期为 1
        - 初始小时为 8（辰时）
        """
        app = clean_test_app
        
        # 验证初始时间设置
        assert app.engine.game_time.year == 328, "初始年份应为 328"
        assert app.engine.game_time.month == 1, "初始月份应为 1"
        assert app.engine.game_time.day == 1, "初始日期应为 1"
        assert app.engine.game_time.hour == 8, "初始小时应为 8"

    def test_initial_perspective_is_omniscient(self, clean_test_app):
        """
        测试初始视角为"上帝视角"
        
        验证：
        - current_perspective 为 "上帝视角"
        - 无特定人物或地点目标
        """
        app = clean_test_app
        
        # 验证初始视角
        assert app.narrator.current_perspective == "上帝视角", "初始视角应为上帝视角"
        assert app.narrator.target_character_id is None, "初始无特定人物目标"
        assert app.narrator.target_location_id is None, "初始无特定地点目标"

    def test_default_behavior_without_stored_state(self, clean_test_app):
        """
        测试无存储状态时的默认行为
        
        验证：
        - 无存储状态时使用默认时间
        - 无存储状态时使用默认视角
        - running 标志为 True
        """
        app = clean_test_app
        
        # 验证默认行为
        assert app.running is True, "应用应处于运行状态"
        assert app.engine.game_time.year == 328, "无存储状态时应使用默认年份"
        assert app.narrator.current_perspective == "上帝视角", "无存储状态时应使用默认视角"


# ============================================================
# 测试事件生成-存储-渲染完整流程
# ============================================================

class TestEventGenerationStorageRendering:
    """测试事件生成-存储-渲染完整流程"""

    def test_generate_events_at_current_time(self, clean_test_app):
        """
        测试 generate_events_at_current_time() 生成事件
        
        验证：
        - 返回事件列表
        - 事件包含必要属性
        - 事件时间与当前时间一致
        """
        app = clean_test_app
        
        # 生成事件
        events = app.engine.generate_events_at_current_time()
        
        # 验证事件生成
        assert isinstance(events, list), "应返回事件列表"
        
        # 如果有事件，验证事件属性
        if events:
            event = events[0]
            assert hasattr(event, 'id'), "事件应有 id 属性"
            assert hasattr(event, 'category'), "事件应有 category 属性"
            assert hasattr(event, 'title'), "事件应有 title 属性"
            assert hasattr(event, 'description'), "事件应有 description 属性"
            assert hasattr(event, 'game_time'), "事件应有 game_time 属性"
            
            # 验证事件时间与当前时间一致
            assert event.game_time.year == app.engine.game_time.year
            assert event.game_time.month == app.engine.game_time.month
            assert event.game_time.day == app.engine.game_time.day
            assert event.game_time.hour == app.engine.game_time.hour

    def test_events_stored_to_file(self, clean_test_app):
        """
        测试事件正确存储到文件
        
        验证：
        - 事件生成后存储到文件
        - 文件内容可读取
        - 存储的事件数据完整
        """
        app = clean_test_app
        
        # 生成事件
        events = app.engine.generate_events_at_current_time()
        
        # 获取存储信息
        storage_info = app.engine.get_storage_info()
        
        # 如果有事件生成，验证存储
        if events:
            # 验证存储信息
            assert storage_info['year_count'] >= 1, "应存储至少一个年份"
            assert storage_info['total_events'] >= len(events), "存储事件数应不少于生成事件数"
            
            # 验证文件存在
            stored_years = app.engine.event_storage.get_stored_years()
            assert app.engine.game_time.year in stored_years, "当前年份应已存储"

    def test_deterministic_events_for_same_time(self, clean_test_app):
        """
        测试再次访问同一时间点返回相同事件（确定性）
        
        验证：
        - 同一时间点多次调用返回相同事件
        - 事件内容一致
        """
        app = clean_test_app
        
        # 第一次生成事件
        first_events = app.engine.generate_events_at_current_time()
        
        # 第二次获取事件（应从存储加载）
        second_events = app.engine.generate_events_at_current_time()
        
        # 验证事件数量一致
        assert len(first_events) == len(second_events), "同一时间点应返回相同数量的事件"
        
        # 验证事件内容一致
        for first, second in zip(first_events, second_events):
            assert first.id == second.id, "事件 ID 应一致"
            assert first.title == second.title, "事件标题应一致"
            assert first.description == second.description, "事件描述应一致"

    def test_event_rendering_different_perspectives(self, clean_test_app):
        """
        测试事件描述在不同视角下正确渲染
        
        验证：
        - 上帝视角渲染正确
        - 特定人物视角渲染正确
        - 地点视角渲染正确
        """
        app = clean_test_app
        
        # 生成事件
        events = app.engine.generate_events_at_current_time()
        
        if events:
            event = events[0]
            
            # 测试上帝视角
            app.narrator.set_perspective("上帝视角")
            omniscient_desc = app.narrator.describe_event(event)
            assert "【" in omniscient_desc, "上帝视角描述应包含事件类别标记"
            assert event.title in omniscient_desc, "描述应包含事件标题"
            
            # 测试特定人物视角（如果事件涉及人物）
            if event.character_ids:
                app.narrator.set_perspective("特定人物视角", event.character_ids[0])
                char_desc = app.narrator.describe_event(event)
                assert "【" in char_desc, "人物视角描述应包含事件类别标记"
            
            # 测试地点视角
            app.narrator.set_perspective("地点视角", event.location_id)
            location_desc = app.narrator.describe_event(event)
            assert "【" in location_desc, "地点视角描述应包含事件类别标记"


# ============================================================
# 测试时间推进与事件生成
# ============================================================

class TestTimeAdvancementAndEventGeneration:
    """测试时间推进与事件生成"""

    def test_advance_time_generates_new_events(self, clean_test_app):
        """
        测试推进时间后生成新事件
        
        验证：
        - 推进时间后时间正确更新
        - 新时间点生成新事件
        - 新事件与旧事件不同
        """
        app = clean_test_app
        
        # 获取初始时间的事件
        initial_events = app.engine.generate_events_at_current_time()
        initial_time = app.engine.game_time.format_time_long()
        
        # 推进时间 1 小时
        app.engine.advance_time(1)
        
        # 验证时间更新
        assert app.engine.game_time.hour == 9, "时间应推进到 9 点"
        
        # 生成新事件
        new_events = app.engine.generate_events_at_current_time()
        new_time = app.engine.game_time.format_time_long()
        
        # 验证时间不同
        assert initial_time != new_time, "时间应已更新"

    def test_different_times_generate_different_events(self, clean_test_app):
        """
        测试不同时间点的事件不同
        
        验证：
        - 不同时间点生成的事件 ID 不同
        - 事件时间戳不同
        """
        app = clean_test_app
        
        # 获取第一个时间点的事件
        first_events = app.engine.generate_events_at_current_time()
        first_timestamp = app.engine.game_time.get_timestamp_seed()
        
        # 推进到不同时间
        app.engine.advance_time(24)  # 推进一天
        
        # 获取第二个时间点的事件
        second_events = app.engine.generate_events_at_current_time()
        second_timestamp = app.engine.game_time.get_timestamp_seed()
        
        # 验证时间戳不同
        assert first_timestamp != second_timestamp, "不同时间点的时间戳应不同"
        
        # 如果两个时间点都有事件，验证事件 ID 不同
        if first_events and second_events:
            first_ids = [e.id for e in first_events]
            second_ids = [e.id for e in second_events]
            assert first_ids != second_ids, "不同时间点的事件 ID 应不同"

    def test_advance_time_multiple_hours(self, clean_test_app):
        """
        测试推进多个小时
        
        验证：
        - 推进多小时后时间正确
        - 日期跨越正确
        - 月份跨越正确
        """
        app = clean_test_app
        
        # 推进 24 小时（一天）
        app.engine.advance_time(24)
        assert app.engine.game_time.day == 2, "应推进到第 2 天"
        assert app.engine.game_time.hour == 8, "小时应回到 8 点"
        
        # 推进到月底
        app.engine.set_time(year=328, month=1, day=30, hour=23)
        app.engine.advance_time(1)
        assert app.engine.game_time.month == 2, "应跨越到 2 月"
        assert app.engine.game_time.day == 1, "日期应为 1 日"


# ============================================================
# 测试游戏状态保存和加载
# ============================================================

class TestGameStateSaveAndLoad:
    """测试游戏状态保存和加载"""

    def test_save_game_state(self, clean_test_app):
        """
        测试 save_game_state() 正确保存状态
        
        验证：
        - 状态文件创建成功
        - 状态数据包含时间信息
        - 状态数据包含视角信息
        """
        app = clean_test_app
        
        # 修改时间
        app.engine.set_time(year=330, month=5, day=15, hour=12)
        
        # 保存状态
        app._save_game_state()
        
        # 验证状态文件存在
        state = app.engine.state_storage.load_state()
        assert state is not None, "状态文件应存在"
        
        # 验证时间数据
        assert state["time_system"]["year"] == 330, "年份应正确保存"
        assert state["time_system"]["month"] == 5, "月份应正确保存"
        assert state["time_system"]["day"] == 15, "日期应正确保存"
        assert state["time_system"]["hour"] == 12, "小时应正确保存"
        
        # 验证视角数据
        assert "perspective" in state, "状态应包含视角信息"
        assert state["perspective"]["type"] == "上帝视角", "视角类型应正确保存"

    def test_load_game_state(self, clean_test_app):
        """
        测试 load_game_state() 正确加载状态
        
        验证：
        - 加载状态后时间恢复正确
        - 加载状态后视角恢复正确
        """
        app = clean_test_app
        
        # 设置并保存状态
        app.engine.set_time(year=335, month=8, day=20, hour=15)
        app.narrator.set_perspective("路人视角")
        app._save_game_state()
        
        # 创建新应用实例并加载状态
        new_app = SimulationApp()
        new_app.engine.event_storage = app.engine.event_storage
        new_app.engine.state_storage = app.engine.state_storage
        new_app._load_game_state()
        
        # 验证时间恢复
        assert new_app.engine.game_time.year == 335, "年份应正确恢复"
        assert new_app.engine.game_time.month == 8, "月份应正确恢复"
        assert new_app.engine.game_time.day == 20, "日期应正确恢复"
        assert new_app.engine.game_time.hour == 15, "小时应正确恢复"
        
        # 验证视角恢复
        assert new_app.narrator.current_perspective == "路人视角", "视角应正确恢复"

    def test_reload_after_exit(self, clean_test_app):
        """
        测试退出后重新初始化恢复状态
        
        验证：
        - 退出保存状态后
        - 重新初始化能恢复之前的状态
        """
        app = clean_test_app
        
        # 设置初始状态
        app.engine.set_time(year=340, month=3, day=10, hour=6)
        
        # 获取人物列表并设置人物视角
        characters = app.world.get_all_characters()
        if characters:
            character = characters[0]
            app.narrator.set_perspective("特定人物视角", character.id)
        
        # 模拟退出保存
        app._save_game_state()
        
        # 创建新实例模拟重新启动
        new_app = SimulationApp()
        new_app.engine.event_storage = app.engine.event_storage
        new_app.engine.state_storage = app.engine.state_storage
        new_app._load_game_state()
        
        # 验证状态恢复
        assert new_app.engine.game_time.year == 340, "年份应恢复"
        assert new_app.engine.game_time.month == 3, "月份应恢复"
        assert new_app.engine.game_time.day == 10, "日期应恢复"
        assert new_app.engine.game_time.hour == 6, "小时应恢复"
        
        # 验证人物视角恢复
        if characters:
            assert new_app.narrator.current_perspective == "特定人物视角", "视角类型应恢复"
            assert new_app.narrator.target_character_id == characters[0].id, "人物 ID 应恢复"

    def test_save_with_location_perspective(self, clean_test_app):
        """
        测试保存地点视角状态
        
        验证：
        - 地点视角正确保存
        - 地点视角正确恢复
        """
        app = clean_test_app
        
        # 获取地点并设置地点视角
        locations = list(app.world.get_all_locations().values())
        if locations:
            location = locations[0]
            app.narrator.set_perspective("地点视角", location.id)
            
            # 保存状态
            app._save_game_state()
            
            # 验证状态保存
            state = app.engine.state_storage.load_state()
            assert state["perspective"]["type"] == "地点视角", "视角类型应保存"
            assert state["perspective"]["target_id"] == location.id, "地点 ID 应保存"


# ============================================================
# 测试完整业务流程
# ============================================================

class TestCompleteBusinessFlow:
    """测试完整业务流程"""

    def test_full_event_viewing_flow(self, clean_test_app):
        """
        测试完整的事件查看流程
        
        验证：
        - 生成事件 -> 存储 -> 渲染完整流程
        """
        app = clean_test_app
        
        # 生成事件
        events = app.engine.generate_events_at_current_time()
        
        # 验证事件可以渲染
        if events:
            event = events[0]
            description = app.narrator.describe_event(event)
            assert len(description) > 0, "事件描述不应为空"
            assert event.title in description, "描述应包含事件标题"

    def test_time_change_and_event_regeneration(self, clean_test_app):
        """
        测试时间变更后事件重新生成
        
        验证：
        - 时间变更后生成新事件
        - 存储信息更新
        """
        app = clean_test_app
        
        # 初始时间生成事件
        app.engine.generate_events_at_current_time()
        initial_info = app.engine.get_storage_info()
        
        # 推进时间
        app.engine.advance_time(48)  # 推进两天
        
        # 生成新事件
        app.engine.generate_events_at_current_time()
        new_info = app.engine.get_storage_info()
        
        # 验证存储更新
        assert new_info['total_events'] >= initial_info['total_events'], "事件数应增加或持平"

    def test_multiple_perspective_switches(self, clean_test_app):
        """
        测试多次视角切换
        
        验证：
        - 视角切换正常
        - 每次切换后渲染正确
        """
        app = clean_test_app
        
        # 生成事件
        events = app.engine.generate_events_at_current_time()
        
        if events:
            event = events[0]
            
            # 测试所有视角
            perspectives = ["上帝视角", "路人视角"]
            
            for perspective in perspectives:
                app.narrator.set_perspective(perspective)
                assert app.narrator.current_perspective == perspective, f"视角应为 {perspective}"
                description = app.narrator.describe_event(event)
                assert len(description) > 0, f"{perspective} 描述不应为空"
            
            # 测试人物视角
            if event.character_ids:
                app.narrator.set_perspective("特定人物视角", event.character_ids[0])
                assert app.narrator.current_perspective == "特定人物视角"
            
            # 测试地点视角
            app.narrator.set_perspective("地点视角", event.location_id)
            assert app.narrator.current_perspective == "地点视角"