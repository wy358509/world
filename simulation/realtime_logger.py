"""
实时日志系统
上帝视角实时输出小镇动态
"""
import time
import threading
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum


class LogLevel(Enum):
    """日志级别"""
    DEBUG = 0
    INFO = 1
    IMPORTANT = 2
    SEASON = 3
    PROMOTION = 4


@dataclass
class LogEntry:
    """日志条目"""
    timestamp: float
    level: LogLevel
    category: str
    message: str
    time_display: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'timestamp': self.timestamp,
            'level': self.level.name,
            'category': self.category,
            'message': self.message,
            'time_display': self.time_display
        }


class RealtimeLogger:
    """
    实时日志系统
    实时输出上帝视角下小镇每个人的活动和发生的事情
    """
    
    def __init__(self, world_definition=None, simulation_engine=None):
        """
        初始化实时日志系统
        
        Args:
            world_definition: 世界定义（提供人物、地点信息）
            simulation_engine: 模拟引擎（提供事件生成）
        """
        self.world = world_definition
        self.engine = simulation_engine
        self.logs: List[LogEntry] = []
        self.max_logs = 1000  # 最多保留1000条日志
        self._lock = threading.Lock()
        self._callbacks: List[Callable[[LogEntry], None]] = []
        self._is_running = False
        self._current_time_display = ""
        
    def set_world(self, world_definition):
        """设置世界定义"""
        self.world = world_definition
        
    def set_engine(self, simulation_engine):
        """设置模拟引擎"""
        self.engine = simulation_engine
        
    def add_callback(self, callback: Callable[[LogEntry], None]):
        """
        添加日志回调
        
        Args:
            callback: 回调函数，接收LogEntry参数
        """
        self._callbacks.append(callback)
        
    def remove_callback(self, callback: Callable[[LogEntry], None]):
        """移除回调"""
        if callback in self._callbacks:
            self._callbacks.remove(callback)
            
    def log(self, level: LogLevel, category: str, message: str, time_display: str = ""):
        """
        添加日志
        
        Args:
            level: 日志级别
            category: 类别
            message: 消息内容
            time_display: 时间显示
        """
        entry = LogEntry(
            timestamp=time.time(),
            level=level,
            category=category,
            message=message,
            time_display=time_display or self._current_time_display
        )
        
        with self._lock:
            self.logs.append(entry)
            # 限制日志数量
            if len(self.logs) > self.max_logs:
                self.logs = self.logs[-self.max_logs:]
                
        # 通知回调
        for callback in self._callbacks:
            try:
                callback(entry)
            except Exception as e:
                print(f"Logger callback error: {e}")
                
        # 打印到控制台
        self._print_log(entry)
        
    def _print_log(self, entry: LogEntry):
        """打印日志到控制台"""
        if entry.level == LogLevel.SEASON:
            print(f"\n{'='*60}")
            print(f"🌿 {entry.message}")
            print(f"{'='*60}\n")
        elif entry.level == LogLevel.PROMOTION:
            print(f"\n🎉 {entry.message}\n")
        elif entry.level == LogLevel.IMPORTANT:
            print(f"[{entry.time_display}] ⭐ {entry.category}: {entry.message}")
        elif entry.level == LogLevel.INFO:
            print(f"[{entry.time_display}] 📌 {entry.message}")
        else:
            print(f"[{entry.time_display}] {entry.message}")
            
    def log_character_activity(self, character_name: str, activity: str, location: str = "", time_display: str = ""):
        """
        记录角色活动
        
        Args:
            character_name: 角色名
            activity: 活动内容
            location: 地点
            time_display: 时间显示
        """
        location_str = f" @ {location}" if location else ""
        self.log(LogLevel.INFO, "角色动态", f"{character_name}{location_str} - {activity}", time_display)
        
    def log_season_change(self, season_name: str, description: str, time_display: str = ""):
        """
        记录季节变化
        
        Args:
            season_name: 季节名
            description: 描述
            time_display: 时间显示
        """
        self.log(LogLevel.SEASON, "季节变化", f"{season_name}: {description}", time_display)
        
    def log_event(self, event_title: str, event_description: str, time_display: str = ""):
        """
        记录事件
        
        Args:
            event_title: 事件标题
            event_description: 事件描述
            time_display: 时间显示
        """
        self.log(LogLevel.IMPORTANT, event_title, event_description, time_display)
        
    def log_cultivation_promotion(self, character_name: str, old_level: str, new_level: str, time_display: str = ""):
        """
        记录修为突破
        
        Args:
            character_name: 角色名
            old_level: 旧修为
            new_level: 新修为
            time_display: 时间显示
        """
        self.log(LogLevel.PROMOTION, "修为突破", f"{character_name} 从{old_level}突破到{new_level}！", time_display)
        
    def log_daily_summary(self, time_display: str):
        """
        记录每日总结
        
        Args:
            time_display: 时间显示
        """
        if not self.world:
            return
            
        # 获取所有人物
        characters = self.world.get_all_characters()
        
        self.log(LogLevel.INFO, "每日总结", f"青溪镇今日共有 {len(characters)} 位居民", time_display)
        
    def generate_character_activities(self, hour: int) -> List[Dict[str, str]]:
        """
        生成角色活动（基于职业）
        
        Args:
            hour: 当前小时
            
        Returns:
            角色活动列表
        """
        if not self.world:
            return []
            
        activities = []
        characters = self.world.get_all_characters()
        
        for char in characters:
            if not char.occupation:
                continue
                
            # 获取职业信息
            profession = self.world.get_profession(char.occupation)
            if not profession:
                continue
                
            # 判断是否在工作时间
            if profession.work_hours_start <= hour < profession.work_hours_end:
                # 随机选择活动
                import random
                activity = profession.get_random_activity(random.Random())
                location_id = profession.get_random_location(random.Random())
                location_name = self.world.get_location(location_id).name if location_id else ""
                
                activities.append({
                    'character': char.name,
                    'profession': char.occupation,
                    'activity': activity,
                    'location': location_name
                })
            else:
                # 非工作时间可能在休息
                activities.append({
                    'character': char.name,
                    'profession': char.occupation,
                    'activity': '休息中',
                    'location': '家中'
                })
                
        return activities
        
    def set_time_display(self, time_display: str):
        """设置当前时间显示"""
        self._current_time_display = time_display
        
    def get_logs(self, level: Optional[LogLevel] = None, limit: int = 100) -> List[LogEntry]:
        """
        获取日志
        
        Args:
            level: 日志级别过滤
            limit: 返回数量限制
            
        Returns:
            日志列表
        """
        with self._lock:
            logs = self.logs
            if level:
                logs = [log for log in logs if log.level == level]
            return logs[-limit:]
            
    def clear(self):
        """清空日志"""
        with self._lock:
            self.logs.clear()
            
    def get_recent_logs(self, count: int = 10) -> str:
        """
        获取最近的日志（格式化字符串）
        
        Args:
            count: 日志数量
            
        Returns:
            格式化的日志字符串
        """
        recent = self.get_logs(limit=count)
        if not recent:
            return "暂无日志"
            
        lines = ["=" * 50, "最近动态", "=" * 50]
        for log in recent:
            prefix = {
                LogLevel.SEASON: "🌿",
                LogLevel.PROMOTION: "🎉",
                LogLevel.IMPORTANT: "⭐",
                LogLevel.INFO: "📌",
                LogLevel.DEBUG: "💬"
            }.get(log.level, "•")
            
            lines.append(f"{prefix} [{log.time_display}] {log.message}")
            
        return "\n".join(lines)


class CharacterActivityTracker:
    """
    角色活动追踪器
    追踪每个角色的当前状态和活动
    """
    
    def __init__(self, world_definition=None):
        self.world = world_definition
        self._activities: Dict[str, Dict[str, Any]] = {}
        
    def set_world(self, world_definition):
        """设置世界定义"""
        self.world = world_definition
        
    def update_activity(self, character_id: str, activity: str, location: str, hour: int):
        """
        更新角色活动
        
        Args:
            character_id: 角色ID
            activity: 活动
            location: 地点
            hour: 小时
        """
        self._activities[character_id] = {
            'activity': activity,
            'location': location,
            'hour': hour,
            'last_update': time.time()
        }
        
    def get_activity(self, character_id: str) -> Optional[Dict[str, Any]]:
        """获取角色当前活动"""
        return self._activities.get(character_id)
        
    def get_all_activities(self) -> Dict[str, Dict[str, Any]]:
        """获取所有角色活动"""
        return self._activities.copy()
        
    def generate_status_report(self) -> str:
        """生成状态报告"""
        if not self.world:
            return "无世界定义"
            
        lines = ["青溪镇当前状态", "=" * 40]
        
        # 按地点分组
        by_location: Dict[str, List[str]] = {}
        for char_id, activity in self._activities.items():
            char = self.world.get_character(char_id)
            if not char:
                continue
                
            loc = activity.get('location', '未知')
            if loc not in by_location:
                by_location[loc] = []
            by_location[loc].append(f"{char.name}({activity.get('activity', '休息')})")
            
        # 输出各地点的人物
        for location, chars in sorted(by_location.items()):
            lines.append(f"\n📍 {location}:")
            for char_info in chars:
                lines.append(f"   • {char_info}")
                
        return "\n".join(lines)
