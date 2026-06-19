"""
数据库存储系统 - Database Storage
基于SQLite的事件和状态存储实现
"""
from typing import List, Dict, Optional
from simulation.simulation_engine import Event, GameTime, EventStorage as BaseEventStorage, GameStateStorage as BaseGameStateStorage
from database import get_database, EventRepository, GameStateRepository


class DBEventStorage(BaseEventStorage):
    """
    基于数据库的事件存储
    将事件存储到SQLite数据库
    """

    def __init__(self, data_dir: str = "data"):
        """初始化数据库事件存储"""
        super().__init__(data_dir)  # 保留data_dir以保持兼容性
        self.db = get_database()
        self.event_repo = EventRepository(self.db)

    def save_event(self, event: Event):
        """
        保存单个事件到数据库

        Args:
            event: 事件对象
        """
        event_data = event.to_dict()
        event_data['id'] = event.id
        event_data['event_year'] = event_data.pop('year')
        event_data['event_month'] = event_data.pop('month')
        event_data['event_day'] = event_data.pop('day')
        event_data['event_hour'] = event_data.pop('hour')
        event_data.pop('game_time', None)  # 移除game_time对象

        self.event_repo.create(event_data)

    def load_events(self, year: int) -> List[Dict]:
        """
        加载指定年份的所有事件

        Args:
            year: 年份

        Returns:
            List[Dict]: 事件字典列表
        """
        return self.event_repo.get_by_time(year)

    def get_events_at_time(self, game_time: GameTime) -> List[Event]:
        """
        获取指定时间的所有事件

        Args:
            game_time: 游戏时间

        Returns:
            List[Event]: 事件列表
        """
        event_dicts = self.event_repo.get_by_time(
            year=game_time.year,
            month=game_time.month,
            day=game_time.day,
            hour=game_time.hour
        )
        events = []
        for event_dict in event_dicts:
            event_dict['year'] = event_dict.pop('event_year')
            event_dict['month'] = event_dict.pop('event_month')
            event_dict['day'] = event_dict.pop('event_day')
            event_dict['hour'] = event_dict.pop('event_hour')
            event_dict['id'] = event_dict.pop('event_id', event_dict.get('id'))
            events.append(Event.from_dict(event_dict))
        return events

    def get_stored_years(self) -> List[int]:
        """
        获取已存储的所有年份

        Returns:
            List[int]: 年份列表
        """
        events = self.event_repo.get_all(limit=10000)
        years = set()
        for event in events:
            if 'event_year' in event:
                years.add(event['event_year'])
            elif 'year' in event:
                years.add(event['year'])
        return sorted(list(years))

    def clear_all(self):
        """清除所有存储的事件"""
        self.db.clear_table("events")


class DBGameStateStorage(BaseGameStateStorage):
    """
    基于数据库的游戏状态存储
    """

    def __init__(self, data_dir: str = "data"):
        """初始化数据库状态存储"""
        super().__init__(data_dir)
        self.db = get_database()
        self.state_repo = GameStateRepository(self.db)

    def save_time(self, year: int, month: int, day: int, hour: int):
        """
        保存时间状态

        Args:
            year: 年份
            month: 月份
            day: 日期
            hour: 时辰
        """
        self.state_repo.save_time(year, month, day, hour)

    def load_time(self) -> Optional[Dict]:
        """
        加载时间状态

        Returns:
            Optional[Dict]: 时间状态或None
        """
        return self.state_repo.get_time()

    def save_perspective(self, perspective_type: str, perspective_target_id: str = None):
        """
        保存视角状态

        Args:
            perspective_type: 视角类型
            perspective_target_id: 视角目标ID
        """
        self.state_repo.save_perspective(perspective_type, perspective_target_id)

    def load_perspective(self) -> Optional[Dict]:
        """
        加载视角状态

        Returns:
            Optional[Dict]: 视角状态或None
        """
        return self.state_repo.get_perspective()

    def clear_state(self):
        """清除状态"""
        self.db.clear_table("game_state")
        # 重新初始化默认状态
        self.state_repo.save_time(328, 1, 1, 8)
        self.state_repo.save_perspective("omniscient", None)