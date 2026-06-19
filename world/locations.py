from pydantic import BaseModel
from typing import List


class Location(BaseModel):
    id: str
    name: str
    description: str
    type: str
    importance: int
    connected_locations: List[str] = []


class TownLocations:
    def __init__(self):
        self.locations = {}

    def add_location(self, location: Location):
        self.locations[location.id] = location

    def get_location(self, location_id: str) -> Location:
        return self.locations.get(location_id)

    def get_locations_by_type(self, location_type: str) -> List[Location]:
        return [loc for loc in self.locations.values() if loc.type == location_type]


def create_default_locations() -> TownLocations:
    locations = TownLocations()

    locations.add_location(Location(
        id="town_center",
        name="镇中心广场",
        description="青溪镇的核心地带，铺着青石板，四周是商铺和客栈。广场中央有一座石制的镇徽雕像，刻着'青云'二字。",
        type="public",
        importance=5,
        connected_locations=["market", "inn", "guild", "temple"]
    ))

    locations.add_location(Location(
        id="market",
        name="青云集市",
        description="青溪镇最热闹的地方，摆满了各种摊位。有卖灵石的、卖法器的、卖丹药的，还有各种奇珍异宝。",
        type="commercial",
        importance=4,
        connected_locations=["town_center", "alchemist", "blacksmith"]
    ))

    locations.add_location(Location(
        id="inn",
        name="清风客栈",
        description="镇上最好的客栈，三层木质结构，门前挂着红灯笼。提供上好的灵茶和灵气滋养的膳食。",
        type="residential",
        importance=4,
        connected_locations=["town_center", "restaurant"]
    ))

    locations.add_location(Location(
        id="guild",
        name="修仙者公会",
        description="一座气派的石砌建筑，门口有两名筑基期修士守卫。这里可以接取任务、交换情报、买卖物品。",
        type="institutional",
        importance=5,
        connected_locations=["town_center", "training_ground"]
    ))

    locations.add_location(Location(
        id="temple",
        name="青云观",
        description="一座清幽的道观，供奉着青云仙尊。观内有一片灵竹林，环境雅致。",
        type="religious",
        importance=3,
        connected_locations=["town_center", "spirit_garden"]
    ))

    locations.add_location(Location(
        id="alchemist",
        name="百草堂",
        description="镇上唯一的丹药店，药香四溢。店主是一位金丹期的老丹师，据说曾在青玄宗修行过。",
        type="commercial",
        importance=3,
        connected_locations=["market", "herb_garden"]
    ))

    locations.add_location(Location(
        id="blacksmith",
        name="铁剑坊",
        description="打铁声日夜不绝，火光映红了半边天。这里锻造的法器在方圆百里都有名气。",
        type="commercial",
        importance=3,
        connected_locations=["market", "mines"]
    ))

    locations.add_location(Location(
        id="training_ground",
        name="演武场",
        description="一片开阔的空地，四周有木桩和石靶。是修士们切磋武艺、练习法术的地方。",
        type="training",
        importance=2,
        connected_locations=["guild"]
    ))

    locations.add_location(Location(
        id="spirit_garden",
        name="灵花园",
        description="青云观后的花园，种满了各种灵草和灵花。据说这里的灵气浓度是镇上最高的。",
        type="nature",
        importance=2,
        connected_locations=["temple"]
    ))

    locations.add_location(Location(
        id="herb_garden",
        name="药圃",
        description="百草堂后面的药圃，种植着各种珍稀药材。有专人看守，严禁外人进入。",
        type="nature",
        importance=2,
        connected_locations=["alchemist"]
    ))

    locations.add_location(Location(
        id="mines",
        name="灵石矿洞",
        description="镇外的一处矿洞，出产下品和中品灵石。是青溪镇重要的经济来源。",
        type="resource",
        importance=3,
        connected_locations=["blacksmith"]
    ))

    locations.add_location(Location(
        id="residential",
        name="居民巷",
        description="镇上普通居民的住所，房屋错落有致，多为木质结构。清晨可以听到各家各户的开门声。",
        type="residential",
        importance=2,
        connected_locations=["town_center", "market"]
    ))

    locations.add_location(Location(
        id="restaurant",
        name="醉仙楼",
        description="镇上最有名的酒楼，菜肴精美，酒品醇香。二楼有雅座，可以俯瞰镇中心。",
        type="commercial",
        importance=3,
        connected_locations=["inn"]
    ))

    locations.add_location(Location(
        id="gate",
        name="镇门",
        description="青溪镇的正门，由巨大的青石砌成。门口有守卫，检查进出的人员。",
        type="entrance",
        importance=4,
        connected_locations=["town_center"]
    ))

    locations.add_location(Location(
        id="river",
        name="青溪河",
        description="穿过小镇的一条灵河，河水清澈见底。河边有石阶，居民们在此洗衣、取水。",
        type="nature",
        importance=3,
        connected_locations=["residential", "spirit_garden"]
    ))

    return locations