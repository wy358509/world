"""
事件库系统模块 - Event Library System
定义事件模板、触发条件和触发概率
支持从数据库加载
"""
import json
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from enum import Enum
from database import get_database, EventTemplateRepository


class EventTriggerType(Enum):
    """
    事件触发类型枚举

    Attributes:
        MANDATORY: 必定触发事件
        RANDOM: 随机触发事件
    """
    MANDATORY = "必定触发"
    RANDOM = "随机触发"


class EventCondition(BaseModel):
    """
    事件触发条件

    Attributes:
        condition_type (str): 条件类型（time/character/location/faction）
        condition_key (str): 条件键名
        condition_value (Any): 条件值
    """
    condition_type: str  # time, character, location, faction
    condition_key: str
    condition_value: Any


class EventTemplate(BaseModel):
    """
    事件模板

    Attributes:
        event_id (str): 事件模板ID
        category (str): 事件分类
        title (str): 事件标题
        description_template (str): 描述模板（可包含变量占位符）
        trigger_type (EventTriggerType): 触发类型
        trigger_probability (float): 触发概率（随机事件）
        trigger_conditions (List): 触发条件列表
        importance (int): 事件重要性（1-5）
        possible_locations (List): 可能发生的地点列表
        possible_characters (List): 可能涉及的人物列表
        event_tags (List[str]): 事件标签，影响性格加成
    """
    event_id: str
    category: str
    title: str
    description_template: str
    trigger_type: EventTriggerType = EventTriggerType.RANDOM
    trigger_probability: float = 0.3
    trigger_conditions: List[EventCondition] = []
    importance: int = 2
    possible_locations: List[str] = []
    possible_characters: List[str] = []
    event_tags: List[str] = []


class EventLibrary:
    """
    事件库类
    管理所有事件模板，提供事件查询和触发判定
    从数据库加载事件模板

    Attributes:
        mandatory_events (Dict): 必定触发事件字典
        random_events (Dict): 随机触发事件字典
    """

    def __init__(self):
        """初始化事件库"""
        self.mandatory_events: Dict[str, EventTemplate] = {}
        self.random_events: Dict[str, EventTemplate] = {}
        self.template_repo = EventTemplateRepository(get_database())
        self._load_from_database()

    def _load_from_database(self):
        """从数据库加载事件模板"""
        templates = self.template_repo.get_all()

        if not templates:
            # 数据库为空，使用默认初始化
            self._initialize_default_events()
            # 并保存到数据库
            self._save_to_database()
        else:
            # 从数据库加载
            for tmpl in templates:
                self._load_template(tmpl)

    def _load_template(self, data: Dict):
        """从字典加载单个模板"""
        event_id = data.get('id', data.get('event_id', ''))
        if not event_id:
            return

        trigger_type_str = data.get('trigger_type', 'RANDOM')
        trigger_type = EventTriggerType.MANDATORY if trigger_type_str == 'MANDATORY' else EventTriggerType.RANDOM

        # 解析possible_locations和possible_characters
        possible_locations = data.get('possible_locations', [])
        if isinstance(possible_locations, str):
            try:
                possible_locations = json.loads(possible_locations)
            except:
                possible_locations = []

        possible_characters = data.get('possible_characters', [])
        if isinstance(possible_characters, str):
            try:
                possible_characters = json.loads(possible_characters)
            except:
                possible_characters = []

        event_tags = data.get('event_tags', [])
        if isinstance(event_tags, str):
            try:
                event_tags = json.loads(event_tags)
            except:
                event_tags = []

        # 解析触发条件
        trigger_conditions = data.get('trigger_conditions', [])
        if isinstance(trigger_conditions, str):
            try:
                trigger_conditions = json.loads(trigger_conditions)
            except:
                trigger_conditions = []
        
        # 将字典列表转换为 EventCondition 对象列表
        condition_objects = []
        for cond in trigger_conditions:
            if isinstance(cond, dict):
                condition_objects.append(EventCondition(
                    condition_type=cond.get('condition_type', ''),
                    condition_key=cond.get('condition_key', ''),
                    condition_value=cond.get('condition_value')
                ))

        template = EventTemplate(
            event_id=event_id,
            category=data.get('category', ''),
            title=data.get('title', ''),
            description_template=data.get('description_template', ''),
            trigger_type=trigger_type,
            trigger_probability=data.get('trigger_probability', 0.3),
            trigger_conditions=condition_objects,
            importance=data.get('importance', 2),
            possible_locations=possible_locations,
            possible_characters=possible_characters,
            event_tags=event_tags
        )

        if trigger_type == EventTriggerType.MANDATORY:
            self.mandatory_events[event_id] = template
        else:
            self.random_events[event_id] = template

    def _save_to_database(self):
        """保存所有模板到数据库"""
        for tmpl in list(self.mandatory_events.values()) + list(self.random_events.values()):
            # 将 EventCondition 对象列表转换为字典列表
            trigger_conditions = []
            for cond in tmpl.trigger_conditions:
                trigger_conditions.append({
                    'condition_type': cond.condition_type,
                    'condition_key': cond.condition_key,
                    'condition_value': cond.condition_value
                })
            
            self.template_repo.create({
                'id': tmpl.event_id,
                'category': tmpl.category,
                'title': tmpl.title,
                'description_template': tmpl.description_template,
                'trigger_type': tmpl.trigger_type.value,
                'trigger_probability': tmpl.trigger_probability,
                'importance': tmpl.importance,
                'possible_locations': json.dumps(tmpl.possible_locations),
                'possible_characters': json.dumps(tmpl.possible_characters),
                'event_tags': json.dumps(tmpl.event_tags),
                'trigger_conditions': json.dumps(trigger_conditions)
            })

    def _initialize_default_events(self):
        """初始化默认事件模板（备用）"""

        # ==================== 必定触发事件 ====================

        # 年度事件
        self.add_mandatory_event(EventTemplate(
            event_id="yearly_cultivation_check",
            category="修炼突破",
            title="年度修为突破检查",
            description_template="每年年底，所有修士会进行修为突破检查。",
            trigger_type=EventTriggerType.MANDATORY,
            trigger_conditions=[
                EventCondition(condition_type="time", condition_key="month", condition_value=12),
                EventCondition(condition_type="time", condition_key="day", condition_value=28)
            ],
            importance=5,
            event_tags=["修炼相关"]
        ))

        # 季节事件
        self.add_mandatory_event(EventTemplate(
            event_id="spring_start",
            category="季节变化",
            title="春季来临",
            description_template="春风拂面，万物复苏，青溪镇迎来新的季节。",
            trigger_type=EventTriggerType.MANDATORY,
            trigger_conditions=[
                EventCondition(condition_type="time", condition_key="month", condition_value=1)
            ],
            importance=3,
            event_tags=["日常活动"]
        ))

        self.add_mandatory_event(EventTemplate(
            event_id="summer_start",
            category="季节变化",
            title="夏季来临",
            description_template="夏日炎炎，青溪河畔凉风习习。",
            trigger_type=EventTriggerType.MANDATORY,
            trigger_conditions=[
                EventCondition(condition_type="time", condition_key="month", condition_value=4)
            ],
            importance=3,
            event_tags=["日常活动"]
        ))

        self.add_mandatory_event(EventTemplate(
            event_id="autumn_start",
            category="季节变化",
            title="秋季来临",
            description_template="秋风送爽，灵米丰收的季节。",
            trigger_type=EventTriggerType.MANDATORY,
            trigger_conditions=[
                EventCondition(condition_type="time", condition_key="month", condition_value=7)
            ],
            importance=3,
            event_tags=["日常活动"]
        ))

        self.add_mandatory_event(EventTemplate(
            event_id="winter_start",
            category="季节变化",
            title="冬季来临",
            description_template="寒风凛冽，修士们纷纷闭关修炼。",
            trigger_type=EventTriggerType.MANDATORY,
            trigger_conditions=[
                EventCondition(condition_type="time", condition_key="month", condition_value=10)
            ],
            importance=3,
            event_tags=["修炼相关"]
        ))

        # ==================== 随机触发事件 ====================

        # 日常活动类
        self.add_random_event(EventTemplate(
            event_id="daily_chat",
            category="日常活动",
            title="镇民闲聊",
            description_template="镇中心广场上，几位镇民正悠闲地聊天。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.4,
            possible_locations=["town_center"],
            importance=1,
            event_tags=["日常活动", "社交互动"]
        ))

        self.add_random_event(EventTemplate(
            event_id="market_bustle",
            category="日常活动",
            title="集市繁忙",
            description_template="青云集市上，商贩的吆喝声此起彼伏。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.35,
            possible_locations=["market"],
            importance=1,
            event_tags=["日常活动", "商业交易"]
        ))

        self.add_random_event(EventTemplate(
            event_id="children_play",
            category="日常活动",
            title="孩童嬉戏",
            description_template="巷子里传来孩子们嬉戏的笑声。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.3,
            importance=1,
            event_tags=["日常活动"]
        ))

        # 修炼相关类
        self.add_random_event(EventTemplate(
            event_id="cultivation_spar",
            category="修炼相关",
            title="修士切磋",
            description_template="演武场上，{character_name}正在与另一名修士切磋比试。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.25,
            possible_locations=["training_ground"],
            possible_characters=["xuanyuan_qing", "lin_chen", "zhao_tiedao"],
            importance=2,
            event_tags=["修炼相关", "冲突事件"]
        ))

        self.add_random_event(EventTemplate(
            event_id="meditation",
            category="修炼相关",
            title="静心打坐",
            description_template="青云观内，{character_name}正在静心打坐修炼。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.2,
            possible_locations=["temple"],
            possible_characters=["xuanyuan_qing", "lin_chen"],
            importance=2,
            event_tags=["修炼相关"]
        ))

        self.add_random_event(EventTemplate(
            event_id="spirit_garden_collect",
            category="修炼相关",
            title="采集灵气",
            description_template="灵花园中，一名散修正在采集晨露灵气。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.15,
            possible_locations=["spirit_garden"],
            importance=2,
            event_tags=["修炼相关"]
        ))

        # 商业交易类
        self.add_random_event(EventTemplate(
            event_id="spirit_stone_trade",
            category="商业交易",
            title="灵石交易",
            description_template="一名商人在修仙者公会进行灵石交易。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.2,
            possible_locations=["guild"],
            importance=2,
            event_tags=["商业交易", "自利事件"]
        ))

        self.add_random_event(EventTemplate(
            event_id="buy_pills",
            category="商业交易",
            title="购买丹药",
            description_template="百草堂内，{character_name}正在挑选丹药。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.15,
            possible_locations=["alchemist"],
            possible_characters=["xuanyuan_qing", "lin_chen", "zhao_tiedao"],
            importance=2,
            event_tags=["商业交易", "修炼相关"]
        ))

        self.add_random_event(EventTemplate(
            event_id="custom_weapon",
            category="商业交易",
            title="定制法器",
            description_template="铁剑坊中，顾客正在与李铁柱商议定制法器。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.1,
            possible_locations=["blacksmith"],
            importance=2,
            event_tags=["商业交易", "自利事件"]
        ))

        # 社交互动类
        self.add_random_event(EventTemplate(
            event_id="friends_meet",
            category="社交互动",
            title="朋友相聚",
            description_template="清风客栈里，{character_name}与几位朋友正在相聚闲聊。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.25,
            possible_locations=["inn"],
            importance=2,
            event_tags=["社交互动", "善行事件"]
        ))

        self.add_random_event(EventTemplate(
            event_id="guild_discussion",
            category="社交互动",
            title="交流心得",
            description_template="修仙者公会中，修士们正在交流修炼心得。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.2,
            possible_locations=["guild"],
            importance=2,
            event_tags=["社交互动", "修炼相关"]
        ))

        self.add_random_event(EventTemplate(
            event_id="river_wash",
            category="社交互动",
            title="河边洗衣",
            description_template="青溪河边，几位妇人有说有笑地洗着衣物。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.15,
            possible_locations=["river"],
            importance=1,
            event_tags=["日常活动", "社交互动"]
        ))

        # 突发事件类
        self.add_random_event(EventTemplate(
            event_id="spirit_beast_appear",
            category="突发事件",
            title="灵兽出现",
            description_template="灵石矿洞附近出现了一只低阶灵兽，引起修士们的注意。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.05,
            possible_locations=["mine"],
            importance=4,
            event_tags=["突发事件", "意外事件"]
        ))

        self.add_random_event(EventTemplate(
            event_id="treasure_found",
            category="突发事件",
            title="发现宝物",
            description_template="有人在青溪河边发现了一块蕴含灵气的玉石。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.03,
            possible_locations=["river", "spirit_garden"],
            importance=4,
            event_tags=["突发事件", "意外事件", "善行事件"]
        ))

        self.add_random_event(EventTemplate(
            event_id="faction_conflict",
            category="突发事件",
            title="势力冲突",
            description_template="青玄宗与散修联盟在修仙者公会发生了争执。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.02,
            possible_locations=["guild"],
            importance=5,
            event_tags=["突发事件", "冲突事件", "权谋事件"]
        ))

        self.add_random_event(EventTemplate(
            event_id="traveler_arrive",
            category="突发事件",
            title="外来修士",
            description_template="一位外来修士来到青溪镇，引起了众人的好奇。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.08,
            possible_locations=["gate", "inn"],
            importance=3,
            event_tags=["突发事件", "意外事件"]
        ))

        # 经济事件类
        self.add_random_event(EventTemplate(
            event_id="price_fluctuation",
            category="经济事件",
            title="物价波动",
            description_template="青云集市的灵米价格今日有所波动。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.1,
            possible_locations=["market"],
            importance=2,
            event_tags=["经济事件", "自利事件"]
        ))

        self.add_random_event(EventTemplate(
            event_id="merchant_deal",
            category="经济事件",
            title="商人交易",
            description_template="沈家商队与外来商人达成了一笔大交易。",
            trigger_type=EventTriggerType.RANDOM,
            trigger_probability=0.05,
            possible_locations=["inn", "market"],
            possible_characters=["shen_wancai"],
            importance=3,
            event_tags=["经济事件", "商业交易", "自利事件"]
        ))

    def add_mandatory_event(self, event: EventTemplate):
        """添加必定触发事件"""
        self.mandatory_events[event.event_id] = event

    def add_random_event(self, event: EventTemplate):
        """添加随机触发事件"""
        self.random_events[event.event_id] = event

    def get_mandatory_events(self) -> Dict[str, EventTemplate]:
        """获取所有必定触发事件"""
        return self.mandatory_events

    def get_random_events(self) -> Dict[str, EventTemplate]:
        """获取所有随机触发事件"""
        return self.random_events

    def get_all_events(self) -> Dict[str, EventTemplate]:
        """获取所有事件"""
        return {**self.mandatory_events, **self.random_events}

    def get_events_by_category(self, category: str) -> List[EventTemplate]:
        """按分类获取事件"""
        all_events = self.get_all_events()
        return [e for e in all_events.values() if e.category == category]

    def get_events_by_trigger_type(self, trigger_type: EventTriggerType) -> List[EventTemplate]:
        """按触发类型获取事件"""
        if trigger_type == EventTriggerType.MANDATORY:
            return list(self.mandatory_events.values())
        else:
            return list(self.random_events.values())

    def check_trigger_conditions(self, event: EventTemplate, context: Dict) -> bool:
        """检查事件触发条件"""
        for condition in event.trigger_conditions:
            condition_value = context.get(condition.condition_type, {})
            actual_value = condition_value.get(condition.condition_key)

            if actual_value != condition.condition_value:
                return False

        return True

    def should_trigger_random_event(self, event: EventTemplate, rng) -> bool:
        """判断随机事件是否触发"""
        if event.trigger_type != EventTriggerType.RANDOM:
            return False

        return rng.random() < event.trigger_probability

    def get_applicable_mandatory_events(self, context: Dict) -> List[EventTemplate]:
        """获取当前条件下适用的必定触发事件"""
        applicable = []
        for event in self.mandatory_events.values():
            if self.check_trigger_conditions(event, context):
                applicable.append(event)
        return applicable

    def get_event_count(self) -> Dict[str, int]:
        """获取事件数量统计"""
        return {
            "mandatory_count": len(self.mandatory_events),
            "random_count": len(self.random_events),
            "total_count": len(self.mandatory_events) + len(self.random_events)
        }


def create_default_event_library() -> EventLibrary:
    """创建事件库实例"""
    return EventLibrary()
