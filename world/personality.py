"""
性格系统模块 - Personality System
定义九宫格性格标签及事件加成规则
"""
from enum import Enum
from typing import Dict, Tuple, List, Optional
from pydantic import BaseModel


class MoralAlignment(Enum):
    """道德取向（价值本心）"""
    GOOD = "善良"
    NEUTRAL = "中立"
    EVIL = "邪恶"


class OrderAlignment(Enum):
    """处事方式（社会秩序）"""
    LAWFUL = "秩序"
    NEUTRAL = "中立"
    CHAOTIC = "混乱"


class PersonalityType(Enum):
    """九宫格性格类型"""
    # 秩序轴
    LAWFUL_GOOD = "守序善良"
    LAWFUL_NEUTRAL = "守序中立"
    LAWFUL_EVIL = "守序邪恶"
    # 中立轴
    NEUTRAL_GOOD = "中立善良"
    TRUE_NEUTRAL = "绝对中立"
    NEUTRAL_EVIL = "中立邪恶"
    # 混乱轴
    CHAOTIC_GOOD = "混乱善良"
    CHAOTIC_NEUTRAL = "混乱中立"
    CHAOTIC_EVIL = "混乱邪恶"


class PersonalityBonus(BaseModel):
    """
    性格对事件的加成
    
    Attributes:
        event_tags (List[str]): 适用的事件标签
        bonus_multiplier (float): 概率加成倍数
        description (str): 加成说明
    """
    event_tags: List[str]
    bonus_multiplier: float
    description: str


class Personality:
    """
    性格类
    存储角色的性格标签和事件加成
    
    Attributes:
        moral (MoralAlignment): 道德取向
        order (OrderAlignment): 处事方式
        personality_type (PersonalityType): 综合性格类型
        bonuses (List[PersonalityBonus]): 事件加成列表
    """
    
    # 性格与事件加成的映射
    PERSONALITY_BONUSES: Dict[PersonalityType, List[PersonalityBonus]] = {
        # 守序善良：偏向正派事件
        PersonalityType.LAWFUL_GOOD: [
            PersonalityBonus(event_tags=["修炼相关", "社交互动"], bonus_multiplier=1.2,
                          description="守序善良者更专注于修炼和正面社交"),
            PersonalityBonus(event_tags=["突发事件", "冲突事件"], bonus_multiplier=0.8,
                          description="守序善良者较少卷入冲突"),
        ],
        # 守序中立：偏向稳定事件
        PersonalityType.LAWFUL_NEUTRAL: [
            PersonalityBonus(event_tags=["商业交易", "日常活动"], bonus_multiplier=1.2,
                          description="守序中立者偏好稳定的生活"),
            PersonalityBonus(event_tags=["突发事件"], bonus_multiplier=0.7,
                          description="守序中立者不喜欢意外"),
        ],
        # 守序邪恶：偏向控制事件
        PersonalityType.LAWFUL_EVIL: [
            PersonalityBonus(event_tags=["权谋事件", "经济事件"], bonus_multiplier=1.3,
                          description="守序邪恶者精于算计"),
            PersonalityBonus(event_tags=["善行事件", "慷慨事件"], bonus_multiplier=0.3,
                          description="守序邪恶者较少做出善举"),
        ],
        # 中立善良：偏向帮助他人
        PersonalityType.NEUTRAL_GOOD: [
            PersonalityBonus(event_tags=["善行事件", "慷慨事件", "社交互动"], bonus_multiplier=1.3,
                          description="中立善良者乐于助人"),
            PersonalityBonus(event_tags=["冲突事件"], bonus_multiplier=0.6,
                          description="中立善良者避免冲突"),
        ],
        # 绝对中立：各种事件平衡
        PersonalityType.TRUE_NEUTRAL: [
            # 无特别加成，维持原概率
        ],
        # 中立邪恶：偏向自利事件
        PersonalityType.NEUTRAL_EVIL: [
            PersonalityBonus(event_tags=["自利事件", "经济事件"], bonus_multiplier=1.3,
                          description="中立邪恶者只关心自身利益"),
            PersonalityBonus(event_tags=["善行事件", "慷慨事件"], bonus_multiplier=0.3,
                          description="中立邪恶者很少帮助他人"),
        ],
        # 混乱善良：偏向自由和善行
        PersonalityType.CHAOTIC_GOOD: [
            PersonalityBonus(event_tags=["善行事件", "慷慨事件", "意外事件"], bonus_multiplier=1.3,
                          description="混乱善良者行事自由但心向善"),
            PersonalityBonus(event_tags=["权谋事件"], bonus_multiplier=0.5,
                          description="混乱善良者不屑于算计"),
        ],
        # 混乱中立：偏向自由事件
        PersonalityType.CHAOTIC_NEUTRAL: [
            PersonalityBonus(event_tags=["意外事件", "突发事件"], bonus_multiplier=1.4,
                          description="混乱中立者喜欢刺激和自由"),
            PersonalityBonus(event_tags=["商业交易", "日常活动"], bonus_multiplier=0.7,
                          description="混乱中立者不喜欢一成不变"),
        ],
        # 混乱邪恶：偏向伤害事件
        PersonalityType.CHAOTIC_EVIL: [
            PersonalityBonus(event_tags=["冲突事件", "伤害事件", "意外事件"], bonus_multiplier=1.4,
                          description="混乱邪恶者喜好破坏"),
            PersonalityBonus(event_tags=["善行事件", "慷慨事件"], bonus_multiplier=0.2,
                          description="混乱邪恶者极少行善"),
        ],
    }
    
    def __init__(self, moral: MoralAlignment, order: OrderAlignment):
        """
        初始化性格
        
        Args:
            moral: 道德取向
            order: 处事方式
        """
        self.moral = moral
        self.order = order
        self.personality_type = self._compute_personality_type()
        self.bonuses = self._get_bonuses()
    
    def _compute_personality_type(self) -> PersonalityType:
        """根据道德取向和处事方式计算性格类型"""
        mapping = {
            (MoralAlignment.GOOD, OrderAlignment.LAWFUL): PersonalityType.LAWFUL_GOOD,
            (MoralAlignment.NEUTRAL, OrderAlignment.LAWFUL): PersonalityType.LAWFUL_NEUTRAL,
            (MoralAlignment.EVIL, OrderAlignment.LAWFUL): PersonalityType.LAWFUL_EVIL,
            (MoralAlignment.GOOD, OrderAlignment.NEUTRAL): PersonalityType.NEUTRAL_GOOD,
            (MoralAlignment.NEUTRAL, OrderAlignment.NEUTRAL): PersonalityType.TRUE_NEUTRAL,
            (MoralAlignment.EVIL, OrderAlignment.NEUTRAL): PersonalityType.NEUTRAL_EVIL,
            (MoralAlignment.GOOD, OrderAlignment.CHAOTIC): PersonalityType.CHAOTIC_GOOD,
            (MoralAlignment.NEUTRAL, OrderAlignment.CHAOTIC): PersonalityType.CHAOTIC_NEUTRAL,
            (MoralAlignment.EVIL, OrderAlignment.CHAOTIC): PersonalityType.CHAOTIC_EVIL,
        }
        return mapping.get((self.moral, self.order), PersonalityType.TRUE_NEUTRAL)
    
    def _get_bonuses(self) -> List[PersonalityBonus]:
        """获取性格加成列表"""
        return self.PERSONALITY_BONUSES.get(self.personality_type, [])
    
    def get_bonus_for_event(self, event_tags: List[str]) -> float:
        """
        获取事件加成倍数
        
        Args:
            event_tags: 事件标签列表
            
        Returns:
            float: 加成后的概率倍数
        """
        multiplier = 1.0
        for bonus in self.bonuses:
            for tag in event_tags:
                if tag in bonus.event_tags:
                    multiplier *= bonus.bonus_multiplier
                    break
        return multiplier
    
    def get_display_name(self) -> str:
        """获取性格显示名称"""
        return self.personality_type.value
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "moral": self.moral.value,
            "order": self.order.value,
            "personality_type": self.personality_type.value
        }
    
    @staticmethod
    def from_strings(moral_str: str, order_str: str) -> "Personality":
        """
        从字符串创建性格
        
        Args:
            moral_str: 道德取向字符串（善良/中立/邪恶）
            order_str: 处事方式字符串（秩序/中立/混乱）
            
        Returns:
            Personality: 性格对象
        """
        moral_map = {
            "善良": MoralAlignment.GOOD,
            "中立": MoralAlignment.NEUTRAL,
            "邪恶": MoralAlignment.EVIL,
        }
        order_map = {
            "秩序": OrderAlignment.LAWFUL,
            "中立": OrderAlignment.NEUTRAL,
            "混乱": OrderAlignment.CHAOTIC,
        }
        moral = moral_map.get(moral_str, MoralAlignment.NEUTRAL)
        order = order_map.get(order_str, OrderAlignment.NEUTRAL)
        return Personality(moral, order)


def create_all_personalities() -> Dict[PersonalityType, Personality]:
    """
    创建所有性格类型实例
    
    Returns:
        Dict[PersonalityType, Personality]: 所有性格类型字典
    """
    personalities = {}
    for moral in MoralAlignment:
        for order in OrderAlignment:
            p = Personality(moral, order)
            personalities[p.personality_type] = p
    return personalities


def create_default_personality_system() -> Dict[str, Personality]:
    """
    创建默认性格系统（用于查询）
    
    Returns:
        Dict[str, Personality]: 性格类型名称到性格对象的映射
    """
    all_personalities = create_all_personalities()
    return {pt.value: p for pt, p in all_personalities.items()}