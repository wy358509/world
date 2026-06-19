"""
pytest 测试配置文件
Pytest Configuration and Fixtures
提供测试所需的基础 fixtures 和公共配置
"""
import pytest
import sys
import os

# 将项目根目录添加到 Python 路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from world.world_definition import WorldDefinition, WorldRules
from simulation.simulation_engine import (
    GameTime,
    Event,
    EventStorage,
    GameStateStorage,
    SimulationEngine,
    DeterministicRandom
)
from narrator.narrator import Narrator
from tests.test_data_storage import TestDataStorage


# ============================================================
# 世界定义层 Fixtures
# ============================================================

@pytest.fixture
def world_rules():
    """
    创建世界规则实例
    
    Returns:
        WorldRules: 世界规则对象，包含修为等级、季节、时辰等规则定义
    """
    return WorldRules()


@pytest.fixture
def world_definition():
    """
    创建世界定义实例
    
    Returns:
        WorldDefinition: 世界定义对象，包含地点、势力、人物和规则
    """
    return WorldDefinition(name="青云小镇")


# ============================================================
# 时间系统 Fixtures
# ============================================================

@pytest.fixture
def game_time():
    """
    创建默认游戏时间实例
    
    Returns:
        GameTime: 游戏时间对象，默认时间为 328年1月1日8时
    """
    return GameTime()


@pytest.fixture
def game_time_custom():
    """
    创建可自定义时间的游戏时间工厂函数
    
    Returns:
        function: 接受年、月、日、时参数，返回对应的 GameTime 实例
    """
    def _create_game_time(year: int = 328, month: int = 1, day: int = 1, hour: int = 8):
        """
        创建自定义时间的游戏时间实例
        
        Args:
            year: 年份，默认 328
            month: 月份，默认 1
            day: 日期，默认 1
            hour: 小时，默认 8
        
        Returns:
            GameTime: 配置好的游戏时间对象
        """
        return GameTime(year=year, month=month, day=day, hour=hour)
    return _create_game_time


# ============================================================
# 随机数生成器 Fixtures
# ============================================================

@pytest.fixture
def deterministic_random():
    """
    创建确定性随机数生成器实例
    
    Returns:
        DeterministicRandom: 确定性随机数生成器，使用默认种子
    """
    return DeterministicRandom(seed=12345)


@pytest.fixture
def deterministic_random_factory():
    """
    创建确定性随机数生成器工厂函数
    
    Returns:
        function: 接受种子参数，返回对应的 DeterministicRandom 实例
    """
    def _create_random(seed: int):
        """
        创建指定种子的确定性随机数生成器
        
        Args:
            seed: 随机数种子
        
        Returns:
            DeterministicRandom: 配置好的随机数生成器
        """
        return DeterministicRandom(seed=seed)
    return _create_random


# ============================================================
# 事件系统 Fixtures
# ============================================================

@pytest.fixture
def event_storage(tmp_path):
    """
    创建事件存储实例
    
    Args:
        tmp_path: pytest 内置 fixture，提供临时目录路径
    
    Returns:
        EventStorage: 事件存储对象，使用临时目录存储数据
    """
    return EventStorage(data_dir=str(tmp_path / "events"))


@pytest.fixture
def game_state_storage(tmp_path):
    """
    创建游戏状态存储实例
    
    Args:
        tmp_path: pytest 内置 fixture，提供临时目录路径
    
    Returns:
        GameStateStorage: 游戏状态存储对象，使用临时目录存储数据
    """
    return GameStateStorage(data_dir=str(tmp_path / "game_state"))


@pytest.fixture
def sample_event(game_time):
    """
    创建示例事件实例
    
    Args:
        game_time: 游戏时间 fixture
    
    Returns:
        Event: 示例事件对象
    """
    return Event(
        event_id="test_event_001",
        category="日常活动",
        title="测试事件",
        description="这是一个用于测试的事件描述",
        location_id="town_center",
        character_ids=["char_001"],
        importance=2,
        game_time=game_time
    )


@pytest.fixture
def event_factory(game_time_custom):
    """
    创建事件工厂函数
    
    Args:
        game_time_custom: 自定义时间工厂 fixture
    
    Returns:
        function: 接受事件参数，返回对应的 Event 实例
    """
    def _create_event(
        event_id: str = "test_event",
        category: str = "日常活动",
        title: str = "测试事件",
        description: str = "测试事件描述",
        location_id: str = "town_center",
        character_ids: list = None,
        importance: int = 1,
        year: int = 328,
        month: int = 1,
        day: int = 1,
        hour: int = 8
    ):
        """
        创建自定义事件实例
        
        Args:
            event_id: 事件ID
            category: 事件类别
            title: 事件标题
            description: 事件描述
            location_id: 地点ID
            character_ids: 涉及人物ID列表
            importance: 重要程度（1-3）
            year: 年份
            month: 月份
            day: 日期
            hour: 小时
        
        Returns:
            Event: 配置好的事件对象
        """
        return Event(
            event_id=event_id,
            category=category,
            title=title,
            description=description,
            location_id=location_id,
            character_ids=character_ids or [],
            importance=importance,
            game_time=game_time_custom(year=year, month=month, day=day, hour=hour)
        )
    return _create_event


# ============================================================
# 模拟引擎 Fixtures
# ============================================================

@pytest.fixture
def simulation_engine(world_definition, tmp_path):
    """
    创建模拟引擎实例
    
    Args:
        world_definition: 世界定义 fixture
        tmp_path: pytest 内置 fixture，提供临时目录路径
    
    Returns:
        SimulationEngine: 模拟引擎对象
    """
    engine = SimulationEngine(world=world_definition)
    # 使用临时目录存储测试数据
    engine.event_storage = EventStorage(data_dir=str(tmp_path / "events"))
    engine.state_storage = GameStateStorage(data_dir=str(tmp_path / "game_state"))
    return engine


# ============================================================
# 叙事渲染器 Fixtures
# ============================================================

@pytest.fixture
def narrator(world_definition):
    """
    创建叙事渲染器实例
    
    Args:
        world_definition: 世界定义 fixture
    
    Returns:
        Narrator: 叙事渲染器对象
    """
    return Narrator(world=world_definition)


# ============================================================
# 测试标记配置
# ============================================================

def pytest_configure(config):
    """
    注册自定义标记
    
    Args:
        config: pytest 配置对象
    """
    config.addinivalue_line(
        "markers", "unit: 标记为单元测试"
    )
    config.addinivalue_line(
        "markers", "integration: 标记为集成测试"
    )
    config.addinivalue_line(
        "markers", "slow: 标记为慢速测试"
    )
    config.addinivalue_line(
        "markers", "smoke: 标记为冒烟测试"
    )


# ============================================================
# 测试钩子函数
# ============================================================

@pytest.fixture(autouse=True)
def reset_test_environment():
    """
    自动重置测试环境
    
    每个测试前后自动执行，确保测试之间的隔离性
    """
    # 测试前的准备工作
    yield
    # 测试后的清理工作（如有需要可在此添加）


# ============================================================
# 错误处理与修复建议钩子
# ============================================================

# 导入错误处理和修复建议模块
from tests.error_handler import ErrorLogger
from tests.fix_suggester import FixSuggester

# 创建全局实例
_error_logger = ErrorLogger()
_fix_suggester = FixSuggester()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    pytest 测试报告钩子函数
    
    在测试执行的每个阶段（setup、call、teardown）生成报告，
    并在测试失败时自动记录错误和生成修复建议
    
    Args:
        item: 测试项对象，包含测试信息
        call: 测试调用对象，包含调用信息和结果
    
    Yields:
        测试报告结果
    """
    # 执行测试并获取结果
    outcome = yield
    report = outcome.get_result()
    
    # 只在测试调用阶段（非 setup/teardown）且测试失败时处理
    if call.when == "call" and report.failed:
        # 获取测试名称
        test_name = str(item.location)
        
        # 获取错误信息
        if hasattr(report, 'longrepr'):
            error_info = str(report.longrepr)
        else:
            error_info = "未知错误"
        
        # 解析错误类型和消息
        error_type = "UnknownError"
        error_message = error_info
        
        # 尝试从失败信息中提取错误类型
        if call.excinfo is not None:
            error_type = call.excinfo.typename
            error_message = str(call.excinfo.value)
        
        # 获取堆栈跟踪信息
        stack_trace = ""
        if hasattr(report, 'longreprtext'):
            stack_trace = report.longreprtext
        
        # 记录错误到日志
        _error_logger.log_error(
            test_name=test_name,
            error_type=error_type,
            error_message=error_message,
            stack_trace=stack_trace,
            additional_info={
                "测试文件": item.location[0] if item.location else "未知",
                "测试函数": item.name,
                "失败阶段": call.when
            }
        )
        
        # 分析错误并生成修复建议
        _fix_suggester.analyze_error(
            test_name=test_name,
            error_type=error_type,
            error_message=error_message,
            stack_trace=stack_trace
        )
        
        # 生成修复建议报告
        report_path = _fix_suggester.generate_report()
        print(f"\n[错误处理] 已记录错误到日志: {_error_logger.get_log_file_path()}")
        print(f"[错误处理] 已生成修复建议报告: {report_path}")
    
    # 记录测试通过
    elif call.when == "call" and report.passed:
        test_name = str(item.location)
        _error_logger.log_test_pass(test_name)
    
    # 记录测试跳过
    elif call.when == "call" and report.skipped:
        test_name = str(item.location)
        reason = ""
        if hasattr(report, 'longrepr'):
            reason = str(report.longrepr)
        _error_logger.log_test_skip(test_name, reason)


def pytest_sessionfinish(session, exitstatus):
    """
    pytest 会话结束钩子
    
    在所有测试完成后执行，用于生成最终的错误统计报告
    
    Args:
        session: pytest 会话对象
        exitstatus: 退出状态码
    """
    # 如果有错误记录，生成最终报告
    if _fix_suggester.get_error_count() > 0:
        report_path = _fix_suggester.generate_report()
        print(f"\n{'='*60}")
        print(f"[测试结束] 共发现 {_fix_suggester.get_error_count()} 个错误")
        print(f"[测试结束] 修复建议报告: {report_path}")
        print(f"[测试结束] 错误日志文件: {_error_logger.get_log_file_path()}")
        print(f"{'='*60}\n")


# ============================================================
# 测试数据存储 Fixtures
# ============================================================

@pytest.fixture
def test_data_storage():
    """
    创建测试数据存储管理器实例
    自动初始化和清理测试数据目录
    
    Yields:
        TestDataStorage: 测试数据存储管理器对象
    """
    storage = TestDataStorage()
    storage.setup()
    yield storage
    storage.teardown()


@pytest.fixture
def test_event_storage(test_data_storage):
    """
    创建使用测试数据目录的事件存储实例
    
    Args:
        test_data_storage: 测试数据存储管理器 fixture
    
    Returns:
        EventStorage: 事件存储对象，使用测试数据目录存储数据
    """
    return test_data_storage.event_storage


@pytest.fixture
def test_game_state_storage(test_data_storage):
    """
    创建使用测试数据目录的游戏状态存储实例
    
    Args:
        test_data_storage: 测试数据存储管理器 fixture
    
    Returns:
        GameStateStorage: 游戏状态存储对象，使用测试数据目录存储数据
    """
    return test_data_storage.game_state_storage