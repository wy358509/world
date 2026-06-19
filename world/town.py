from .locations import TownLocations, create_default_locations
from .factions import TownFactions, create_default_factions
from .characters import TownCharacters, create_default_characters


class Town:
    def __init__(self, name: str):
        self.name = name
        self.locations = create_default_locations()
        self.factions = create_default_factions()
        self.characters = create_default_characters()

    def get_location(self, location_id: str):
        return self.locations.get_location(location_id)

    def get_faction(self, faction_id: str):
        return self.factions.get_faction(faction_id)

    def get_character(self, character_id: str):
        return self.characters.get_character(character_id)

    def get_characters_at_location(self, location_id: str):
        return self.characters.get_characters_at_location(location_id)

    def describe_town(self):
        description = f"【{self.name}】\n"
        description += "=" * 50 + "\n"
        description += "地理位置：坐落于青云山脉脚下，青溪河畔\n"
        description += "特色：修仙与世俗共存的繁华小镇\n"
        description += "\n主要地点：\n"
        for loc_id, location in self.locations.locations.items():
            description += f"  • {location.name}\n"
        description += "\n主要势力：\n"
        for faction in self.factions.get_all_factions():
            description += f"  • {faction.name}\n"
        return description