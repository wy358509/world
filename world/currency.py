"""
货币系统模块 - Currency System
定义灵石和零碎的换算规则，以及物价参考
"""
from pydantic import BaseModel
from typing import Dict, Optional


class Currency(BaseModel):
    """
    货币数据模型
    
    Attributes:
        spirit_stones (int): 灵石数量
        fragments (int): 零碎数量
    """
    spirit_stones: int = 0
    fragments: int = 0

    def total_fragments(self) -> int:
        """
        计算总零碎数（灵石换算后）
        
        Returns:
            int: 总零碎数
        """
        return self.spirit_stones * 10 + self.fragments

    def add_fragments(self, amount: int) -> None:
        """
        添加零碎，自动换算为灵石
        
        Args:
            amount: 添加的零碎数量
        """
        self.fragments += amount
        # 自动换算：10零碎 = 1灵石
        while self.fragments >= 10:
            self.spirit_stones += 1
            self.fragments -= 10

    def subtract_fragments(self, amount: int) -> bool:
        """
        扣除零碎，返回是否成功
        
        Args:
            amount: 扣除的零碎数量
            
        Returns:
            bool: 是否成功扣除
        """
        total = self.total_fragments()
        if total < amount:
            return False
        
        total -= amount
        self.spirit_stones = total // 10
        self.fragments = total % 10
        return True

    def to_display_string(self) -> str:
        """
        格式化显示货币
        
        Returns:
            str: 格式化的货币字符串
        """
        if self.spirit_stones > 0:
            return f"{self.spirit_stones}灵石{self.fragments}零碎"
        else:
            return f"{self.fragments}零碎"


class PriceReference(BaseModel):
    """
    物价参考数据模型
    
    Attributes:
        item_name (str): 物品名称
        price_fragments (int): 价格（零碎）
        description (str): 描述
    """
    item_name: str
    price_fragments: int
    description: str


class CurrencySystem:
    """
    货币系统类
    管理货币换算规则和物价参考
    
    Attributes:
        conversion_rate (int): 换算率（10零碎 = 1灵石）
        price_references (Dict): 物价参考字典
    """
    
    # 换算率：10零碎 = 1灵石
    CONVERSION_RATE = 10
    
    # 物价参考
    PRICE_REFERENCES = {
        # 食物类
        "灵米_低等_2斤": PriceReference(
            item_name="灵米（低等）2斤",
            price_fragments=3,
            description="最低等的灵米，勉强能补充一点灵气"
        ),
        "灵米_中等_2斤": PriceReference(
            item_name="灵米（中等）2斤",
            price_fragments=8,
            description="中等灵米，适合炼气期修士食用"
        ),
        "灵米_上等_2斤": PriceReference(
            item_name="灵米（上等）2斤",
            price_fragments=15,
            description="上等灵米，蕴含较多灵气"
        ),
        
        # 住宿类
        "棚户区_月租": PriceReference(
            item_name="棚户区月租",
            price_fragments=20,  # 2灵石 = 20零碎
            description="棚户区简陋住所，一月租金"
        ),
        "客栈_普通_夜": PriceReference(
            item_name="客栈普通房一夜",
            price_fragments=5,
            description="清风客栈普通房间，一夜住宿"
        ),
        "客栈_上房_夜": PriceReference(
            item_name="客栈上房一夜",
            price_fragments=12,
            description="清风客栈上等房间，一夜住宿"
        ),
        
        # 丹药类
        "丹药_聚气丹": PriceReference(
            item_name="聚气丹",
            price_fragments=50,  # 5灵石
            description="辅助炼气期修士修炼的丹药"
        ),
        "丹药_筑基丹": PriceReference(
            item_name="筑基丹",
            price_fragments=200,  # 20灵石
            description="辅助筑基的珍贵丹药"
        ),
        
        # 法器类
        "法器_低阶剑": PriceReference(
            item_name="低阶法剑",
            price_fragments=100,  # 10灵石
            description="低阶法剑，炼气期可用"
        ),
        "法器_中阶剑": PriceReference(
            item_name="中阶法剑",
            price_fragments=300,  # 30灵石
            description="中阶法剑，筑基期适用"
        ),
        
        # 服务类
        "任务_简单": PriceReference(
            item_name="简单任务报酬",
            price_fragments=10,  # 1灵石
            description="完成简单任务的报酬"
        ),
        "任务_中等": PriceReference(
            item_name="中等任务报酬",
            price_fragments=30,  # 3灵石
            description="完成中等任务的报酬"
        ),
        "任务_困难": PriceReference(
            item_name="困难任务报酬",
            price_fragments=100,  # 10灵石
            description="完成困难任务的报酬"
        ),
    }
    
    def __init__(self):
        """初始化货币系统"""
        pass
    
    def fragments_to_spirit_stones(self, fragments: int) -> tuple:
        """
        将零碎换算为灵石
        
        Args:
            fragments: 零碎数量
            
        Returns:
            tuple: (灵石数, 剩余零碎数)
        """
        stones = fragments // self.CONVERSION_RATE
        remaining = fragments % self.CONVERSION_RATE
        return (stones, remaining)
    
    def spirit_stones_to_fragments(self, stones: int) -> int:
        """
        将灵石换算为零碎
        
        Args:
            stones: 灵石数量
            
        Returns:
            int: 零碎总数
        """
        return stones * self.CONVERSION_RATE
    
    def get_price(self, item_key: str) -> Optional[PriceReference]:
        """
        获取物品价格参考
        
        Args:
            item_key: 物品键名
            
        Returns:
            Optional[PriceReference]: 价格参考对象，若不存在返回None
        """
        return self.PRICE_REFERENCES.get(item_key)
    
    def get_all_prices(self) -> Dict[str, PriceReference]:
        """
        获取所有物价参考
        
        Returns:
            Dict[str, PriceReference]: 所有物价参考字典
        """
        return self.PRICE_REFERENCES
    
    def format_price(self, fragments: int) -> str:
        """
        格式化价格显示
        
        Args:
            fragments: 零碎数量
            
        Returns:
            str: 格式化的价格字符串
        """
        stones, remaining = self.fragments_to_spirit_stones(fragments)
        if stones > 0:
            if remaining > 0:
                return f"{stones}灵石{remaining}零碎"
            else:
                return f"{stones}灵石"
        else:
            return f"{remaining}零碎"
    
    def can_afford(self, currency: Currency, price_fragments: int) -> bool:
        """
        检查是否能够支付
        
        Args:
            currency: 货币对象
            price_fragments: 价格（零碎）
            
        Returns:
            bool: 是否能够支付
        """
        return currency.total_fragments() >= price_fragments


def create_default_currency_system() -> CurrencySystem:
    """
    创建默认货币系统实例
    
    Returns:
        CurrencySystem: 货币系统实例
    """
    return CurrencySystem()