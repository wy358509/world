"""
数据库系统模块 - Database System
基于SQLite的数据持久化系统
"""
import sqlite3
import os
from typing import Dict, List, Optional, Any
from contextlib import contextmanager


class Database:
    """
    SQLite数据库管理类
    管理数据库连接、创建表、基础CRUD操作
    """

    def __init__(self, db_path: str = "data/world.db"):
        """
        初始化数据库

        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path
        self._ensure_directory()
        self._init_database()

    def _ensure_directory(self):
        """确保数据库目录存在"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)

    @contextmanager
    def get_connection(self):
        """
        获取数据库连接的上下文管理器

        Yields:
            sqlite3.Connection: 数据库连接
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def _init_database(self):
        """初始化数据库表结构"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 创建人物表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS characters (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    age INTEGER DEFAULT 0,
                    age_display TEXT DEFAULT '不详',
                    gender TEXT NOT NULL,
                    cultivation_level TEXT NOT NULL,
                    cultivation_layer INTEGER DEFAULT 1,
                    faction TEXT DEFAULT '',
                    location TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    personality TEXT DEFAULT '',
                    occupation TEXT DEFAULT '',
                    profession_level INTEGER DEFAULT 1,
                    profession_experience INTEGER DEFAULT 0,
                    relationships TEXT DEFAULT '{}',
                    status TEXT DEFAULT 'normal',
                    spirit_root TEXT DEFAULT '五灵根',
                    cultivation_progress INTEGER DEFAULT 0,
                    personality_moral TEXT DEFAULT '中立',
                    personality_order TEXT DEFAULT '中立',
                    lifespan INTEGER DEFAULT 0,
                    lifespan_extended INTEGER DEFAULT 0,
                    breakthrough_items TEXT DEFAULT '[]',
                    created_at INTEGER DEFAULT (strftime('%s', 'now')),
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)

            # 创建地点表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS locations (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    location_type TEXT DEFAULT '',
                    description TEXT DEFAULT '',
                    capacity INTEGER DEFAULT 0,
                    importance INTEGER DEFAULT 1,
                    created_at INTEGER DEFAULT (strftime('%s', 'now')),
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)

            # 创建势力表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS factions (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    faction_type TEXT DEFAULT '',
                    leader TEXT DEFAULT '',
                    description TEXT DEFAULT '',
                    influence INTEGER DEFAULT 1,
                    created_at INTEGER DEFAULT (strftime('%s', 'now')),
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)

            # 创建事件表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    location_id TEXT DEFAULT '',
                    character_ids TEXT DEFAULT '[]',
                    importance INTEGER DEFAULT 2,
                    event_year INTEGER NOT NULL,
                    event_month INTEGER NOT NULL,
                    event_day INTEGER NOT NULL,
                    event_hour INTEGER NOT NULL,
                    event_tags TEXT DEFAULT '[]',
                    created_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)

            # 创建修为等级表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cultivation_levels (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    level_name TEXT NOT NULL UNIQUE,
                    min_age INTEGER DEFAULT 0,
                    max_age INTEGER DEFAULT 100,
                    max_layer INTEGER DEFAULT 10,
                    description TEXT DEFAULT ''
                )
            """)

            # 创建灵根类型表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS spirit_roots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    root_name TEXT NOT NULL UNIQUE,
                    promotion_chance REAL DEFAULT 0.0,
                    max_level TEXT DEFAULT '炼气期',
                    description TEXT DEFAULT ''
                )
            """)

            # 创建性格类型表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS personality_types (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    moral TEXT NOT NULL,
                    "order" TEXT NOT NULL,
                    type_name TEXT NOT NULL UNIQUE,
                    description TEXT DEFAULT '',
                    bonus_tags TEXT DEFAULT '[]',
                    bonus_multiplier REAL DEFAULT 1.0,
                    penalty_tags TEXT DEFAULT '[]',
                    penalty_multiplier REAL DEFAULT 1.0
                )
            """)

            # 创建货币表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS currency (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    spirit_stones INTEGER DEFAULT 0,
                    fragments INTEGER DEFAULT 0,
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)
            
            # 创建矿物表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS minerals (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    mineral_type TEXT NOT NULL,
                    element TEXT DEFAULT '无',
                    rarity INTEGER DEFAULT 1,
                    description TEXT DEFAULT '',
                    usage TEXT DEFAULT '',
                    base_price INTEGER DEFAULT 0,
                    created_at INTEGER DEFAULT (strftime('%s', 'now')),
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)
            
            # 创建仙法表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS spells (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    spell_type TEXT NOT NULL,
                    element TEXT DEFAULT '无',
                    level INTEGER DEFAULT 1,
                    description TEXT DEFAULT '',
                    effect TEXT DEFAULT '',
                    mana_cost INTEGER DEFAULT 10,
                    cooldown INTEGER DEFAULT 1,
                    range TEXT DEFAULT '近程',
                    created_at INTEGER DEFAULT (strftime('%s', 'now')),
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)
            
            # 创建物品表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    item_type TEXT NOT NULL,
                    tier TEXT DEFAULT '练气期',
                    rarity INTEGER DEFAULT 1,
                    description TEXT DEFAULT '',
                    effect TEXT DEFAULT '',
                    base_price INTEGER DEFAULT 0,
                    created_at INTEGER DEFAULT (strftime('%s', 'now')),
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)
            
            # 创建职业表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS professions (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    category TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    possible_activities TEXT DEFAULT '[]',
                    possible_locations TEXT DEFAULT '[]',
                    monthly_income_min INTEGER DEFAULT 0,
                    monthly_income_max INTEGER DEFAULT 0,
                    work_hours_start INTEGER DEFAULT 6,
                    work_hours_end INTEGER DEFAULT 18,
                    residence_areas TEXT DEFAULT '[]',
                    base_stats_requirement TEXT DEFAULT '{}',
                    created_at INTEGER DEFAULT (strftime('%s', 'now')),
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)
            
            # 创建丹药表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pills (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    pill_type TEXT NOT NULL,
                    target_cultivation TEXT DEFAULT '',
                    effect TEXT DEFAULT '',
                    description TEXT DEFAULT '',
                    ingredients TEXT DEFAULT '[]',
                    rarity INTEGER DEFAULT 1,
                    base_price INTEGER DEFAULT 0,
                    success_rate INTEGER DEFAULT 50,
                    created_at INTEGER DEFAULT (strftime('%s', 'now')),
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)
            
            # 创建人物背包表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS inventory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    character_id TEXT NOT NULL,
                    item_type TEXT NOT NULL,
                    item_id TEXT NOT NULL,
                    item_name TEXT NOT NULL,
                    quantity INTEGER DEFAULT 1,
                    acquired_at INTEGER DEFAULT (strftime('%s', 'now')),
                    UNIQUE(character_id, item_type, item_id)
                )
            """)
            
            # 创建商店表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS shops (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    location_id TEXT NOT NULL,
                    shop_type TEXT DEFAULT 'general',
                    description TEXT DEFAULT '',
                    items TEXT DEFAULT '[]',
                    pills TEXT DEFAULT '[]',
                    minerals TEXT DEFAULT '[]',
                    created_at INTEGER DEFAULT (strftime('%s', 'now')),
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)
            
            # 创建任务表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    task_type TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    difficulty INTEGER DEFAULT 1,
                    requirements TEXT DEFAULT '{}',
                    rewards TEXT DEFAULT '{}',
                    time_limit INTEGER DEFAULT 0,
                    created_at INTEGER DEFAULT (strftime('%s', 'now')),
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)
            
            # 创建人物任务记录表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS character_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    character_id TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    progress INTEGER DEFAULT 0,
                    started_at INTEGER DEFAULT (strftime('%s', 'now')),
                    completed_at INTEGER,
                    UNIQUE(character_id, task_id)
                )
            """)
            
            # 创建游戏状态表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS game_state (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    current_year INTEGER DEFAULT 328,
                    current_month INTEGER DEFAULT 1,
                    current_day INTEGER DEFAULT 1,
                    current_hour INTEGER DEFAULT 8,
                    perspective_type TEXT DEFAULT 'omniscient',
                    perspective_target_id TEXT,
                    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)

            # 创建事件模板表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS event_templates (
                    id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description_template TEXT DEFAULT '',
                    trigger_type TEXT DEFAULT 'RANDOM',
                    trigger_probability REAL DEFAULT 0.3,
                    importance INTEGER DEFAULT 2,
                    possible_locations TEXT DEFAULT '[]',
                    possible_characters TEXT DEFAULT '[]',
                    event_tags TEXT DEFAULT '[]',
                    trigger_conditions TEXT DEFAULT '[]',
                    created_at INTEGER DEFAULT (strftime('%s', 'now'))
                )
            """)

            # 创建索引
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_year ON events(event_year)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_month ON events(event_month)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_day ON events(event_day)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_characters_location ON characters(location)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_characters_faction ON characters(faction)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_location ON events(location_id)")

    def execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        """
        执行SQL语句

        Args:
            sql: SQL语句
            params: 参数元组

        Returns:
            sqlite3.Cursor: 游标对象
        """
        with self.get_connection() as conn:
            return conn.cursor().execute(sql, params)

    def fetch_one(self, sql: str, params: tuple = ()) -> Optional[sqlite3.Row]:
        """
        获取单条记录

        Args:
            sql: SQL语句
            params: 参数元组

        Returns:
            Optional[sqlite3.Row]: 单条记录或None
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            return cursor.fetchone()

    def fetch_all(self, sql: str, params: tuple = ()) -> List[sqlite3.Row]:
        """
        获取所有记录

        Args:
            sql: SQL语句
            params: 参数元组

        Returns:
            List[sqlite3.Row]: 记录列表
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            return cursor.fetchall()

    def insert(self, table: str, data: Dict[str, Any]) -> bool:
        """
        插入记录

        Args:
            table: 表名
            data: 字段数据字典

        Returns:
            bool: 是否成功
        """
        columns = list(data.keys())
        placeholders = ','.join(['?' for _ in columns])
        sql = f"INSERT OR REPLACE INTO {table} ({','.join(columns)}) VALUES ({placeholders})"
        try:
            with self.get_connection() as conn:
                conn.cursor().execute(sql, tuple(data.values()))
            return True
        except Exception as e:
            print(f"Insert error: {e}")
            return False

    def update(self, table: str, data: Dict[str, Any], where: str, where_params: tuple = ()) -> bool:
        """
        更新记录

        Args:
            table: 表名
            data: 字段数据字典
            where: WHERE条件
            where_params: WHERE参数

        Returns:
            bool: 是否成功
        """
        set_clause = ','.join([f"{k} = ?" for k in data.keys()])
        sql = f"UPDATE {table} SET {set_clause}, updated_at = strftime('%s', 'now') WHERE {where}"
        try:
            with self.get_connection() as conn:
                conn.cursor().execute(sql, tuple(data.values()) + where_params)
            return True
        except Exception as e:
            print(f"Update error: {e}")
            return False

    def delete(self, table: str, where: str, where_params: tuple = ()) -> bool:
        """
        删除记录

        Args:
            table: 表名
            where: WHERE条件
            where_params: WHERE参数

        Returns:
            bool: 是否成功
        """
        sql = f"DELETE FROM {table} WHERE {where}"
        try:
            with self.get_connection() as conn:
                conn.cursor().execute(sql, where_params)
            return True
        except Exception as e:
            print(f"Delete error: {e}")
            return False

    def clear_table(self, table: str) -> bool:
        """
        清空表

        Args:
            table: 表名

        Returns:
            bool: 是否成功
        """
        try:
            with self.get_connection() as conn:
                conn.cursor().execute(f"DELETE FROM {table}")
            return True
        except Exception as e:
            print(f"Clear table error: {e}")
            return False

    def row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        """
        将sqlite3.Row转换为字典

        Args:
            row: 数据库行

        Returns:
            Dict[str, Any]: 字典
        """
        if row is None:
            return {}
        return dict(zip(row.keys(), row))


# 全局数据库实例
_global_db: Optional[Database] = None


def get_database(db_path: str = "data/world.db") -> Database:
    """
    获取全局数据库实例（单例模式）

    Args:
        db_path: 数据库路径

    Returns:
        Database: 数据库实例
    """
    global _global_db
    if _global_db is None:
        _global_db = Database(db_path)
    return _global_db


def reset_database(db_path: str = "data/world.db") -> Database:
    """
    重置全局数据库实例

    Args:
        db_path: 数据库路径

    Returns:
        Database: 新的数据库实例
    """
    global _global_db
    _global_db = Database(db_path)
    return _global_db