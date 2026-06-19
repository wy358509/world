from pydantic import BaseModel
from typing import List, Optional, Union


class Character(BaseModel):
    id: str
    name: str
    age: Union[int, str]
    gender: str
    cultivation_level: str
    faction: str
    location: str
    description: str
    personality: str  # 原有性格描述（如"勤奋刻苦，有些倔强"）
    occupation: str
    relationships: dict = {}
    status: str = "normal"
    spirit_root: str = "五灵根"
    cultivation_progress: int = 0
    # 九宫格性格标签
    personality_moral: str = "中立"  # 善良/中立/邪恶
    personality_order: str = "中立"   # 秩序/中立/混乱


class TownCharacters:
    def __init__(self):
        self.characters = {}

    def add_character(self, character: Character):
        self.characters[character.id] = character

    def get_character(self, character_id: str) -> Character:
        return self.characters.get(character_id)

    def get_characters_by_faction(self, faction_id: str) -> List[Character]:
        return [char for char in self.characters.values() if char.faction == faction_id]

    def get_characters_at_location(self, location_id: str) -> List[Character]:
        return [char for char in self.characters.values() if char.location == location_id]

    def get_all_characters(self) -> List[Character]:
        return list(self.characters.values())


def create_default_characters() -> TownCharacters:
    characters = TownCharacters()

    # 轩辕清：勤奋刻苦，有些倔强 → 守序善良
    characters.add_character(Character(id="xuanyuan_qing", name="轩辕清", age=18, gender="女", cultivation_level="炼气期七层", faction="qingxuan", location="training_ground", description="青玄宗外门弟子，天资聪颖，容貌清丽。", personality="勤奋刻苦，有些倔强", occupation="青玄宗外门弟子", relationships={"lin_chen": "同门师兄", "zhang_danfeng": "师父"}, status="修炼中", spirit_root="单灵根", personality_moral="善良", personality_order="秩序"))

    # 林辰：沉稳内敛，乐于助人 → 中立善良
    characters.add_character(Character(id="lin_chen", name="林辰", age=22, gender="男", cultivation_level="筑基期一层", faction="qingxuan", location="guild", description="青玄宗外门弟子，相貌英俊，性格温和。", personality="沉稳内敛，乐于助人", occupation="青玄宗外门弟子", relationships={"xuanyuan_qing": "同门师妹", "zhang_danfeng": "师父"}, status="接取任务", spirit_root="双灵根", personality_moral="善良", personality_order="中立"))

    # 张丹峰：威严但公正 → 守序善良
    characters.add_character(Character(id="zhang_danfeng", name="张丹峰", age=120, gender="男", cultivation_level="金丹期三层", faction="qingxuan", location="guild", description="青玄宗外门执事，面容清癯，留有长须。", personality="威严但公正", occupation="青玄宗外门执事", relationships={"xuanyuan_qing": "弟子", "lin_chen": "弟子"}, status="处理事务", spirit_root="单灵根", personality_moral="善良", personality_order="秩序"))

    # 沈万财：精明圆滑，善于交际 → 守序中立
    characters.add_character(Character(id="shen_wancai", name="沈万财", age=45, gender="男", cultivation_level="筑基期五层", faction="shen_jia", location="inn", description="沈家商队掌柜，身材微胖，面带和善的笑容。", personality="精明圆滑，善于交际", occupation="商人", relationships={"shen_yun": "女儿"}, status="会客中", spirit_root="三灵根", personality_moral="中立", personality_order="秩序"))

    # 沈云：天真烂漫，好奇心强 → 中立善良
    characters.add_character(Character(id="shen_yun", name="沈云", age=16, gender="女", cultivation_level="炼气期三层", faction="shen_jia", location="market", description="沈万财的女儿，活泼可爱，喜欢逛街。", personality="天真烂漫，好奇心强", occupation="商人之女", relationships={"shen_wancai": "父亲", "xuanyuan_qing": "朋友"}, status="逛街中", spirit_root="三灵根", personality_moral="善良", personality_order="中立"))

    # 赵铁刀：豪爽仗义，不拘小节 → 混乱善良
    characters.add_character(Character(id="zhao_tiedao", name="赵铁刀", age=50, gender="男", cultivation_level="筑基期九层", faction="sanxiu", location="training_ground", description="散修联盟首领，身材魁梧，满脸络腮胡。", personality="豪爽仗义，不拘小节", occupation="散修", relationships={}, status="修炼中", spirit_root="双灵根", personality_moral="善良", personality_order="混乱"))

    # 孙百草：温和慈祥，有些固执 → 中立善良
    characters.add_character(Character(id="sun_baicao", name="孙百草", age=200, gender="男", cultivation_level="金丹期一层", faction="qingxuan", location="alchemist", description="百草堂店主，须发皆白，但精神矍铄。", personality="温和慈祥，有些固执", occupation="丹师", relationships={}, status="炼丹中", spirit_root="双灵根", personality_moral="善良", personality_order="中立"))

    # 李铁柱：憨厚老实，勤劳肯干 → 守序善良
    characters.add_character(Character(id="li_tiezhu", name="李铁柱", age=35, gender="男", cultivation_level="凡人", faction="", location="blacksmith", description="铁剑坊的铁匠，皮肤黝黑，手臂上肌肉虬结。", personality="憨厚老实，勤劳肯干", occupation="铁匠", relationships={}, status="工作中", spirit_root="五灵根", personality_moral="善良", personality_order="秩序"))

    # 吴建国：尽职尽责，不苟言笑 → 守序中立
    characters.add_character(Character(id="wu_jianguo", name="吴建国", age=40, gender="男", cultivation_level="凡人", faction="", location="gate", description="镇门守卫，身材高大，面容严肃。", personality="尽职尽责，不苟言笑", occupation="守卫", relationships={}, status="值守中", spirit_root="五灵根", personality_moral="中立", personality_order="秩序"))

    # 萤火：神秘莫测，心思缜密 → 中立邪恶
    characters.add_character(Character(id="ying_huo", name="萤火", age="不详", gender="女", cultivation_level="筑基期七层", faction="yinghuo", location="market", description="萤火阁成员，容貌艳丽，眼神深邃。", personality="神秘莫测，心思缜密", occupation="情报人员", relationships={}, status="收集情报", spirit_root="双灵根", personality_moral="邪恶", personality_order="中立"))

    # 陈老：和蔼可亲，喜欢讲故事 → 中立善良
    characters.add_character(Character(id="chen_lao", name="陈老", age=60, gender="男", cultivation_level="凡人", faction="", location="river", description="镇上的老渔民，满脸皱纹，慈祥可亲。", personality="和蔼可亲，喜欢讲故事", occupation="渔民", relationships={}, status="劳作中", spirit_root="五灵根", personality_moral="善良", personality_order="中立"))

    return characters