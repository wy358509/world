import json
import os
from typing import Dict, List
from simulation.event_system import Event


class EventStorage:
    def __init__(self, storage_dir: str = "data"):
        self.storage_dir = storage_dir
        self._ensure_dir()

    def _ensure_dir(self):
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)

    def _get_file_path(self, year: int) -> str:
        return os.path.join(self.storage_dir, f"events_{year}.json")

    def save_events(self, events: List[Event]):
        if not events:
            return

        year_groups = {}
        for event in events:
            if event.year not in year_groups:
                year_groups[event.year] = []
            year_groups[event.year].append(event.to_dict())

        for year, year_events in year_groups.items():
            file_path = self._get_file_path(year)
            
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
            else:
                existing_data = {}

            for event_data in year_events:
                month_key = str(event_data["month"])
                day_key = str(event_data["day"])
                hour_key = str(event_data["hour"])

                if month_key not in existing_data:
                    existing_data[month_key] = {}
                if day_key not in existing_data[month_key]:
                    existing_data[month_key][day_key] = {}
                if hour_key not in existing_data[month_key][day_key]:
                    existing_data[month_key][day_key][hour_key] = []

                existing_data[month_key][day_key][hour_key].append(event_data)

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(existing_data, f, ensure_ascii=False, indent=2)

    def load_events(self, year: int, month: int, day: int, hour: int) -> List[Dict]:
        file_path = self._get_file_path(year)
        
        if not os.path.exists(file_path):
            return []

        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        month_key = str(month)
        day_key = str(day)
        hour_key = str(hour)

        if month_key in data and day_key in data[month_key] and hour_key in data[month_key][day_key]:
            return data[month_key][day_key][hour_key]
        return []

    def has_events(self, year: int, month: int, day: int, hour: int) -> bool:
        return len(self.load_events(year, month, day, hour)) > 0

    def get_stored_years(self) -> List[int]:
        years = []
        for filename in os.listdir(self.storage_dir):
            if filename.startswith("events_") and filename.endswith(".json"):
                try:
                    year = int(filename[7:-5])
                    years.append(year)
                except ValueError:
                    pass
        return sorted(years)

    def get_stored_months(self, year: int) -> List[int]:
        file_path = self._get_file_path(year)
        if not os.path.exists(file_path):
            return []

        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return sorted([int(k) for k in data.keys()])

    def get_stored_days(self, year: int, month: int) -> List[int]:
        file_path = self._get_file_path(year)
        if not os.path.exists(file_path):
            return []

        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        month_key = str(month)
        if month_key not in data:
            return []

        return sorted([int(k) for k in data[month_key].keys()])

    def get_stored_hours(self, year: int, month: int, day: int) -> List[int]:
        file_path = self._get_file_path(year)
        if not os.path.exists(file_path):
            return []

        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        month_key = str(month)
        day_key = str(day)
        if month_key not in data or day_key not in data[month_key]:
            return []

        return sorted([int(k) for k in data[month_key][day_key].keys()])

    def clear_all(self):
        for filename in os.listdir(self.storage_dir):
            if filename.startswith("events_") and filename.endswith(".json"):
                os.remove(os.path.join(self.storage_dir, filename))


class GameStateStorage:
    def __init__(self, storage_dir: str = "data"):
        self.storage_dir = storage_dir
        self._ensure_dir()
        self.state_file = os.path.join(storage_dir, "game_state.json")

    def _ensure_dir(self):
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)

    def save_state(self, time_system_data: Dict, perspective_data: Dict):
        state = {
            "time_system": time_system_data,
            "perspective": perspective_data,
            "last_updated": "auto"
        }
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    def load_state(self) -> Dict:
        if not os.path.exists(self.state_file):
            return {}

        with open(self.state_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def clear_state(self):
        if os.path.exists(self.state_file):
            os.remove(self.state_file)