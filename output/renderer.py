from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import print
from world.town import Town
from simulation.time_system import TimeSystem
from simulation.event_system import Event


class TextRenderer:
    def __init__(self):
        self.console = Console(force_terminal=True)

    def render_title(self, title: str):
        text = Text(title, style="bold magenta")
        self.console.print(Panel(text, width=60, style="cyan"))

    def render_time(self, time_system: TimeSystem):
        time_text = Text(time_system.format_time_long(), style="yellow")
        weather_text = Text(f"天气：{time_system.weather}", style="blue")
        self.console.print(f"{time_text} | {weather_text}")

    def render_event(self, event: Event):
        title = Text(f"【{event.category}】{event.title}", style="bold green")
        importance = "★" * event.importance + "☆" * (5 - event.importance)
        self.console.print(f"\n{title}")
        self.console.print(f"重要程度：{importance}")
        self.console.print(event.description)

    def render_events_list(self, events):
        if not events:
            self.console.print("[yellow]当前时刻没有特别的事情发生。[/yellow]")
            return

        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("序号", style="dim", width=6)
        table.add_column("类别", width=12)
        table.add_column("事件", width=30)
        table.add_column("地点", width=15)

        for i, event in enumerate(events, 1):
            category_style = self._get_category_style(event.category)
            table.add_row(
                str(i),
                f"[{category_style}]{event.category}[/]",
                event.title,
                self._get_location_name(event.location_id)
            )

        self.console.print(table)

    def _get_category_style(self, category):
        styles = {
            "日常活动": "blue",
            "修炼相关": "purple",
            "商业交易": "green",
            "社交互动": "yellow",
            "突发事件": "red",
            "季节事件": "cyan"
        }
        return styles.get(category, "white")

    def _get_location_name(self, location_id):
        location_names = {
            "town_center": "镇中心广场",
            "market": "青云集市",
            "inn": "清风客栈",
            "guild": "修仙者公会",
            "temple": "青云观",
            "alchemist": "百草堂",
            "blacksmith": "铁剑坊",
            "training_ground": "演武场",
            "spirit_garden": "灵花园",
            "herb_garden": "药圃",
            "mines": "灵石矿洞",
            "residential": "居民巷",
            "restaurant": "醉仙楼",
            "gate": "镇门",
            "river": "青溪河"
        }
        return location_names.get(location_id, "未知")

    def render_town_overview(self, town: Town):
        panel = Panel(
            town.describe_town(),
            title=f"🏮 {town.name}",
            style="green",
            width=80
        )
        self.console.print(panel)

    def render_characters_list(self, characters):
        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("序号", style="dim", width=6)
        table.add_column("姓名", width=12)
        table.add_column("修为", width=12)
        table.add_column("势力", width=12)
        table.add_column("地点", width=12)
        table.add_column("状态", width=12)

        for i, char in enumerate(characters, 1):
            faction_name = self._get_faction_name(char.faction)
            location_name = self._get_location_name(char.location)
            table.add_row(
                str(i),
                char.name,
                char.cultivation_level,
                faction_name,
                location_name,
                char.status
            )

        self.console.print(table)

    def _get_faction_name(self, faction_id):
        faction_names = {
            "qingxuan": "青玄宗",
            "shen_jia": "沈家商队",
            "sanxiu": "散修联盟",
            "yinghuo": "萤火阁"
        }
        return faction_names.get(faction_id, "无")

    def render_locations_list(self, locations):
        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("序号", style="dim", width=6)
        table.add_column("名称", width=15)
        table.add_column("类型", width=12)
        table.add_column("重要性", width=8)
        table.add_column("描述", width=30)

        for i, loc in enumerate(locations, 1):
            stars = "★" * loc.importance
            table.add_row(
                str(i),
                loc.name,
                loc.type,
                stars,
                loc.description[:30] + "..." if len(loc.description) > 30 else loc.description
            )

        self.console.print(table)

    def render_menu(self, options):
        self.console.print("\n" + "=" * 60)
        for i, option in enumerate(options, 1):
            self.console.print(f"[cyan]{i}.[/cyan] {option}")
        self.console.print("=" * 60)

    def render_prompt(self, prompt: str):
        return self.console.input(f"[yellow]{prompt}[/yellow]")

    def render_error(self, message: str):
        self.console.print(f"[red]错误：{message}[/red]")

    def render_success(self, message: str):
        self.console.print(f"[green]✓ {message}[/green]")

    def render_divider(self):
        self.console.print("-" * 60)