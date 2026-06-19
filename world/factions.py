from pydantic import BaseModel
from typing import List


class Faction(BaseModel):
    id: str
    name: str
    description: str
    leader: str
    strength: int
    members_count: int
    base_location: str
    relationships: dict = {}


class TownFactions:
    def __init__(self):
        self.factions = {}

    def add_faction(self, faction: Faction):
        self.factions[faction.id] = faction

    def get_faction(self, faction_id: str) -> Faction:
        return self.factions.get(faction_id)

    def get_all_factions(self) -> List[Faction]:
        return list(self.factions.values())


def create_default_factions() -> TownFactions:
    factions = TownFactions()

    factions.add_faction(Faction(
        id="qingxuan",
        name="青玄宗",
        description="方圆千里内最大的修仙宗门，总部位于青云山主峰。在青溪镇设有外门据点，负责管理镇上的修士事务。",
        leader="玄清真人",
        strength=95,
        members_count=5000,
        base_location="青云山",
        relationships={
            "shen_jia": "友好",
            "sanxiu": "中立",
            "yinghuo": "敌对"
        }
    ))

    factions.add_faction(Faction(
        id="shen_jia",
        name="沈家商队",
        description="青溪镇最大的商业势力，经营灵石、法器、丹药等各种修仙物资。与青玄宗关系密切。",
        leader="沈万财",
        strength=40,
        members_count=200,
        base_location="清风客栈",
        relationships={
            "qingxuan": "友好",
            "sanxiu": "合作",
            "yinghuo": "警惕"
        }
    ))

    factions.add_faction(Faction(
        id="sanxiu",
        name="散修联盟",
        description="由镇上散修组成的松散组织，主要为散修提供互助和保护。实力参差不齐。",
        leader="赵铁刀",
        strength=30,
        members_count=100,
        base_location="修仙者公会",
        relationships={
            "qingxuan": "服从",
            "shen_jia": "合作",
            "yinghuo": "敌对"
        }
    ))

    factions.add_faction(Faction(
        id="yinghuo",
        name="萤火阁",
        description="一个神秘的情报组织，据说在各地都有眼线。行事隐秘，很少公开活动。",
        leader="不详",
        strength=50,
        members_count=50,
        base_location="不详",
        relationships={
            "qingxuan": "敌对",
            "shen_jia": "交易",
            "sanxiu": "利用"
        }
    ))

    return factions

