"""
时间驱动器模块
实现实时模式下的时间推进：现实1秒 = 游戏1小时
"""
import time
import threading
from typing import Callable, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum


class TimeScale(Enum):
    """时间尺度枚举"""
    REALTIME = 1.0        # 现实1秒 = 游戏1小时
    FAST = 2.0            # 加速模式
    PAUSE = 0.0           # 暂停


@dataclass
class TimeState:
    """时间状态"""
    year: int
    month: int
    day: int
    hour: int
    minute: int = 0
    second: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'year': self.year,
            'month': self.month,
            'day': self.day,
            'hour': self.hour,
            'minute': self.minute,
            'second': self.second
        }
    
    def format_time(self) -> str:
        """格式化时间显示"""
        return f"{self.year}年{self.month}月{self.day}日 {self.hour}:00"
    
    def format_time_long(self) -> str:
        """格式化长时间显示"""
        return f"第{self.year}年{self.month}月{self.day}日 {self.hour}时"


class TimeDriver:
    """
    时间驱动器
    管理实时模式下的时间推进
    
    现实1秒 = 游戏1小时
    1天 = 24秒现实时间
    1月 = 12分钟现实时间
    1年 = 144分钟现实时间（约2.4小时）
    """
    
    # 游戏时间常量
    HOURS_PER_DAY = 24
    DAYS_PER_MONTH = 30
    MONTHS_PER_YEAR = 12
    
    def __init__(self, start_year: int = 328, start_month: int = 1, start_day: int = 1, start_hour: int = 8):
        """
        初始化时间驱动器
        
        Args:
            start_year: 起始年份
            start_month: 起始月份
            start_day: 起始日期
            start_hour: 起始小时
        """
        self.state = TimeState(start_year, start_month, start_day, start_hour)
        self.time_scale = TimeScale.REALTIME
        self.is_running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._listeners: list = []
        self._last_update_hour = start_hour
        
    def start(self):
        """启动时间驱动器"""
        if self.is_running:
            return
        
        self.is_running = True
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        
    def stop(self):
        """停止时间驱动器"""
        self.is_running = False
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2)
            self._thread = None
            
    def pause(self):
        """暂停时间"""
        self.time_scale = TimeScale.PAUSE
        
    def resume(self):
        """恢复时间"""
        self.time_scale = TimeScale.REALTIME
        
    def set_time_scale(self, scale: TimeScale):
        """设置时间尺度"""
        self.time_scale = scale
        
    def add_listener(self, callback: Callable[['TimeState'], None]):
        """
        添加时间更新监听器
        
        Args:
            callback: 回调函数，接收TimeState参数
        """
        self._listeners.append(callback)
        
    def remove_listener(self, callback: Callable[['TimeState'], None]):
        """移除监听器"""
        if callback in self._listeners:
            self._listeners.remove(callback)
            
    def get_state(self) -> TimeState:
        """获取当前时间状态"""
        return self.state
        
    def set_time(self, year: int, month: int, day: int, hour: int):
        """
        设置时间
        
        Args:
            year: 年份
            month: 月份
            day: 日期
            hour: 小时
        """
        self.state.year = year
        self.state.month = month
        self.state.day = day
        self.state.hour = hour
        self._notify_listeners()
        
    def advance_hour(self):
        """推进一小时"""
        self.state.hour += 1
        
        if self.state.hour >= self.HOURS_PER_DAY:
            self.state.hour = 0
            self.state.day += 1
            
            if self.state.day > self.DAYS_PER_MONTH:
                self.state.day = 1
                self.state.month += 1
                
                if self.state.month > self.MONTHS_PER_YEAR:
                    self.state.month = 1
                    self.state.year += 1
                    
        self._notify_listeners()
        
    def _run_loop(self):
        """运行时间循环"""
        while not self._stop_event.is_set():
            if self.time_scale != TimeScale.PAUSE:
                # 现实1秒推进1小时
                # time_scale=1.0表示1:1的比例
                sleep_duration = 1.0 / self.time_scale.value
                self._stop_event.wait(sleep_duration)
                
                if not self._stop_event.is_set():
                    self.advance_hour()
                    self._last_update_hour = self.state.hour
            else:
                self._stop_event.wait(0.1)
                
    def _notify_listeners(self):
        """通知所有监听器"""
        for listener in self._listeners:
            try:
                listener(self.state)
            except Exception as e:
                print(f"TimeDriver listener error: {e}")
                
    def get_time_info(self) -> str:
        """
        获取时间信息字符串
        
        Returns:
            时间信息
        """
        elapsed = self._calculate_elapsed()
        return (
            f"【时间】第{self.state.year}年{self.state.month}月{self.state.day}日 {self.state.hour}时\n"
            f"【现实】已运行 {elapsed:.1f} 秒"
        )
        
    def _calculate_elapsed(self) -> float:
        """计算已运行时间（秒）"""
        if not hasattr(self, '_start_time'):
            return 0
        return time.time() - self._start_time
        
    def reset(self, year: int = 328, month: int = 1, day: int = 1, hour: int = 8):
        """
        重置时间
        
        Args:
            year: 年份
            month: 月份
            day: 日期
            hour: 小时
        """
        self.stop()
        self.set_time(year, month, day, hour)
        self._last_update_hour = hour


class RealtimeWorldSimulator:
    """
    实时世界模拟器
    将时间驱动器与模拟引擎结合，实现实时模拟
    """
    
    def __init__(self, simulation_engine, time_driver: TimeDriver):
        """
        初始化实时模拟器
        
        Args:
            simulation_engine: 模拟引擎实例
            time_driver: 时间驱动器实例
        """
        self.engine = simulation_engine
        self.time_driver = time_driver
        self.time_driver.add_listener(self._on_time_update)
        
    def start(self):
        """启动实时模拟"""
        self.time_driver.start()
        
    def stop(self):
        """停止实时模拟"""
        self.time_driver.stop()
        
    def _on_time_update(self, state: TimeState):
        """
        时间更新回调
        
        Args:
            state: 新的时间状态
        """
        # 更新时间到引擎
        self.engine.set_time(state.year, state.month, state.day, state.hour)
        
        # 生成当前时刻的事件
        events = self.engine.generate_events_at_current_time()
        
        return events
