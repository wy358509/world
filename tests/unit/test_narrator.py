"""
叙事渲染器单元测试
测试 Narrator 类的视角切换和事件多视角描述功能
"""
import pytest
from narrator.narrator import Narrator
from simulation.simulation_engine import Event, GameTime
from world.world_definition import WorldDefinition


class TestPerspectiveSwitching:
    """
    测试视角切换功能
    """

    def test_initial_perspective_is_omniscient(self, narrator):
        """
        测试初始视角为"上帝视角"

        Args:
            narrator: 叙事渲染器 fixture
        """
        assert narrator.current_perspective == "上帝视角"
        assert narrator.target_character_id is None
        assert narrator.target_location_id is None

    def test_switch_to_bystander_perspective(self, narrator):
        """
        测试 set_perspective() 切换到"路人视角"

        Args:
            narrator: 叙事渲染器 fixture
        """
        narrator.set_perspective("路人视角")

        assert narrator.current_perspective == "路人视角"
        assert narrator.target_character_id is None
        assert narrator.target_location_id is None

    def test_switch_to_character_perspective(self, narrator):
        """
        测试 set_perspective() 切换到"特定人物视角"（需要指定人物ID）

        Args:
            narrator: 叙事渲染器 fixture
        """
        # 使用有效的人物ID
        narrator.set_perspective("特定人物视角", target_id="xuanyuan_qing")

        assert narrator.current_perspective == "特定人物视角"
        assert narrator.target_character_id == "xuanyuan_qing"
        assert narrator.target_location_id is None

    def test_switch_to_location_perspective(self, narrator):
        """
        测试 set_perspective() 切换到"地点视角"（需要指定地点ID）

        Args:
            narrator: 叙事渲染器 fixture
        """
        # 使用有效的地点ID
        narrator.set_perspective("地点视角", target_id="town_center")

        assert narrator.current_perspective == "地点视角"
        assert narrator.target_location_id == "town_center"
        assert narrator.target_character_id is None

    def test_invalid_perspective_type_raises_error(self, narrator):
        """
        测试无效视角类型抛出 ValueError

        Args:
            narrator: 叙事渲染器 fixture
        """
        with pytest.raises(ValueError) as excinfo:
            narrator.set_perspective("无效视角")

        assert "未知视角类型" in str(excinfo.value)

    def test_invalid_character_id_raises_error(self, narrator):
        """
        测试无效人物ID抛出 ValueError

        Args:
            narrator: 叙事渲染器 fixture
        """
        with pytest.raises(ValueError) as excinfo:
            narrator.set_perspective("特定人物视角", target_id="invalid_character_id")

        assert "请指定有效的人物ID" in str(excinfo.value)

    def test_invalid_location_id_raises_error(self, narrator):
        """
        测试无效地点ID抛出 ValueError

        Args:
            narrator: 叙事渲染器 fixture
        """
        with pytest.raises(ValueError) as excinfo:
            narrator.set_perspective("地点视角", target_id="invalid_location_id")

        assert "请指定有效的地点ID" in str(excinfo.value)


class TestEventMultiPerspectiveDescription:
    """
    测试事件多视角描述
    """

    def test_omniscient_view_returns_complete_description(self, narrator, sample_event):
        """
        测试 describe_event() 在上帝视角返回完整描述

        Args:
            narrator: 叙事渲染器 fixture
            sample_event: 示例事件 fixture
        """
        # 确保使用上帝视角
        narrator.set_perspective("上帝视角")

        description = narrator.describe_event(sample_event)

        # 验证描述包含关键信息
        assert "【日常活动】测试事件" in description
        assert "时间：" in description
        assert "地点：" in description
        assert "涉及人物：" in description
        assert "这是一个用于测试的事件描述" in description

    def test_bystander_view_returns_bystander_description(self, narrator, sample_event):
        """
        测试 describe_event() 在路人视角返回旁观描述

        Args:
            narrator: 叙事渲染器 fixture
            sample_event: 示例事件 fixture
        """
        narrator.set_perspective("路人视角")

        description = narrator.describe_event(sample_event)

        # 路人视角应该包含事件标题
        assert "【日常活动】测试事件" in description
        # 路人视角应该包含"路人"相关描述
        assert "路人" in description or "听说" in description

    def test_character_view_returns_character_perspective_description(self, narrator, world_definition, sample_event):
        """
        测试 describe_event() 在特定人物视角返回角色视角描述

        Args:
            narrator: 叙事渲染器 fixture
            world_definition: 世界定义 fixture
            sample_event: 示例事件 fixture
        """
        # 使用一个有效的人物ID（该人物位于 training_ground）
        narrator.set_perspective("特定人物视角", target_id="xuanyuan_qing")

        # 创建一个发生在该人物所在地点的事件
        game_time = GameTime(year=328, month=1, day=1, hour=8)
        event_at_character_location = Event(
            event_id="test_event_at_location",
            category="修炼相关",
            title="演武场切磋",
            description="演武场上，两名修士正在切磋比试。",
            location_id="training_ground",  # xuanyuan_qing 所在地点
            character_ids=["xuanyuan_qing"],
            importance=2,
            game_time=game_time
        )

        description = narrator.describe_event(event_at_character_location)

        # 验证描述包含人物视角的关键信息
        assert "【修炼相关】演武场切磋" in description
        assert "轩辕清" in description
        assert "亲身经历" in description

    def test_location_view_returns_location_perspective_description(self, narrator, sample_event):
        """
        测试 describe_event() 在地点视角返回地点视角描述

        Args:
            narrator: 叙事渲染器 fixture
            sample_event: 示例事件 fixture
        """
        # 设置地点视角为事件发生的地点
        narrator.set_perspective("地点视角", target_id="town_center")

        description = narrator.describe_event(sample_event)

        # 验证描述包含地点视角的关键信息
        assert "【日常活动】测试事件" in description
        assert "镇中心广场" in description
        assert "视角" in description or "观察" in description

    def test_location_view_different_location_returns_limited_info(self, narrator):
        """
        测试地点视角下，事件发生在不同地点时返回有限信息

        Args:
            narrator: 叙事渲染器 fixture
        """
        # 设置地点视角为 market
        narrator.set_perspective("地点视角", target_id="market")

        # 创建发生在 town_center 的事件
        game_time = GameTime(year=328, month=1, day=1, hour=8)
        event_different_location = Event(
            event_id="test_event_different_location",
            category="日常活动",
            title="广场闲聊",
            description="镇民们在镇中心广场闲聊。",
            location_id="town_center",  # 与视角地点不同
            character_ids=["xuanyuan_qing"],
            importance=2,
            game_time=game_time
        )

        description = narrator.describe_event(event_different_location)

        # 验证返回的是有限信息描述
        assert "【日常活动】广场闲聊" in description
        assert "别处" in description or "无法看到详情" in description