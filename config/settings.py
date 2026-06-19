from pydantic_settings import BaseSettings


class WorldSettings(BaseSettings):
    town_name: str = "青溪镇"
    era: str = "中古修仙"
    starting_year: int = 328
    starting_month: int = 4
    starting_day: int = 15
    starting_hour: int = 6

    seasons: dict = {
        1: "春",
        2: "春",
        3: "春",
        4: "夏",
        5: "夏",
        6: "夏",
        7: "秋",
        8: "秋",
        9: "秋",
        10: "冬",
        11: "冬",
        12: "冬"
    }

    time_periods: dict = {
        0: "深夜",
        1: "深夜",
        2: "深夜",
        3: "黎明",
        4: "黎明",
        5: "黎明",
        6: "清晨",
        7: "清晨",
        8: "上午",
        9: "上午",
        10: "上午",
        11: "中午",
        12: "中午",
        13: "下午",
        14: "下午",
        15: "下午",
        16: "傍晚",
        17: "傍晚",
        18: "黄昏",
        19: "黄昏",
        20: "夜晚",
        21: "夜晚",
        22: "夜晚",
        23: "深夜"
    }

    weather_types: list = ["晴朗", "多云", "细雨", "大雨", "薄雾", "风雪"]

    cultivation_levels: list = [
        "凡人",
        "炼气期",
        "筑基期",
        "金丹期",
        "元婴期",
        "化神期",
        "渡劫期",
        "大乘期"
    ]


class PerspectiveSettings(BaseSettings):
    available_perspectives: list = [
        "上帝视角",
        "路人视角",
        "特定人物视角",
        "地点视角"
    ]


class EventSettings(BaseSettings):
    event_categories: list = [
        "日常活动",
        "修炼相关",
        "商业交易",
        "社交互动",
        "突发事件",
        "季节事件"
    ]


settings = WorldSettings()
perspective_settings = PerspectiveSettings()
event_settings = EventSettings()