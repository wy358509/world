"""
时间推演引擎 - Simulation Engine
负责时间推进、事件生成与数据持久化
"""
import os
import random
from typing import List, Dict, Optional
from world.world_definition import WorldDefinition
from simulation.event_library import EventLibrary, EventTriggerType, create_default_event_library


class DeterministicRandom:
    """
    确定性随机数生成器
    基于时间戳生成种子，确保同一时间点产生相同序列
    """

    def __init__(self, seed: int):
        self.seed = seed
        self._state = seed

    def random(self) -> float:
        """生成0-1之间的随机数"""
        self._state = (self._state * 1103515245 + 12345) & 0x7fffffff
        return self._state / 0x7fffffff

    def choice(self, seq: List):
        """从序列中随机选择一个元素"""
        if not seq:
            return None
        index = int(self.random() * len(seq))
        return seq[index]

    def randint(self, a: int, b: int) -> int:
        """生成a到b之间的随机整数"""
        return a + int(self.random() * (b - a + 1))

    def shuffle(self, seq: List) -> List:
        """打乱序列顺序"""
        result = list(seq)
        for i in range(len(result) - 1, 0, -1):
            j = int(self.random() * (i + 1))
            result[i], result[j] = result[j], result[i]
        return result


class GameTime:
    """
    游戏时间系统
    管理年/月/日/时以及季节、时辰计算
    """

    MONTHS_OF_YEAR = 12
    DAYS_OF_MONTH = 30
    HOURS_OF_DAY = 24

    SEASONS = {1: "春", 2: "春", 3: "春", 4: "夏", 5: "夏", 6: "夏",
               7: "秋", 8: "秋", 9: "秋", 10: "冬", 11: "冬", 12: "冬"}

    TIME_PERIODS = {
        0: "子时", 1: "丑时", 2: "寅时", 3: "寅时",
        4: "卯时", 5: "辰时", 6: "巳时", 7: "午时",
        8: "未时", 9: "申时", 10: "酉时", 11: "戌时",
        12: "亥时", 13: "子时", 14: "丑时", 15: "寅时",
        16: "卯时", 17: "辰时", 18: "巳时", 19: "午时",
        20: "未时", 21: "申时", 22: "酉时", 23: "戌时"
    }

    WEATHERS = ["晴", "多云", "阴", "小雨", "大雾"]

    def __init__(self, year: int = 328, month: int = 1, day: int = 1, hour: int = 8):
        self.year = year
        self.month = month
        self.day = day
        self.hour = hour
        self.weather = "晴"

    def get_timestamp_seed(self) -> int:
        """
        获取时间戳种子
        公式: year×1000000 + month×10000 + day×100 + hour
        用于确定性随机数生成
        """
        return self.year * 1000000 + self.month * 10000 + self.day * 100 + self.hour

    def get_season(self) -> str:
        """获取当前季节"""
        return self.SEASONS.get(self.month, "春")

    def get_time_period(self) -> str:
        """获取当前时辰"""
        return self.TIME_PERIODS.get(self.hour, "子时")

    def format_time_long(self) -> str:
        """格式化长时间显示"""
        return f"{self.year}年{self.month}月{self.day}日 {self.get_time_period()}"

    def format_time_short(self) -> str:
        """格式化短时间显示"""
        return f"{self.year}/{self.month:02d}/{self.day:02d} {self.hour:02d}:00"

    def advance_hour(self):
        """推进一小时"""
        self.hour += 1
        if self.hour >= self.HOURS_OF_DAY:
            self.hour = 0
            self._advance_day()

    def advance_day(self):
        """推进一天"""
        self.day += 1
        if self.day > self.DAYS_OF_MONTH:
            self.day = 1
            self._advance_month()

    def advance_month(self):
        """推进一月"""
        self.month += 1
        if self.month > self.MONTHS_OF_YEAR:
            self.month = 1
            self._advance_year()

    def set_time(self, year: int, month: int, day: int, hour: int):
        """设置时间"""
        self.year = year
        self.month = month
        self.day = day
        self.hour = hour

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "year": self.year,
            "month": self.month,
            "day": self.day,
            "hour": self.hour
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'GameTime':
        """从字典创建"""
        return cls(
            year=data.get("year", 328),
            month=data.get("month", 1),
            day=data.get("day", 1),
            hour=data.get("hour", 8)
        )

    def _advance_day(self):
        """推进一天（内部方法）"""
        self.day += 1
        if self.day > self.DAYS_OF_MONTH:
            self.day = 1
            self._advance_month()

    def _advance_month(self):
        """推进一月（内部方法）"""
        self.month += 1
        if self.month > self.MONTHS_OF_YEAR:
            self.month = 1
            self._advance_year()

    def _advance_year(self):
        """推进一年（内部方法）"""
        self.year += 1


class Event:
    """
    事件类
    表示小镇中发生的具体事件
    """

    def __init__(self, event_id: str, category: str, title: str, description: str,
                 location_id: str, character_ids: List[str], importance: int,
                 game_time: GameTime):
        self.id = event_id
        self.category = category
        self.title = title
        self.description = description
        self.location_id = location_id
        self.character_ids = character_ids
        self.importance = importance
        self.game_time = game_time

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "id": self.id,
            "category": self.category,
            "title": self.title,
            "description": self.description,
            "location_id": self.location_id,
            "character_ids": self.character_ids,
            "importance": self.importance,
            "year": self.game_time.year,
            "month": self.game_time.month,
            "day": self.game_time.day,
            "hour": self.game_time.hour
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Event':
        """从字典创建"""
        game_time = GameTime(
            year=data["year"],
            month=data["month"],
            day=data["day"],
            hour=data["hour"]
        )
        return cls(
            event_id=data["id"],
            category=data["category"],
            title=data["title"],
            description=data["description"],
            location_id=data["location_id"],
            character_ids=data["character_ids"],
            importance=data["importance"],
            game_time=game_time
        )

    def get_omniscient_view(self, world: WorldDefinition) -> str:
        """上帝视角描述"""
        location = world.get_location(self.location_id)
        characters = [world.get_character(cid) for cid in self.character_ids if world.get_character(cid)]
        chars_desc = "、".join([c.name for c in characters]) if characters else "无人"
        return f"""
【{self.category}】{self.title}

时间：{self.game_time.format_time_long()}
地点：{location.name if location else '未知'}
涉及人物：{chars_desc}

{self.description}
"""

    def get_character_view(self, world: WorldDefinition, character_id: str) -> str:
        """特定人物视角描述"""
        character = world.get_character(character_id)
        if not character:
            return self.get_omniscient_view(world)

        location = world.get_location(self.location_id)
        if self.location_id == character.location:
            return f"""
【{self.category}】{self.title}

作为 {character.name}，你亲身经历了这件事。

时间：{self.game_time.format_time_long()}
地点：{location.name if location else '未知'}

{self.description}
"""
        else:
            return f"""
【{self.category}】{self.title}

你听说了 {location.name if location else '某处'} 发生的事，
但当时你并不在场。

{self.description}
"""

    def get_location_view(self, world: WorldDefinition) -> str:
        """地点视角描述"""
        location = world.get_location(self.location_id)
        if not location:
            return self.get_omniscient_view(world)
        return f"""
【{self.category}】{self.title}

地点：{location.name}

作为 {location.name} 的视角，你观察到了：

{self.description}
"""


class EventStorage:
    """
    事件存储系统
    将事件按年份存储到JSON文件
    """

    def __init__(self, data_dir: str = "data"):
        import os
        self.data_dir = data_dir
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

    def _get_filename(self, year: int) -> str:
        """获取年份对应的文件名"""
        return f"{self.data_dir}/events_{year}.json"

    def save_event(self, event: Event):
        """保存单个事件"""
        import json
        filename = self._get_filename(event.game_time.year)

        data = []
        if os.path.exists(filename):
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                data = []

        data.append(event.to_dict())

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_events(self, year: int) -> List[Dict]:
        """加载指定年份的所有事件"""
        import json
        import os
        filename = self._get_filename(year)

        if not os.path.exists(filename):
            return []

        try:
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def get_events_at_time(self, game_time: GameTime) -> List[Event]:
        """获取指定时间的所有事件"""
        all_event_dicts = self.load_events(game_time.year)
        events = []
        for event_dict in all_event_dicts:
            if (event_dict["month"] == game_time.month and
                event_dict["day"] == game_time.day and
                event_dict["hour"] == game_time.hour):
                events.append(Event.from_dict(event_dict))
        return events

    def get_stored_years(self) -> List[int]:
        """获取已存储的所有年份"""
        import os
        years = []
        if os.path.exists(self.data_dir):
            for filename in os.listdir(self.data_dir):
                if filename.startswith("events_") and filename.endswith(".json"):
                    try:
                        year = int(filename[7:-5])
                        years.append(year)
                    except ValueError:
                        pass
        return sorted(years)

    def clear_all(self):
        """清除所有存储的事件"""
        import os
        import shutil
        if os.path.exists(self.data_dir):
            shutil.rmtree(self.data_dir)
            os.makedirs(self.data_dir)


class GameStateStorage:
    """
    游戏状态存储系统
    保存和加载游戏进度
    """

    def __init__(self, data_dir: str = "data"):
        import os
        self.data_dir = data_dir
        self.state_file = f"{data_dir}/game_state.json"
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

    def save_state(self, time_data: Dict, perspective_data: Dict):
        """保存游戏状态"""
        import json
        state = {
            "time_system": time_data,
            "perspective": perspective_data
        }
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    def load_state(self) -> Optional[Dict]:
        """加载游戏状态"""
        import json
        import os
        if not os.path.exists(self.state_file):
            return None
        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return None

    def clear_state(self):
        """清除游戏状态"""
        import os
        if os.path.exists(self.state_file):
            os.remove(self.state_file)


class SimulationEngine:
    """
    时间推演引擎核心类
    整合时间管理、事件生成、存储系统、事件库系统
    """

    def __init__(self, world: WorldDefinition, use_database: bool = True):
        self.world = world
        self.game_time = GameTime()

        # 根据配置选择使用数据库存储或JSON存储
        if use_database:
            from simulation.database_storage import DBEventStorage, DBGameStateStorage
            self.event_storage = DBEventStorage()
            self.state_storage = DBGameStateStorage()
        else:
            self.event_storage = EventStorage()
            self.state_storage = GameStateStorage()

        self.event_library: EventLibrary = create_default_event_library()
        self._rng: Optional[DeterministicRandom] = None

    def set_time(self, year: int, month: int, day: int, hour: int):
        """设置时间"""
        self.game_time.set_time(year, month, day, hour)
        self._rng = None

    def get_rng(self) -> DeterministicRandom:
        """获取确定性随机数生成器"""
        seed = self.game_time.get_timestamp_seed()
        if self._rng is None:
            self._rng = DeterministicRandom(seed)
        return self._rng

    def advance_time(self, hours: int = 1):
        """推进时间"""
        previous_day = self.game_time.day
        previous_month = self.game_time.month
        previous_year = self.game_time.year

        for _ in range(hours):
            self.game_time.advance_hour()

        current_day = self.game_time.day
        current_month = self.game_time.month
        current_year = self.game_time.year

        if current_year > previous_year:
            self._on_new_year()
        elif current_month > previous_month:
            self._on_new_month()
        elif current_day > previous_day:
            self._on_new_day()

        self._rng = None

    def _on_new_day(self):
        """新的一天触发的事件"""
        pass

    def _on_new_month(self):
        """新的一月触发的事件"""
        pass

    def _on_new_year(self):
        """新的一年触发的事件"""
        self._advance_character_ages()
        self._attempt_cultivation_promotion()

    def _advance_character_ages(self):
        """推进所有人物年龄（年度更新）"""
        from database import CharacterRepository, get_database
        char_repo = CharacterRepository(get_database())
        char_repo.increment_age_all()
        # 刷新世界缓存
        self.world.reload()

    def _attempt_cultivation_promotion(self):
        """尝试修为提升，返回突破信息列表"""
        rng = DeterministicRandom(self.game_time.get_timestamp_seed())
        promotions = []

        for character in self.world.get_all_characters():
            if character.cultivation_level == "凡人":
                continue

            if not self.world.rules.can_promote(character):
                continue

            chance = self.world.rules.get_promotion_chance(character)
            if rng.random() < chance:
                old_level = character.cultivation_level
                success = self.world.rules.promote_cultivation(character)
                if success:
                    new_level = character.cultivation_level

                    # 更新到数据库
                    self.world.update_character(character.id, {
                        'cultivation_level': new_level
                    })

                    event_id = f"{self.game_time.get_timestamp_seed()}_promotion_{character.id}"
                    event = Event(
                        event_id=event_id,
                        category="修炼突破",
                        title=f"{character.name}修为突破",
                        description=f"{character.name}经过一年的刻苦修炼，修为从{old_level}突破至{new_level}！",
                        location_id=character.location,
                        character_ids=[character.id],
                        importance=4,
                        game_time=GameTime(
                            self.game_time.year,
                            self.game_time.month,
                            self.game_time.day,
                            self.game_time.hour
                        )
                    )
                    self.event_storage.save_event(event)
                    promotions.append({
                        "character_name": character.name,
                        "old_level": old_level,
                        "new_level": new_level
                    })

        return promotions

    def generate_events_at_current_time(self) -> List[Event]:
        """
        在当前时间点生成事件
        首先尝试从存储加载，若无则生成新事件
        """
        stored_events = self.event_storage.get_events_at_time(self.game_time)
        if stored_events:
            return stored_events

        new_events = self._generate_events()
        for event in new_events:
            self.event_storage.save_event(event)
        return new_events

    def _generate_events(self) -> List[Event]:
        """
        生成新事件（基于事件库系统）
        优先检查必定触发事件，然后检查随机触发事件
        """
        rng = self.get_rng()
        events = []

        # 构建当前上下文
        context = {
            "time": {
                "year": self.game_time.year,
                "month": self.game_time.month,
                "day": self.game_time.day,
                "hour": self.game_time.hour
            }
        }

        # 1. 检查必定触发事件（只在每天8点生成，避免同一天重复触发）
        if self.game_time.hour == 8:
            mandatory_events = self.event_library.get_applicable_mandatory_events(context)
            for event_template in mandatory_events:
                event_id = f"{self.game_time.get_timestamp_seed()}_{event_template.event_id}"
                
                # 选择地点和人物
                location_id = self._select_location(event_template, rng)
                char_ids = self._select_characters(event_template, rng)
                
                # 格式化描述
                description = self._format_description(event_template, char_ids)
                
                event = Event(
                    event_id=event_id,
                    category=event_template.category,
                    title=event_template.title,
                    description=description,
                    location_id=location_id,
                    character_ids=char_ids,
                    importance=event_template.importance,
                    game_time=GameTime(
                        self.game_time.year,
                        self.game_time.month,
                        self.game_time.day,
                        self.game_time.hour
                    )
                )
                events.append(event)

        # 2. 检查随机触发事件
        random_events = self.event_library.get_events_by_trigger_type(EventTriggerType.RANDOM)
        for event_template in random_events:
            # 计算性格加成后的触发概率
            final_probability = self._calculate_personality_bonus(event_template, rng)
            if rng.random() < final_probability:
                # 检查触发条件（如果有）
                if event_template.trigger_conditions:
                    if not self.event_library.check_trigger_conditions(event_template, context):
                        continue

                event_id = f"{self.game_time.get_timestamp_seed()}_{event_template.event_id}_{len(events)}"

                # 选择地点和人物
                location_id = self._select_location(event_template, rng)
                char_ids = self._select_characters(event_template, rng)

                # 格式化描述
                description = self._format_description(event_template, char_ids)

                event = Event(
                    event_id=event_id,
                    category=event_template.category,
                    title=event_template.title,
                    description=description,
                    location_id=location_id,
                    character_ids=char_ids,
                    importance=event_template.importance,
                    game_time=GameTime(
                        self.game_time.year,
                        self.game_time.month,
                        self.game_time.day,
                        self.game_time.hour
                    )
                )
                events.append(event)

        return events

    def _select_location(self, event_template, rng) -> str:
        """
        为事件选择地点
        
        Args:
            event_template: 事件模板
            rng: 随机数生成器
            
        Returns:
            str: 地点ID
        """
        if event_template.possible_locations:
            return rng.choice(event_template.possible_locations)
        
        locations = list(self.world.get_all_locations().keys())
        return rng.choice(locations) if locations else "town_center"

    def _select_characters(self, event_template, rng) -> List[str]:
        """
        为事件选择人物
        
        Args:
            event_template: 事件模板
            rng: 随机数生成器
            
        Returns:
            List[str]: 人物ID列表
        """
        char_ids = []
        
        if event_template.possible_characters:
            if rng.random() < 0.7:
                char_id = rng.choice(event_template.possible_characters)
                char_ids = [char_id]
        else:
            characters = self.world.get_all_characters()
            if characters and rng.random() < 0.5:
                char = rng.choice(characters)
                char_ids = [char.id]
        
        return char_ids

    def _calculate_personality_bonus(self, event_template, rng) -> float:
        """
        计算性格加成后的触发概率

        Args:
            event_template: 事件模板
            rng: 随机数生成器

        Returns:
            float: 加成后的触发概率
        """
        from world.personality import Personality

        base_probability = event_template.trigger_probability

        # 如果事件没有指定可能的人物，则不应用性格加成
        if not event_template.possible_characters:
            return base_probability

        # 选择可能参与事件的人物
        potential_chars = event_template.possible_characters
        if not potential_chars:
            return base_probability

        # 随机选择一个人物来计算加成
        char_id = rng.choice(potential_chars)
        character = self.world.get_character(char_id)

        if not character:
            return base_probability

        # 创建性格对象
        try:
            personality = Personality.from_strings(
                character.personality_moral,
                character.personality_order
            )
        except:
            return base_probability

        # 获取事件标签加成
        bonus_multiplier = personality.get_bonus_for_event(event_template.event_tags)

        # 返回加成后的概率（不超过1.0）
        final_probability = min(base_probability * bonus_multiplier, 1.0)
        return final_probability

    def _format_description(self, event_template, char_ids: List[str]) -> str:
        """
        格式化事件描述
        
        Args:
            event_template: 事件模板
            char_ids: 人物ID列表
            
        Returns:
            str: 格式化后的描述
        """
        description = event_template.description_template
        
        if "{character_name}" in description and char_ids:
            character = self.world.get_character(char_ids[0])
            if character:
                description = description.replace("{character_name}", character.name)
        
        return description

    def save_game_state(self, perspective_type: str, perspective_target_id: str = None):
        """保存游戏状态"""
        time_data = self.game_time.to_dict()
        perspective_data = {
            "type": perspective_type,
            "target_id": perspective_target_id
        }
        self.state_storage.save_state(time_data, perspective_data)

    def load_game_state(self) -> Optional[Dict]:
        """加载游戏状态"""
        return self.state_storage.load_state()

    def apply_game_state(self, state: Dict):
        """应用已加载的游戏状态"""
        if not state:
            return

        time_data = state.get("time_system", {})
        if time_data:
            self.game_time.set_time(
                year=time_data.get("year", 328),
                month=time_data.get("month", 1),
                day=time_data.get("day", 1),
                hour=time_data.get("hour", 8)
            )

    def get_storage_info(self) -> Dict:
        """获取存储信息"""
        years = self.event_storage.get_stored_years()
        total_events = sum(len(self.event_storage.load_events(y)) for y in years)
        return {
            "stored_years": years,
            "year_count": len(years),
            "total_events": total_events
        }

    def clear_all_data(self):
        """清除所有数据"""
        self.event_storage.clear_all()
        self.state_storage.clear_state()

    def auto_advance_year(self) -> Dict:
        """
        自动推演一年，返回每天的事件
        返回格式：{
            "year": 年份,
            "months": {
                "1": {"days": { "1": [events], "2": [events], ... }},
                ...
            },
            "promotions": [{"character": 角色名, "from": 旧修为, "to": 新修为}, ...]
        }
        """
        result = {
            "year": self.game_time.year,
            "months": {},
            "promotions": []
        }

        starting_year = self.game_time.year

        # 使用游戏时间系统定义的每月天数（30天）
        days_per_month = GameTime.DAYS_OF_MONTH

        for month in range(1, 13):
            result["months"][str(month)] = {"days": {}}

            for day in range(1, days_per_month + 1):
                day_events = []
                # 每天记录3个时间点的事件（辰时、午时、酉时）
                for hour in [8, 12, 18]:
                    self.set_time(starting_year, month, day, hour)
                    events = self.generate_events_at_current_time()
                    if events:
                        day_events.extend(events)
                
                if day_events:
                    result["months"][str(month)]["days"][str(day)] = day_events

        # 年度更新：年龄+1和修为突破检查（只在年末执行一次）
        self.set_time(starting_year, 12, 30, 8)
        self._advance_character_ages()
        promotion_events = self._attempt_cultivation_promotion()
        for prom in promotion_events:
            result["promotions"].append({
                "character": prom.get("character_name", ""),
                "from": prom.get("old_level", ""),
                "to": prom.get("new_level", "")
            })

        self.set_time(starting_year + 1, 1, 1, 8)
        return result
