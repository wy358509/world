from typing import List
from world.town import Town
from simulation.event_system import Event
from config.settings import perspective_settings


class PerspectiveSystem:
    def __init__(self, town: Town):
        self.town = town
        self.current_perspective = "上帝视角"
        self.target_character_id = None
        self.target_location_id = None

    def get_available_perspectives(self) -> List[str]:
        return perspective_settings.available_perspectives

    def set_perspective(self, perspective_type: str, target_id: str = None):
        if perspective_type not in perspective_settings.available_perspectives:
            raise ValueError(f"未知视角类型: {perspective_type}")

        self.current_perspective = perspective_type

        if perspective_type == "特定人物视角":
            if not target_id or not self.town.get_character(target_id):
                raise ValueError("请指定有效的人物ID")
            self.target_character_id = target_id
            self.target_location_id = None
        elif perspective_type == "地点视角":
            if not target_id or not self.town.get_location(target_id):
                raise ValueError("请指定有效的地点ID")
            self.target_location_id = target_id
            self.target_character_id = None
        else:
            self.target_character_id = None
            self.target_location_id = None

    def view_event(self, event: Event) -> str:
        if self.current_perspective == "上帝视角":
            return event.get_omniscient_view(self.town)
        elif self.current_perspective == "路人视角":
            return self._get_random_person_view(event)
        elif self.current_perspective == "特定人物视角":
            if self.target_character_id:
                return event.get_character_view(self.town, self.target_character_id)
            else:
                return event.get_omniscient_view(self.town)
        elif self.current_perspective == "地点视角":
            if self.target_location_id == event.location_id:
                return event.get_location_view(self.town)
            else:
                return f"【{event.category}】{event.title}\n\n这件事发生在别处，你无法看到详情。"
        else:
            return event.get_omniscient_view(self.town)

    def _get_random_person_view(self, event: Event):
        all_characters = self.town.characters.get_all_characters()
        if not all_characters:
            return event.get_omniscient_view(self.town)

        random_char = all_characters[0]
        if event.location_id == random_char.location:
            return event.get_character_view(self.town, random_char.id)
        else:
            return f"""
【{event.category}】{event.title}

你是镇上的一名路人。听说在某处发生了一件事，但具体情况你并不清楚。

路人议论："{self._generate_random_comment()}"
"""

    def _generate_random_comment(self):
        comments = [
            "听说了吗？出大事了！",
            "哎呀，这种事情真是少见...",
            "与我无关，我还是管好自己的事吧。",
            "啧啧，真是热闹啊！",
            "希望不会影响到我们..."
        ]
        import random
        return random.choice(comments)

    def get_perspective_info(self) -> str:
        info = f"当前视角：{self.current_perspective}"
        if self.current_perspective == "特定人物视角" and self.target_character_id:
            character = self.town.get_character(self.target_character_id)
            info += f" → {character.name}"
        elif self.current_perspective == "地点视角" and self.target_location_id:
            location = self.town.get_location(self.target_location_id)
            info += f" → {location.name}"
        return info