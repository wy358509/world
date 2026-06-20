"""
时间推演引擎 - Simulation Engine
负责时间推进、事件生成与数据持久化
"""
import os
import random
from typing import List, Dict, Optional, Any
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

    def _check_profession_progress(self):
        """
        检查职业进度
        每年增加职业经验，经验满则晋级
        
        Returns:
            晋级信息列表
        """
        promotions = []
        rng = DeterministicRandom(self.game_time.get_timestamp_seed())
        
        for character in self.world.get_all_characters():
            if not character.occupation:
                continue
            
            # 获取职业信息
            profession = self.world.get_profession(character.occupation)
            if not profession:
                continue
            
            # 每年增加职业经验（根据职业类型）
            experience_gain = rng.randint(10, 30)  # 每年增加10-30点经验
            character.add_profession_experience(experience_gain)
            
            # 检查是否可以晋级
            if character.can_promote_profession():
                old_level = character.profession_level
                old_level_name = character.get_profession_level_name()
                
                # 执行晋级
                character.promote_profession()
                new_level_name = character.get_profession_level_name()
                
                # 更新到数据库
                self.world.update_character(character.id, {
                    'profession_level': character.profession_level,
                    'profession_experience': character.profession_experience
                })
                
                # 生成晋级事件
                event_id = f"{self.game_time.get_timestamp_seed()}_profession_promotion_{character.id}"
                event = Event(
                    event_id=event_id,
                    category="职业晋级",
                    title=f"{character.name}职业晋级",
                    description=f"{character.name}经过一年的刻苦磨练，职业等级从{old_level_name}晋升至{new_level_name}！",
                    location_id=character.location,
                    character_ids=[character.id],
                    importance=3,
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
                    "old_level": old_level_name,
                    "new_level": new_level_name
                })
            else:
                # 只更新经验
                self.world.update_character(character.id, {
                    'profession_experience': character.profession_experience
                })
        
        return promotions

    def _check_cultivation_breakthrough(self):
        """
        检查修为突破（需要丹药或机缘）
        大境界突破（筑基、金丹、元婴、化神）需要突破物品
        
        Returns:
            突破信息列表
        """
        breakthroughs = []
        
        # 大境界突破所需物品
        breakthrough_requirements = {
            "筑基期": ["筑基丹"],
            "金丹期": ["金丹丹", "天灵石"],
            "元婴期": ["元婴丹", "九转玄铁"],
            "化神期": ["化神丹", "星辰铁", "天灵石"]
        }
        
        for character in self.world.get_all_characters():
            if character.cultivation_level == "凡人":
                continue
            
            # 检查是否可以突破（经验满）
            if character.cultivation_progress < 100:
                continue
            
            # 检查灵根限制
            if not self.world.rules.can_promote(character):
                continue
            
            next_level = self._get_next_cultivation_level(character.cultivation_level)
            if not next_level:
                continue
            
            # 检查是否是大境界突破
            is_major_breakthrough = next_level in breakthrough_requirements
            
            if is_major_breakthrough:
                # 大境界突破需要物品
                required_items = breakthrough_requirements.get(next_level, [])
                has_all_items = all(character.has_breakthrough_item(item) for item in required_items)
                
                if not has_all_items:
                    # 缺少突破物品，无法突破
                    continue
                
                # 消耗突破物品
                for item in required_items:
                    character.remove_breakthrough_item(item)
            
            # 执行突破
            old_level = character.cultivation_level
            success = self.world.rules.promote_cultivation(character)
            
            if success:
                new_level = character.cultivation_level
                character.cultivation_progress = 0
                
                # 更新到数据库
                self.world.update_character(character.id, {
                    'cultivation_level': new_level,
                    'cultivation_progress': 0,
                    'breakthrough_items': character.breakthrough_items
                })
                
                # 生成突破事件
                event_id = f"{self.game_time.get_timestamp_seed()}_cultivation_breakthrough_{character.id}"
                breakthrough_type = "大境界突破" if is_major_breakthrough else "小境界突破"
                event = Event(
                    event_id=event_id,
                    category="修为突破",
                    title=f"{character.name}{breakthrough_type}",
                    description=f"{character.name}修为从{old_level}突破至{new_level}！",
                    location_id=character.location,
                    character_ids=[character.id],
                    importance=4 if is_major_breakthrough else 3,
                    game_time=GameTime(
                        self.game_time.year,
                        self.game_time.month,
                        self.game_time.day,
                        self.game_time.hour
                    )
                )
                self.event_storage.save_event(event)
                
                breakthroughs.append({
                    "character_name": character.name,
                    "old_level": old_level,
                    "new_level": new_level,
                    "is_major": is_major_breakthrough
                })
        
        return breakthroughs

    def _check_character_death(self):
        """
        检查人物是否寿终正寝
        
        Returns:
            死亡人物信息列表
        """
        deaths = []
        
        for character in self.world.get_all_characters():
            if character.age >= character.lifespan:
                # 记录死亡事件
                event_id = f"{self.game_time.get_timestamp_seed()}_death_{character.id}"
                event = Event(
                    event_id=event_id,
                    category="人物死亡",
                    title=f"{character.name}寿终正寝",
                    description=f"{character.name}年寿已尽，安详离世。享年{character.age}岁。",
                    location_id=character.location,
                    character_ids=[character.id],
                    importance=5,
                    game_time=GameTime(
                        self.game_time.year,
                        self.game_time.month,
                        self.game_time.day,
                        self.game_time.hour
                    )
                )
                self.event_storage.save_event(event)
                
                deaths.append({
                    "character_name": character.name,
                    "age": character.age,
                    "location": character.location
                })
        
        # 从数据库中移除死亡人物
        from database import CharacterRepository, get_database
        char_repo = CharacterRepository(get_database())
        for death_info in deaths:
            # 找到对应的人物ID并删除
            for char in self.world.get_all_characters():
                if char.name == death_info["character_name"]:
                    char_repo.delete(char.id)
                    break
        
        # 刷新世界缓存
        self.world.reload()
        
        return deaths
    
    def _get_next_cultivation_level(self, current_level: str) -> Optional[str]:
        """获取下一个修为等级"""
        levels = ["凡人", "炼气期", "筑基期", "金丹期", "元婴期", "化神期"]
        try:
            idx = levels.index(current_level)
            if idx < len(levels) - 1:
                return levels[idx + 1]
        except ValueError:
            pass
        return None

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

        # 3. 检查机缘事件（随机获得物品）
        fortune_events = self._generate_fortune_events(rng)
        events.extend(fortune_events)

        return events

    def _generate_fortune_events(self, rng) -> List[Event]:
        """
        生成机缘事件（随机获得物品）
        
        Args:
            rng: 随机数生成器
            
        Returns:
            List[Event]: 机缘事件列表
        """
        events = []
        
        # 机缘事件触发概率（每天有5%概率触发）
        if rng.random() > 0.05:
            return events
        
        # 随机选择一个角色
        characters = self.world.get_all_characters()
        if not characters:
            return events
        
        character = rng.choice(characters)
        
        # 随机选择获得的物品类型
        item_types = ['pill', 'mineral', 'item']
        item_type = rng.choice(item_types)
        
        # 根据物品类型获取物品
        item_name = ""
        item_id = ""
        
        if item_type == 'pill':
            # 从丹药库随机选择
            from database import PillRepository, get_database
            pill_repo = PillRepository(get_database())
            pills = pill_repo.get_all()
            if pills:
                pill = rng.choice(pills)
                item_name = pill['name']
                item_id = pill['id']
                
        elif item_type == 'mineral':
            # 从矿物库随机选择
            from database import MineralRepository
            mineral_repo = MineralRepository(get_database())
            minerals = mineral_repo.get_all()
            if minerals:
                mineral = rng.choice(minerals)
                item_name = mineral['name']
                item_id = mineral['id']
                
        elif item_type == 'item':
            # 从物品库随机选择
            from database import ItemRepository
            item_repo = ItemRepository(get_database())
            items = item_repo.get_all()
            if items:
                item = rng.choice(items)
                item_name = item['name']
                item_id = item['id']
        
        if not item_name:
            return events
        
        # 添加到角色背包
        from database import InventoryRepository
        inventory_repo = InventoryRepository(get_database())
        
        # 检查是否已有该物品
        existing = inventory_repo.get_by_character_and_item(character.id, item_type, item_id)
        if existing:
            # 增加数量
            inventory_repo.update_quantity(existing['id'], existing['quantity'] + 1)
        else:
            # 创建新物品记录
            inventory_repo.create({
                'character_id': character.id,
                'item_type': item_type,
                'item_id': item_id,
                'item_name': item_name,
                'quantity': 1
            })
        
        # 如果是突破丹药，添加到角色的突破物品列表
        if item_type == 'pill' and item_name in ['筑基丹', '金丹丹', '元婴丹', '化神丹']:
            character.add_breakthrough_item(item_name)
            self.world.update_character(character.id, {
                'breakthrough_items': character.breakthrough_items
            })
        
        # 生成机缘事件
        event_id = f"{self.game_time.get_timestamp_seed()}_fortune_{character.id}"
        event = Event(
            event_id=event_id,
            category="机缘事件",
            title=f"{character.name}获得{item_name}",
            description=f"{character.name}在一次偶然的机会中，获得了{item_name}！这是天赐的机缘。",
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
            "promotions": [],
            "deaths": []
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

        # 年度更新：年龄+1和职业经验增长（只在年末执行一次）
        self.set_time(starting_year, 12, 30, 8)
        self._advance_character_ages()
        
        # 职业经验增长和晋级检查
        profession_promotions = self._check_profession_progress()
        for prom in profession_promotions:
            result["promotions"].append({
                "character": prom.get("character_name", ""),
                "type": "职业晋级",
                "from": prom.get("old_level", ""),
                "to": prom.get("new_level", "")
            })
        
        # 检查人物死亡（年龄超过寿命）
        deaths = self._check_character_death()
        for death in deaths:
            result["deaths"].append({
                "character": death.get("character_name", ""),
                "age": death.get("age", 0),
                "cause": "寿终正寝"
            })

        self.set_time(starting_year + 1, 1, 1, 8)
        return result

    def generate_character_activities(self) -> List[Dict[str, str]]:
        """
        生成当前时刻的角色活动
        
        Returns:
            角色活动列表，每项包含 character, profession, activity, location
        """
        activities = []
        characters = self.world.get_all_characters()
        rng = self.get_rng()
        
        for char in characters:
            if not char.occupation:
                continue
                
            # 获取职业信息
            profession = self.world.get_profession(char.occupation)
            if not profession:
                continue
                
            hour = self.game_time.hour
            
            # 判断是否在工作时间
            if profession.work_hours_start <= hour < profession.work_hours_end:
                # 随机选择活动
                activity = profession.get_random_activity(rng)
                location_id = profession.get_random_location(rng)
                location_name = self.world.get_location(location_id).name if location_id else ""
                
                activities.append({
                    'character_id': char.id,
                    'character': char.name,
                    'profession': char.occupation,
                    'activity': activity,
                    'location': location_name
                })
            else:
                # 非工作时间可能在休息
                activities.append({
                    'character_id': char.id,
                    'character': char.name,
                    'profession': char.occupation,
                    'activity': '休息中',
                    'location': '家中'
                })
                
        return activities

    def generate_hourly_report(self) -> str:
        """
        生成每小时的上帝视角报告
        
        Returns:
            格式化的时间报告
        """
        time_display = self.game_time.format_time_long()
        
        lines = [f"\n{'='*60}"]
        lines.append(f"【{time_display}】青溪镇动态")
        lines.append(f"{'='*60}")
        
        # 1. 输出季节变化（如果是季节第一天）
        if self.game_time.day == 1 and self.game_time.hour == 8:
            season_name = self._get_season_name()
            lines.append(f"\n🌿 季节变化：{season_name}来临")
            
        # 2. 输出角色活动
        activities = self.generate_character_activities()
        if activities:
            lines.append(f"\n📌 镇民活动（共{len(activities)}人）:")
            
            # 按职业分组
            by_profession = {}
            for act in activities:
                prof = act['profession']
                if prof not in by_profession:
                    by_profession[prof] = []
                by_profession[prof].append(act)
                
            for profession, pro_activities in sorted(by_profession.items()):
                lines.append(f"\n  【{profession}】")
                for act in pro_activities[:5]:  # 最多显示5个
                    lines.append(f"    • {act['character']} @ {act['location']} - {act['activity']}")
                if len(pro_activities) > 5:
                    lines.append(f"    ... 还有{len(pro_activities)-5}人")
        
        # 3. 输出当前时刻发生的事件
        events = self.generate_events_at_current_time()
        if events:
            lines.append(f"\n⭐ 当前事件:")
            for event in events[:3]:  # 最多显示3个
                lines.append(f"  • {event.title}: {event.description[:50]}...")
                
        return "\n".join(lines)

    def _get_season_name(self) -> str:
        """获取季节名称"""
        month = self.game_time.month
        if 1 <= month <= 3:
            return "春季"
        elif 4 <= month <= 6:
            return "夏季"
        elif 7 <= month <= 9:
            return "秋季"
        else:
            return "冬季"

    def realtime_tick(self) -> Dict[str, Any]:
        """
        实时时钟刻度（供TimeDriver调用）
        
        Returns:
            包含角色活动的字典
        """
        time_display = self.game_time.format_time_long()
        
        # 生成角色活动
        activities = self.generate_character_activities()
        
        # 生成当前时刻的事件
        events = self.generate_events_at_current_time()
        
        # 检查季节变化
        season_change = None
        if self.game_time.day == 1 and self.game_time.hour == 8:
            season_change = {
                'season': self._get_season_name(),
                'message': f"{self._get_season_name()}来临"
            }
            
        return {
            'time': time_display,
            'activities': activities,
            'events': [
                {
                    'title': e.title,
                    'description': e.description,
                    'category': e.category
                } for e in events
            ],
            'season_change': season_change
        }
