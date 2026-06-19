import random
from typing import List, Dict
from world.town import Town
from simulation.time_system import TimeSystem


class DeterministicRandom:
    def __init__(self, seed: int):
        self.seed = seed
        self._state = seed

    def random(self) -> float:
        self._state = (self._state * 1103515245 + 12345) & 0x7fffffff
        return self._state / 0x7fffffff

    def choice(self, seq):
        if not seq:
            return None
        index = int(self.random() * len(seq))
        return seq[index]

    def randint(self, a, b):
        return a + int(self.random() * (b - a + 1))


class Event:
    def __init__(self, id: str, category: str, title: str, description: str,
                 location_id: str, character_ids: List[str], importance: int,
                 time_system: TimeSystem):
        self.id = id
        self.category = category
        self.title = title
        self.description = description
        self.location_id = location_id
        self.character_ids = character_ids
        self.importance = importance
        self.time = time_system.format_time_long()
        self.year = time_system.year
        self.month = time_system.month
        self.day = time_system.day
        self.hour = time_system.hour

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "category": self.category,
            "title": self.title,
            "description": self.description,
            "location_id": self.location_id,
            "character_ids": self.character_ids,
            "importance": self.importance,
            "time": self.time,
            "year": self.year,
            "month": self.month,
            "day": self.day,
            "hour": self.hour
        }

    @classmethod
    def from_dict(cls, data: Dict, time_system: TimeSystem) -> 'Event':
        return cls(
            id=data["id"],
            category=data["category"],
            title=data["title"],
            description=data["description"],
            location_id=data["location_id"],
            character_ids=data["character_ids"],
            importance=data["importance"],
            time_system=time_system
        )

    def get_omniscient_view(self, town: Town):
        location = town.get_location(self.location_id)
        characters = [town.get_character(cid) for cid in self.character_ids if town.get_character(cid)]
        chars_desc = ", ".join([c.name for c in characters])
        return f"""
【{self.category}】{self.title}

时间：{self.time}
地点：{location.name if location else '未知'}
人物：{chars_desc}

{self.description}
"""

    def get_character_view(self, town: Town, character_id: str):
        character = town.get_character(character_id)
        location = town.get_location(self.location_id)
        if character_id in self.character_ids:
            return f"""
【{self.category}】{self.title}

你正身处{location.name if location else '某处'}。

{self.description}

你的感受：{self._generate_character_feelings(character)}
"""
        else:
            return f"""
【{self.category}】{self.title}

你听说在{location.name if location else '某处'}发生了一件事。

传言：{self._generate_rumor()}
"""

    def get_location_view(self, town: Town):
        location = town.get_location(self.location_id)
        characters = [town.get_character(cid) for cid in self.character_ids if town.get_character(cid)]
        chars_desc = ", ".join([c.name for c in characters])
        return f"""
📍 {location.name}

{location.description}

当前发生：
【{self.category}】{self.title}
人物：{chars_desc}

{self.description}
"""

    def _generate_character_feelings(self, character):
        feelings = {
            "修炼中": "你感到体内灵气流转，心无旁骛。",
            "接取任务": "你仔细阅读任务卷轴，思考着如何完成。",
            "处理事务": "你神情严肃，正在处理宗门事务。",
            "会客中": "你面带微笑，与客人交谈甚欢。",
            "逛街中": "你好奇地打量着四周的摊位，心情愉悦。",
            "炼丹中": "药香弥漫，你全神贯注地控制着丹火。",
            "工作中": "你挥汗如雨，专注于手中的工作。",
            "值守中": "你警惕地观察着四周，不敢有丝毫懈怠。",
            "收集情报": "你不动声色地观察着周围的一切。",
            "劳作中": "你一边劳作，一边哼着小曲。"
        }
        return feelings.get(character.status, "你感到有些好奇。")

    def _generate_rumor(self):
        rumors = [
            "据说那里发生了一件有趣的事情...",
            "有人说看到了一些不寻常的景象...",
            "关于这件事，众说纷纭...",
            "听说场面十分热闹..."
        ]
        return random.choice(rumors)


class EventGenerator:
    def __init__(self, town: Town):
        self.town = town

    def _generate_time_seed(self, time_system: TimeSystem) -> int:
        return time_system.year * 1000000 + time_system.month * 10000 + time_system.day * 100 + time_system.hour

    def generate_events(self, time_system: TimeSystem) -> List[Event]:
        seed = self._generate_time_seed(time_system)
        rng = DeterministicRandom(seed)

        events = []
        hour = time_system.hour
        season = time_system.get_season()
        event_id_counter = 0

        if 6 <= hour < 9:
            events.extend(self._generate_morning_events(time_system, rng, event_id_counter))
            event_id_counter += len(events)
        elif 9 <= hour < 12:
            events.extend(self._generate_forenoon_events(time_system, rng, event_id_counter))
            event_id_counter += len(events)
        elif 12 <= hour < 14:
            events.extend(self._generate_noon_events(time_system, rng, event_id_counter))
            event_id_counter += len(events)
        elif 14 <= hour < 18:
            events.extend(self._generate_afternoon_events(time_system, rng, event_id_counter))
            event_id_counter += len(events)
        elif 18 <= hour < 21:
            events.extend(self._generate_evening_events(time_system, rng, event_id_counter))
            event_id_counter += len(events)
        else:
            events.extend(self._generate_night_events(time_system, rng, event_id_counter))
            event_id_counter += len(events)

        seasonal_events = self._generate_seasonal_events(time_system, season, event_id_counter)
        events.extend(seasonal_events)
        event_id_counter += len(seasonal_events)

        random_events = self._generate_random_events(time_system, rng, event_id_counter)
        events.extend(random_events)

        return sorted(events, key=lambda e: e.importance, reverse=True)

    def _generate_morning_events(self, time_system, rng, counter):
        events = []
        chars_at_training = self.town.get_characters_at_location("training_ground")
        if chars_at_training:
            chars_ids = [c.id for c in chars_at_training]
            events.append(Event(
                id=f"event_{counter}",
                category="修炼相关",
                title="演武场上的晨练",
                description="清晨的演武场上，几位修士正在刻苦修炼。剑光闪烁，拳脚生风，空气中弥漫着淡淡的灵气波动。",
                location_id="training_ground",
                character_ids=chars_ids,
                importance=3,
                time_system=time_system
            ))
            counter += 1

        events.append(Event(
            id=f"event_{counter}",
            category="日常活动",
            title="集市开市",
            description="青云集市开始热闹起来，摊贩们陆续摆出货物，吆喝声此起彼伏。",
            location_id="market",
            character_ids=[],
            importance=2,
            time_system=time_system
        ))
        return events

    def _generate_forenoon_events(self, time_system, rng, counter):
        events = []
        chars_at_guild = self.town.get_characters_at_location("guild")
        if chars_at_guild:
            chars_ids = [c.id for c in chars_at_guild]
            events.append(Event(
                id=f"event_{counter}",
                category="日常活动",
                title="公会事务",
                description="修仙者公会内人头攒动，修士们在此接取任务、交换情报。",
                location_id="guild",
                character_ids=chars_ids,
                importance=3,
                time_system=time_system
            ))
        return events

    def _generate_noon_events(self, time_system, rng, counter):
        events = []
        events.append(Event(
            id=f"event_{counter}",
            category="日常活动",
            title="午间休息",
            description="日头正中，镇上的人们纷纷停下手中的活计，准备享用午餐。醉仙楼里传来阵阵饭菜的香气。",
            location_id="restaurant",
            character_ids=[],
            importance=2,
            time_system=time_system
        ))
        return events

    def _generate_afternoon_events(self, time_system, rng, counter):
        events = []
        chars_at_market = self.town.get_characters_at_location("market")
        if chars_at_market:
            chars_ids = [c.id for c in chars_at_market]
            events.append(Event(
                id=f"event_{counter}",
                category="商业交易",
                title="集市交易",
                description="青云集市最为热闹的时候，各种交易正在进行。有人在讨价还价，有人在展示法器，有人在品尝灵果。",
                location_id="market",
                character_ids=chars_ids,
                importance=3,
                time_system=time_system
            ))
        return events

    def _generate_evening_events(self, time_system, rng, counter):
        events = []
        events.append(Event(
            id=f"event_{counter}",
            category="日常活动",
            title="夕阳西下",
            description="夕阳染红了天边，集市渐渐散去。各家各户亮起了灯火，青溪镇笼罩在一片温馨之中。",
            location_id="town_center",
            character_ids=[],
            importance=2,
            time_system=time_system
        ))
        return events

    def _generate_night_events(self, time_system, rng, counter):
        events = []
        events.append(Event(
            id=f"event_{counter}",
            category="日常活动",
            title="夜深人静",
            description="青溪镇进入了梦乡，只有偶尔传来的犬吠声和修士夜间修炼的灵光。",
            location_id="residential",
            character_ids=[],
            importance=1,
            time_system=time_system
        ))
        return events

    def _generate_seasonal_events(self, time_system, season, counter):
        events = []
        if season == "春":
            events.append(Event(
                id=f"event_{counter}",
                category="季节事件",
                title="春风拂面",
                description="春风和煦，灵花园里的花朵竞相开放，散发出阵阵清香。",
                location_id="spirit_garden",
                character_ids=[],
                importance=2,
                time_system=time_system
            ))
        elif season == "夏":
            events.append(Event(
                id=f"event_{counter}",
                category="季节事件",
                title="夏日炎炎",
                description="烈日当空，青溪河畔的柳树垂下了枝条，河水波光粼粼。",
                location_id="river",
                character_ids=[],
                importance=2,
                time_system=time_system
            ))
        elif season == "秋":
            events.append(Event(
                id=f"event_{counter}",
                category="季节事件",
                title="秋高气爽",
                description="秋风吹拂，带来了丰收的气息。集市上多了许多新鲜的灵谷和果实。",
                location_id="market",
                character_ids=[],
                importance=2,
                time_system=time_system
            ))
        elif season == "冬":
            events.append(Event(
                id=f"event_{counter}",
                category="季节事件",
                title="冬日暖阳",
                description="冬日里难得的好天气，阳光温暖地洒在青石板上。",
                location_id="town_center",
                character_ids=[],
                importance=2,
                time_system=time_system
            ))
        return events

    def _generate_random_events(self, time_system, rng, counter):
        events = []
        if rng.random() < 0.3:
            random_events = [
                {
                    "category": "社交互动",
                    "title": "修士相遇",
                    "description": "两位修士在镇中心广场相遇，互相点头致意，交谈了几句修炼心得。",
                    "location_id": "town_center",
                    "importance": 2
                },
                {
                    "category": "商业交易",
                    "title": "灵石交易",
                    "description": "一位修士正在与沈家商队的伙计讨价还价，想要购买一批中品灵石。",
                    "location_id": "market",
                    "importance": 2
                },
                {
                    "category": "修炼相关",
                    "title": "突破在即",
                    "description": "有人看到一位修士闭关数日，今日终于出关，身上气息明显强大了许多。",
                    "location_id": "guild",
                    "importance": 3
                },
                {
                    "category": "突发事件",
                    "title": "妖兽出没",
                    "description": "镇外传来消息，有一头妖兽在附近山林出没，青玄宗弟子正在组织围剿。",
                    "location_id": "gate",
                    "importance": 4
                },
                {
                    "category": "日常活动",
                    "title": "说书人",
                    "description": "醉仙楼里来了一位说书人，正在讲述上古修仙的传奇故事，引得众人阵阵喝彩。",
                    "location_id": "restaurant",
                    "importance": 2
                }
            ]
            event_data = rng.choice(random_events)
            events.append(Event(
                id=f"event_{counter}",
                category=event_data["category"],
                title=event_data["title"],
                description=event_data["description"],
                location_id=event_data["location_id"],
                character_ids=[],
                importance=event_data["importance"],
                time_system=time_system
            ))
        return events
