"""
测试数据存储模块 - Test Data Storage
提供测试数据的初始化、管理和清理功能
"""
import os
import shutil
from typing import Optional
from simulation.simulation_engine import EventStorage, GameStateStorage


class TestDataStorage:
    """
    测试数据存储管理类
    负责测试数据目录的初始化、存储实例的创建以及测试后的清理工作
    
    Attributes:
        test_data_dir (str): 测试数据目录路径
        event_storage (EventStorage): 事件存储实例
        game_state_storage (GameStateStorage): 游戏状态存储实例
    """
    
    # 默认测试数据目录
    DEFAULT_TEST_DATA_DIR = "tests/test_data"
    
    def __init__(self, test_data_dir: Optional[str] = None):
        """
        初始化测试数据存储管理器
        
        Args:
            test_data_dir: 测试数据目录路径，默认为 tests/test_data
        """
        self.test_data_dir = test_data_dir or self.DEFAULT_TEST_DATA_DIR
        self._event_storage: Optional[EventStorage] = None
        self._game_state_storage: Optional[GameStateStorage] = None
    
    def setup(self) -> None:
        """
        初始化测试数据目录
        创建测试数据目录，并初始化存储实例
        
        Returns:
            None
        """
        # 创建测试数据目录
        if not os.path.exists(self.test_data_dir):
            os.makedirs(self.test_data_dir)
        
        # 初始化存储实例
        self._event_storage = EventStorage(data_dir=self.test_data_dir)
        self._game_state_storage = GameStateStorage(data_dir=self.test_data_dir)
    
    def teardown(self) -> None:
        """
        清理测试数据目录
        删除测试数据目录及其所有内容
        
        Returns:
            None
        """
        if os.path.exists(self.test_data_dir):
            shutil.rmtree(self.test_data_dir)
        
        # 重置存储实例
        self._event_storage = None
        self._game_state_storage = None
    
    @property
    def event_storage(self) -> EventStorage:
        """
        获取事件存储实例
        
        Returns:
            EventStorage: 事件存储对象
            
        Raises:
            RuntimeError: 如果未调用 setup() 方法初始化
        """
        if self._event_storage is None:
            raise RuntimeError("请先调用 setup() 方法初始化测试数据存储")
        return self._event_storage
    
    @property
    def game_state_storage(self) -> GameStateStorage:
        """
        获取游戏状态存储实例
        
        Returns:
            GameStateStorage: 游戏状态存储对象
            
        Raises:
            RuntimeError: 如果未调用 setup() 方法初始化
        """
        if self._game_state_storage is None:
            raise RuntimeError("请先调用 setup() 方法初始化测试数据存储")
        return self._game_state_storage
    
    def get_test_data_path(self, *args) -> str:
        """
        获取测试数据目录下的文件路径
        
        Args:
            *args: 路径组件，将拼接为完整路径
            
        Returns:
            str: 完整的文件路径
        """
        return os.path.join(self.test_data_dir, *args)
    
    def is_initialized(self) -> bool:
        """
        检查测试数据存储是否已初始化
        
        Returns:
            bool: 如果已初始化返回 True，否则返回 False
        """
        return self._event_storage is not None and self._game_state_storage is not None
    
    def clear_all_data(self) -> None:
        """
        清除所有测试数据（保留目录结构）
        仅清除数据内容，不删除目录本身
        
        Returns:
            None
        """
        if self._event_storage is not None:
            self._event_storage.clear_all()
        if self._game_state_storage is not None:
            self._game_state_storage.clear_state()