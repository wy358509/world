"""
时间推演引擎单元测试
测试 GameTime、DeterministicRandom、Event、EventStorage、GameStateStorage 类
"""
import pytest
import os
import json
from simulation.simulation_engine import (
    GameTime,
    DeterministicRandom,
    Event,
    EventStorage,
    GameStateStorage
)


# ============================================================
# GameTime 时间推进测试
# ============================================================

class TestGameTime:
    """GameTime 类测试用例"""

    def test_initial_time_setting(self, game_time):
        """
        测试初始时间设置正确
        
        验证默认构造的 GameTime 实例具有正确的初始值
        """
        assert game_time.year == 328
        assert game_time.month == 1
        assert game_time.day == 1
        assert game_time.hour == 8

    def test_custom_initial_time(self, game_time_custom):
        """
        测试自定义初始时间设置
        
        验证可以正确创建指定时间的 GameTime 实例
        """
        custom_time = game_time_custom(year=350, month=6, day=15, hour=14)
        assert custom_time.year == 350
        assert custom_time.month == 6
        assert custom_time.day == 15
        assert custom_time.hour == 14

    def test_advance_hour_basic(self, game_time):
        """
        测试 advance_hour() 推进1小时
        
        验证小时推进功能正常工作
        """
        initial_hour = game_time.hour
        game_time.advance_hour()
        assert game_time.hour == initial_hour + 1
        assert game_time.day == 1
        assert game_time.month == 1
        assert game_time.year == 328

    def test_advance_hour_cross_day(self, game_time_custom):
        """
        测试 advance_hour() 跨日推进
        
        验证小时推进跨越日期边界时正确更新日期
        """
        # 设置时间为某日23时
        game_time = game_time_custom(year=328, month=1, day=1, hour=23)
        game_time.advance_hour()
        
        assert game_time.hour == 0
        assert game_time.day == 2
        assert game_time.month == 1
        assert game_time.year == 328

    def test_advance_hour_cross_month(self, game_time_custom):
        """
        测试 advance_hour() 跨月推进
        
        验证小时推进跨越月份边界时正确更新月份
        """
        # 设置时间为某月最后一天23时
        game_time = game_time_custom(year=328, month=1, day=30, hour=23)
        game_time.advance_hour()
        
        assert game_time.hour == 0
        assert game_time.day == 1
        assert game_time.month == 2
        assert game_time.year == 328

    def test_advance_hour_cross_year(self, game_time_custom):
        """
        测试 advance_hour() 跨年推进
        
        验证小时推进跨越年份边界时正确更新年份
        """
        # 设置时间为12月30日23时
        game_time = game_time_custom(year=328, month=12, day=30, hour=23)
        game_time.advance_hour()
        
        assert game_time.hour == 0
        assert game_time.day == 1
        assert game_time.month == 1
        assert game_time.year == 329

    def test_advance_day_basic(self, game_time):
        """
        测试 advance_day() 推进1天
        
        验证日期推进功能正常工作
        """
        initial_day = game_time.day
        game_time.advance_day()
        assert game_time.day == initial_day + 1
        assert game_time.month == 1
        assert game_time.year == 328

    def test_advance_day_cross_month(self, game_time_custom):
        """
        测试 advance_day() 跨月推进
        
        验证日期推进跨越月份边界时正确更新月份
        """
        # 设置时间为某月最后一天
        game_time = game_time_custom(year=328, month=1, day=30, hour=8)
        game_time.advance_day()
        
        assert game_time.day == 1
        assert game_time.month == 2
        assert game_time.year == 328

    def test_advance_day_cross_year(self, game_time_custom):
        """
        测试 advance_day() 跨年推进
        
        验证日期推进跨越年份边界时正确更新年份
        """
        # 设置时间为12月最后一天
        game_time = game_time_custom(year=328, month=12, day=30, hour=8)
        game_time.advance_day()
        
        assert game_time.day == 1
        assert game_time.month == 1
        assert game_time.year == 329

    def test_advance_month_basic(self, game_time):
        """
        测试 advance_month() 推进1月
        
        验证月份推进功能正常工作
        """
        initial_month = game_time.month
        game_time.advance_month()
        assert game_time.month == initial_month + 1
        assert game_time.year == 328

    def test_advance_month_cross_year(self, game_time_custom):
        """
        测试 advance_month() 跨年推进
        
        验证月份推进跨越年份边界时正确更新年份
        """
        # 设置时间为12月
        game_time = game_time_custom(year=328, month=12, day=15, hour=8)
        game_time.advance_month()
        
        assert game_time.month == 1
        assert game_time.year == 329

    def test_set_time(self, game_time):
        """
        测试 set_time() 设置具体时间
        
        验证可以正确设置任意时间
        """
        game_time.set_time(year=400, month=7, day=20, hour=15)
        
        assert game_time.year == 400
        assert game_time.month == 7
        assert game_time.day == 20
        assert game_time.hour == 15

    def test_get_timestamp_seed(self, game_time_custom):
        """
        测试 get_timestamp_seed() 返回正确种子值
        
        验证时间戳种子计算公式正确
        公式: year×1000000 + month×10000 + day×100 + hour
        """
        game_time = game_time_custom(year=328, month=1, day=1, hour=8)
        expected_seed = 328 * 1000000 + 1 * 10000 + 1 * 100 + 8
        assert game_time.get_timestamp_seed() == expected_seed

    def test_get_timestamp_seed_different_times(self, game_time_custom):
        """
        测试不同时间产生不同种子值
        
        验证不同时间点产生唯一的时间戳种子
        """
        time1 = game_time_custom(year=328, month=1, day=1, hour=8)
        time2 = game_time_custom(year=328, month=1, day=1, hour=9)
        time3 = game_time_custom(year=329, month=1, day=1, hour=8)
        
        assert time1.get_timestamp_seed() != time2.get_timestamp_seed()
        assert time1.get_timestamp_seed() != time3.get_timestamp_seed()

    def test_format_time_long(self, game_time):
        """
        测试 format_time_long() 格式化输出
        
        验证长时间格式输出正确
        """
        formatted = game_time.format_time_long()
        assert "328年" in formatted
        assert "1月" in formatted
        assert "1日" in formatted
        assert "未时" in formatted  # 8点对应未时（根据 TIME_PERIODS 映射）

    def test_format_time_short(self, game_time):
        """
        测试 format_time_short() 格式化输出
        
        验证短时间格式输出正确
        """
        formatted = game_time.format_time_short()
        assert "328" in formatted
        assert "01" in formatted  # 月份补零
        assert "08" in formatted  # 小时补零

    def test_get_season_spring(self, game_time_custom):
        """
        测试 get_season() 春季判断
        
        验证1-3月返回春季
        """
        for month in [1, 2, 3]:
            game_time = game_time_custom(month=month)
            assert game_time.get_season() == "春"

    def test_get_season_summer(self, game_time_custom):
        """
        测试 get_season() 夏季判断
        
        验证4-6月返回夏季
        """
        for month in [4, 5, 6]:
            game_time = game_time_custom(month=month)
            assert game_time.get_season() == "夏"

    def test_get_season_autumn(self, game_time_custom):
        """
        测试 get_season() 秋季判断
        
        验证7-9月返回秋季
        """
        for month in [7, 8, 9]:
            game_time = game_time_custom(month=month)
            assert game_time.get_season() == "秋"

    def test_get_season_winter(self, game_time_custom):
        """
        测试 get_season() 冬季判断
        
        验证10-12月返回冬季
        """
        for month in [10, 11, 12]:
            game_time = game_time_custom(month=month)
            assert game_time.get_season() == "冬"

    def test_get_time_period(self, game_time_custom):
        """
        测试 get_time_period() 方法
        
        验证时辰计算正确（根据 TIME_PERIODS 映射）
        """
        # 测试几个典型时辰（根据源代码 TIME_PERIODS 定义）
        test_cases = [
            (0, "子时"),
            (4, "卯时"),
            (8, "未时"),   # 8点对应未时
            (12, "亥时"),
            (17, "辰时"),  # 17点对应辰时
        ]
        for hour, expected_period in test_cases:
            game_time = game_time_custom(hour=hour)
            assert game_time.get_time_period() == expected_period

    def test_to_dict(self, game_time):
        """
        测试 to_dict() 方法
        
        验证时间对象正确转换为字典
        """
        time_dict = game_time.to_dict()
        
        assert time_dict["year"] == 328
        assert time_dict["month"] == 1
        assert time_dict["day"] == 1
        assert time_dict["hour"] == 8

    def test_from_dict(self):
        """
        测试 from_dict() 方法
        
        验证可以从字典正确创建时间对象
        """
        time_dict = {"year": 350, "month": 6, "day": 15, "hour": 14}
        game_time = GameTime.from_dict(time_dict)
        
        assert game_time.year == 350
        assert game_time.month == 6
        assert game_time.day == 15
        assert game_time.hour == 14

    def test_from_dict_with_defaults(self):
        """
        测试 from_dict() 方法使用默认值
        
        验证字典缺少字段时使用默认值
        """
        time_dict = {}
        game_time = GameTime.from_dict(time_dict)
        
        assert game_time.year == 328  # 默认值
        assert game_time.month == 1
        assert game_time.day == 1
        assert game_time.hour == 8


# ============================================================
# DeterministicRandom 确定性随机数测试
# ============================================================

class TestDeterministicRandom:
    """DeterministicRandom 类测试用例"""

    def test_same_seed_same_sequence(self, deterministic_random_factory):
        """
        测试相同种子生成相同随机数序列
        
        验证确定性随机数生成器的可重现性
        """
        rng1 = deterministic_random_factory(seed=12345)
        rng2 = deterministic_random_factory(seed=12345)
        
        # 生成多个随机数，验证序列相同
        for _ in range(10):
            assert rng1.random() == rng2.random()

    def test_different_seed_different_sequence(self, deterministic_random_factory):
        """
        测试不同种子生成不同随机数序列
        
        验证不同种子产生不同的随机数序列
        """
        rng1 = deterministic_random_factory(seed=12345)
        rng2 = deterministic_random_factory(seed=54321)
        
        # 生成随机数，验证序列不同
        sequence1 = [rng1.random() for _ in range(5)]
        sequence2 = [rng2.random() for _ in range(5)]
        
        assert sequence1 != sequence2

    def test_random_range(self, deterministic_random):
        """
        测试 random() 方法返回值范围
        
        验证随机数在 [0, 1) 范围内
        """
        for _ in range(100):
            value = deterministic_random.random()
            assert 0 <= value < 1

    def test_choice_basic(self, deterministic_random):
        """
        测试 choice() 方法正确选择元素
        
        验证可以从序列中随机选择元素
        """
        sequence = [1, 2, 3, 4, 5]
        result = deterministic_random.choice(sequence)
        
        assert result in sequence

    def test_choice_deterministic(self, deterministic_random_factory):
        """
        测试 choice() 方法确定性
        
        验证相同种子下 choice 方法返回相同结果
        """
        rng1 = deterministic_random_factory(seed=100)
        rng2 = deterministic_random_factory(seed=100)
        
        sequence = ["a", "b", "c", "d", "e"]
        
        for _ in range(10):
            assert rng1.choice(sequence) == rng2.choice(sequence)

    def test_choice_empty_sequence(self, deterministic_random):
        """
        测试 choice() 方法处理空序列
        
        验证空序列返回 None
        """
        result = deterministic_random.choice([])
        assert result is None

    def test_randint_range(self, deterministic_random):
        """
        测试 randint() 方法返回正确范围整数
        
        验证生成的整数在指定范围内
        """
        for _ in range(100):
            value = deterministic_random.randint(1, 10)
            assert 1 <= value <= 10

    def test_randint_deterministic(self, deterministic_random_factory):
        """
        测试 randint() 方法确定性
        
        验证相同种子下 randint 方法返回相同结果
        """
        rng1 = deterministic_random_factory(seed=200)
        rng2 = deterministic_random_factory(seed=200)
        
        for _ in range(10):
            assert rng1.randint(1, 100) == rng2.randint(1, 100)

    def test_randint_single_value(self, deterministic_random):
        """
        测试 randint() 方法单值范围
        
        验证范围只有一个值时返回该值
        """
        for _ in range(10):
            value = deterministic_random.randint(5, 5)
            assert value == 5

    def test_shuffle_basic(self, deterministic_random):
        """
        测试 shuffle() 方法打乱序列
        
        验证打乱后的序列包含相同元素
        """
        original = [1, 2, 3, 4, 5]
        shuffled = deterministic_random.shuffle(original)
        
        # 验证元素相同
        assert sorted(shuffled) == sorted(original)
        # 验证原序列未被修改
        assert original == [1, 2, 3, 4, 5]

    def test_shuffle_deterministic(self, deterministic_random_factory):
        """
        测试 shuffle() 方法确定性
        
        验证相同种子下 shuffle 方法返回相同结果
        """
        rng1 = deterministic_random_factory(seed=300)
        rng2 = deterministic_random_factory(seed=300)
        
        sequence = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        
        shuffled1 = rng1.shuffle(sequence)
        shuffled2 = rng2.shuffle(sequence)
        
        assert shuffled1 == shuffled2

    def test_shuffle_empty_sequence(self, deterministic_random):
        """
        测试 shuffle() 方法处理空序列
        
        验证空序列返回空列表
        """
        result = deterministic_random.shuffle([])
        assert result == []

    def test_shuffle_single_element(self, deterministic_random):
        """
        测试 shuffle() 方法处理单元素序列
        
        验证单元素序列返回相同元素
        """
        result = deterministic_random.shuffle([1])
        assert result == [1]


# ============================================================
# Event 事件创建和转换测试
# ============================================================

class TestEvent:
    """Event 类测试用例"""

    def test_event_creation(self, sample_event, game_time):
        """
        测试事件创建参数正确
        
        验证事件对象的所有属性正确设置
        """
        assert sample_event.id == "test_event_001"
        assert sample_event.category == "日常活动"
        assert sample_event.title == "测试事件"
        assert sample_event.description == "这是一个用于测试的事件描述"
        assert sample_event.location_id == "town_center"
        assert sample_event.character_ids == ["char_001"]
        assert sample_event.importance == 2
        assert sample_event.game_time.year == game_time.year
        assert sample_event.game_time.month == game_time.month
        assert sample_event.game_time.day == game_time.day
        assert sample_event.game_time.hour == game_time.hour

    def test_event_creation_with_custom_time(self, event_factory):
        """
        测试使用自定义时间创建事件
        
        验证事件工厂函数正确创建事件
        """
        event = event_factory(
            event_id="custom_event",
            category="修炼相关",
            title="自定义事件",
            description="自定义事件描述",
            location_id="training_ground",
            character_ids=["char_1", "char_2"],
            importance=3,
            year=400,
            month=6,
            day=15,
            hour=14
        )
        
        assert event.id == "custom_event"
        assert event.category == "修炼相关"
        assert event.title == "自定义事件"
        assert event.description == "自定义事件描述"
        assert event.location_id == "training_ground"
        assert event.character_ids == ["char_1", "char_2"]
        assert event.importance == 3
        assert event.game_time.year == 400
        assert event.game_time.month == 6
        assert event.game_time.day == 15
        assert event.game_time.hour == 14

    def test_to_dict(self, sample_event, game_time):
        """
        测试 to_dict() 方法转换正确
        
        验证事件对象正确转换为字典
        """
        event_dict = sample_event.to_dict()
        
        assert event_dict["id"] == "test_event_001"
        assert event_dict["category"] == "日常活动"
        assert event_dict["title"] == "测试事件"
        assert event_dict["description"] == "这是一个用于测试的事件描述"
        assert event_dict["location_id"] == "town_center"
        assert event_dict["character_ids"] == ["char_001"]
        assert event_dict["importance"] == 2
        assert event_dict["year"] == game_time.year
        assert event_dict["month"] == game_time.month
        assert event_dict["day"] == game_time.day
        assert event_dict["hour"] == game_time.hour

    def test_from_dict(self, game_time_custom):
        """
        测试 from_dict() 方法从字典创建正确
        
        验证可以从字典正确创建事件对象
        """
        event_dict = {
            "id": "restored_event",
            "category": "商业交易",
            "title": "恢复的事件",
            "description": "从字典恢复的事件描述",
            "location_id": "market",
            "character_ids": ["char_a", "char_b"],
            "importance": 3,
            "year": 350,
            "month": 7,
            "day": 20,
            "hour": 10
        }
        
        event = Event.from_dict(event_dict)
        
        assert event.id == "restored_event"
        assert event.category == "商业交易"
        assert event.title == "恢复的事件"
        assert event.description == "从字典恢复的事件描述"
        assert event.location_id == "market"
        assert event.character_ids == ["char_a", "char_b"]
        assert event.importance == 3
        assert event.game_time.year == 350
        assert event.game_time.month == 7
        assert event.game_time.day == 20
        assert event.game_time.hour == 10

    def test_get_omniscient_view(self, sample_event, world_definition):
        """
        测试 get_omniscient_view() 方法返回上帝视角描述
        
        验证上帝视角描述包含正确的信息
        """
        view = sample_event.get_omniscient_view(world_definition)
        
        # 验证包含事件类别和标题
        assert "【日常活动】" in view
        assert "测试事件" in view
        # 验证包含时间信息
        assert "时间：" in view
        # 验证包含地点信息
        assert "地点：" in view
        # 验证包含人物信息
        assert "涉及人物：" in view
        # 验证包含描述
        assert "这是一个用于测试的事件描述" in view

    def test_get_omniscient_view_unknown_location(self, event_factory, world_definition):
        """
        测试 get_omniscient_view() 方法处理未知地点
        
        验证地点不存在时显示未知
        """
        event = event_factory(location_id="unknown_location")
        view = event.get_omniscient_view(world_definition)
        
        assert "未知" in view

    def test_get_omniscient_view_no_characters(self, event_factory, world_definition):
        """
        测试 get_omniscient_view() 方法处理无人物情况
        
        验证无人物时显示无人
        """
        event = event_factory(character_ids=[])
        view = event.get_omniscient_view(world_definition)
        
        assert "无人" in view

    def test_event_round_trip(self, sample_event):
        """
        测试事件往返转换
        
        验证 to_dict -> from_dict 往返转换后数据一致
        """
        event_dict = sample_event.to_dict()
        restored_event = Event.from_dict(event_dict)
        
        assert restored_event.id == sample_event.id
        assert restored_event.category == sample_event.category
        assert restored_event.title == sample_event.title
        assert restored_event.description == sample_event.description
        assert restored_event.location_id == sample_event.location_id
        assert restored_event.character_ids == sample_event.character_ids
        assert restored_event.importance == sample_event.importance
        assert restored_event.game_time.year == sample_event.game_time.year
        assert restored_event.game_time.month == sample_event.game_time.month
        assert restored_event.game_time.day == sample_event.game_time.day
        assert restored_event.game_time.hour == sample_event.game_time.hour


# ============================================================
# EventStorage 存储功能测试
# ============================================================

class TestEventStorage:
    """EventStorage 类测试用例"""

    def test_save_event(self, event_storage, event_factory):
        """
        测试 save_event() 保存事件
        
        验证事件正确保存到存储系统
        """
        event = event_factory(
            event_id="save_test_001",
            year=328,
            month=1,
            day=1,
            hour=8
        )
        
        event_storage.save_event(event)
        
        # 验证文件已创建
        expected_file = os.path.join(event_storage.data_dir, "events_328.json")
        assert os.path.exists(expected_file)
        
        # 验证文件内容
        with open(expected_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        assert len(data) == 1
        assert data[0]["id"] == "save_test_001"

    def test_save_multiple_events_same_year(self, event_storage, event_factory):
        """
        测试保存同一年份的多个事件
        
        验证同一年份的多个事件正确追加保存
        """
        event1 = event_factory(event_id="event_001", year=328, month=1, day=1, hour=8)
        event2 = event_factory(event_id="event_002", year=328, month=1, day=1, hour=9)
        event3 = event_factory(event_id="event_003", year=328, month=1, day=1, hour=10)
        
        event_storage.save_event(event1)
        event_storage.save_event(event2)
        event_storage.save_event(event3)
        
        events = event_storage.load_events(328)
        assert len(events) == 3

    def test_save_events_different_years(self, event_storage, event_factory):
        """
        测试保存不同年份的事件
        
        验证不同年份的事件保存到不同文件
        """
        event1 = event_factory(event_id="event_328", year=328, month=1, day=1, hour=8)
        event2 = event_factory(event_id="event_329", year=329, month=1, day=1, hour=8)
        
        event_storage.save_event(event1)
        event_storage.save_event(event2)
        
        events_328 = event_storage.load_events(328)
        events_329 = event_storage.load_events(329)
        
        assert len(events_328) == 1
        assert len(events_329) == 1
        assert events_328[0]["id"] == "event_328"
        assert events_329[0]["id"] == "event_329"

    def test_load_events_empty(self, event_storage):
        """
        测试 load_events() 加载不存在的事件
        
        验证加载不存在的年份返回空列表
        """
        events = event_storage.load_events(999)
        assert events == []

    def test_load_events(self, event_storage, event_factory):
        """
        测试 load_events() 加载事件
        
        验证正确加载已保存的事件
        """
        event = event_factory(
            event_id="load_test_001",
            category="测试类别",
            title="加载测试",
            year=328,
            month=6,
            day=15,
            hour=12
        )
        
        event_storage.save_event(event)
        events = event_storage.load_events(328)
        
        assert len(events) == 1
        assert events[0]["id"] == "load_test_001"
        assert events[0]["category"] == "测试类别"
        assert events[0]["title"] == "加载测试"

    def test_get_events_at_time(self, event_storage, event_factory, game_time_custom):
        """
        测试 get_events_at_time() 获取指定时间事件
        
        验证正确获取指定时间的事件
        """
        # 创建多个事件
        event1 = event_factory(event_id="time_1", year=328, month=1, day=1, hour=8)
        event2 = event_factory(event_id="time_2", year=328, month=1, day=1, hour=8)
        event3 = event_factory(event_id="time_3", year=328, month=1, day=1, hour=9)
        
        event_storage.save_event(event1)
        event_storage.save_event(event2)
        event_storage.save_event(event3)
        
        # 查询指定时间的事件
        query_time = game_time_custom(year=328, month=1, day=1, hour=8)
        events = event_storage.get_events_at_time(query_time)
        
        assert len(events) == 2
        event_ids = [e.id for e in events]
        assert "time_1" in event_ids
        assert "time_2" in event_ids
        assert "time_3" not in event_ids

    def test_get_events_at_time_empty(self, event_storage, game_time_custom):
        """
        测试 get_events_at_time() 获取不存在的时间事件
        
        验证查询不存在的时间返回空列表
        """
        query_time = game_time_custom(year=999, month=1, day=1, hour=1)
        events = event_storage.get_events_at_time(query_time)
        
        assert events == []

    def test_get_stored_years(self, event_storage, event_factory):
        """
        测试 get_stored_years() 获取存储年份列表
        
        验证正确返回已存储的年份列表
        """
        # 创建不同年份的事件
        event_storage.save_event(event_factory(event_id="e1", year=328, month=1, day=1, hour=8))
        event_storage.save_event(event_factory(event_id="e2", year=330, month=1, day=1, hour=8))
        event_storage.save_event(event_factory(event_id="e3", year=329, month=1, day=1, hour=8))
        
        years = event_storage.get_stored_years()
        
        assert len(years) == 3
        assert 328 in years
        assert 329 in years
        assert 330 in years
        # 验证返回排序列表
        assert years == sorted(years)

    def test_get_stored_years_empty(self, event_storage):
        """
        测试 get_stored_years() 空存储情况
        
        验证无事件时返回空列表
        """
        years = event_storage.get_stored_years()
        assert years == []

    def test_clear_all(self, event_storage, event_factory):
        """
        测试 clear_all() 清除所有事件
        
        验证清除后存储为空
        """
        # 创建一些事件
        event_storage.save_event(event_factory(event_id="e1", year=328, month=1, day=1, hour=8))
        event_storage.save_event(event_factory(event_id="e2", year=329, month=1, day=1, hour=8))
        
        # 清除所有事件
        event_storage.clear_all()
        
        # 验证已清除
        years = event_storage.get_stored_years()
        assert years == []


# ============================================================
# GameStateStorage 状态存储测试
# ============================================================

class TestGameStateStorage:
    """GameStateStorage 类测试用例"""

    def test_save_state(self, game_state_storage):
        """
        测试 save_state() 保存状态
        
        验证游戏状态正确保存到文件
        """
        time_data = {"year": 328, "month": 6, "day": 15, "hour": 12}
        perspective_data = {"type": "character", "target_id": "char_001"}
        
        game_state_storage.save_state(time_data, perspective_data)
        
        # 验证文件已创建
        assert os.path.exists(game_state_storage.state_file)
        
        # 验证文件内容
        with open(game_state_storage.state_file, "r", encoding="utf-8") as f:
            saved_data = json.load(f)
        
        assert saved_data["time_system"]["year"] == 328
        assert saved_data["time_system"]["month"] == 6
        assert saved_data["perspective"]["type"] == "character"
        assert saved_data["perspective"]["target_id"] == "char_001"

    def test_load_state(self, game_state_storage):
        """
        测试 load_state() 加载状态
        
        验证正确加载已保存的状态
        """
        time_data = {"year": 350, "month": 7, "day": 20, "hour": 14}
        perspective_data = {"type": "location", "target_id": "market"}
        
        game_state_storage.save_state(time_data, perspective_data)
        loaded_state = game_state_storage.load_state()
        
        assert loaded_state["time_system"]["year"] == 350
        assert loaded_state["time_system"]["month"] == 7
        assert loaded_state["perspective"]["type"] == "location"
        assert loaded_state["perspective"]["target_id"] == "market"

    def test_load_state_not_exists(self, game_state_storage):
        """
        测试 load_state() 加载不存在的状态
        
        验证状态文件不存在时返回 None
        """
        result = game_state_storage.load_state()
        assert result is None

    def test_clear_state(self, game_state_storage):
        """
        测试 clear_state() 清除状态
        
        验证清除后状态文件被删除
        """
        # 先保存状态
        time_data = {"year": 328, "month": 1, "day": 1, "hour": 8}
        perspective_data = {"type": "omniscient", "target_id": None}
        game_state_storage.save_state(time_data, perspective_data)
        
        # 验证文件存在
        assert os.path.exists(game_state_storage.state_file)
        
        # 清除状态
        game_state_storage.clear_state()
        
        # 验证文件已删除
        assert not os.path.exists(game_state_storage.state_file)

    def test_state_round_trip(self, game_state_storage):
        """
        测试状态往返转换
        
        验证 save -> load 往返转换后数据一致
        """
        original_time_data = {"year": 400, "month": 12, "day": 30, "hour": 23}
        original_perspective_data = {"type": "character", "target_id": "hero_001"}
        
        game_state_storage.save_state(original_time_data, original_perspective_data)
        loaded_state = game_state_storage.load_state()
        
        assert loaded_state["time_system"] == original_time_data
        assert loaded_state["perspective"] == original_perspective_data

    def test_overwrite_state(self, game_state_storage):
        """
        测试覆盖保存状态
        
        验证多次保存会覆盖之前的状态
        """
        # 第一次保存
        time_data1 = {"year": 328, "month": 1, "day": 1, "hour": 8}
        perspective_data1 = {"type": "omniscient", "target_id": None}
        game_state_storage.save_state(time_data1, perspective_data1)
        
        # 第二次保存
        time_data2 = {"year": 350, "month": 6, "day": 15, "hour": 12}
        perspective_data2 = {"type": "character", "target_id": "new_char"}
        game_state_storage.save_state(time_data2, perspective_data2)
        
        # 验证是第二次保存的数据
        loaded_state = game_state_storage.load_state()
        assert loaded_state["time_system"]["year"] == 350
        assert loaded_state["perspective"]["target_id"] == "new_char"