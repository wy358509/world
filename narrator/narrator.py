"""
叙事渲染器 - Narrator
负责将事件以不同视角呈现给用户
"""
from typing import List, Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from world.world_definition import WorldDefinition
from simulation.simulation_engine import Event


class Narrator:
    """
    叙事渲染器
    统一管理视角切换和文字输出
    """

    PERSPECTIVES = ["上帝视角", "路人视角", "特定人物视角", "地点视角"]

    def __init__(self, world: WorldDefinition):
        self.world = world
        self.console = Console(force_terminal=True)
        self.current_perspective = "上帝视角"
        self.target_character_id: Optional[str] = None
        self.target_location_id: Optional[str] = None

    def set_perspective(self, perspective_type: str, target_id: str = None):
        """设置当前视角"""
        if perspective_type not in self.PERSPECTIVES:
            raise ValueError(f"未知视角类型: {perspective_type}")

        self.current_perspective = perspective_type

        if perspective_type == "特定人物视角":
            if not target_id or not self.world.get_character(target_id):
                raise ValueError("请指定有效的人物ID")
            self.target_character_id = target_id
            self.target_location_id = None
        elif perspective_type == "地点视角":
            if not target_id or not self.world.get_location(target_id):
                raise ValueError("请指定有效的地点ID")
            self.target_location_id = target_id
            self.target_character_id = None
        else:
            self.target_character_id = None
            self.target_location_id = None

    def describe_event(self, event: Event) -> str:
        """根据当前视角描述事件"""
        if self.current_perspective == "上帝视角":
            return event.get_omniscient_view(self.world)
        elif self.current_perspective == "路人视角":
            return self._get_bystander_view(event)
        elif self.current_perspective == "特定人物视角":
            if self.target_character_id:
                return event.get_character_view(self.world, self.target_character_id)
            return event.get_omniscient_view(self.world)
        elif self.current_perspective == "地点视角":
            if self.target_location_id == event.location_id:
                return event.get_location_view(self.world)
            return f"【{event.category}】{event.title}\n\n这件事发生在别处，你无法看到详情。"
        return event.get_omniscient_view(self.world)

    def _get_bystander_view(self, event: Event) -> str:
        """路人视角"""
        all_characters = self.world.get_all_characters()
        if not all_characters:
            return event.get_omniscient_view(self.world)

        location = self.world.get_location(event.location_id)
        char = all_characters[0]

        if event.location_id == char.location:
            return event.get_character_view(self.world, char.id)

        return f"""
【{event.category}】{event.title}

你是镇上的一名路人。听说 {location.name if location else '某处'} 
发生了一件事，但具体情况你并不清楚。

路人议论："听说那里挺热闹的..."
"""

    def render_title(self, title: str):
        """渲染标题"""
        text = Text(title, style="bold magenta")
        self.console.print(Panel(text, width=60, style="cyan"))

    def render_time(self, time_str: str, weather: str = "晴"):
        """渲染时间信息"""
        time_text = Text(time_str, style="yellow")
        weather_text = Text(f"天气：{weather}", style="blue")
        self.console.print(f"{time_text} | {weather_text}")

    def render_events(self, events: List[Event]):
        """渲染事件列表"""
        if not events:
            self.console.print("[yellow]当前时刻没有特别的事情发生。[/yellow]")
            return

        for event in events:
            description = self.describe_event(event)
            self.console.print(description)

    def render_events_table(self, events: List[Event]):
        """以表格形式渲染事件列表"""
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
            location = self.world.get_location(event.location_id)
            table.add_row(
                str(i),
                f"[{category_style}]{event.category}[/]",
                event.title,
                location.name if location else "未知"
            )

        self.console.print(table)

    def render_menu(self, options: List[str]):
        """渲染菜单"""
        self.console.print("\n[bold cyan]━━━ 主菜单 ━━━[/bold cyan]")
        for i, option in enumerate(options, 1):
            self.console.print(f"  [green]{i}.[/green] {option}")

    def render_prompt(self, message: str) -> str:
        """渲染输入提示"""
        return self.console.input(f"\n[bold yellow]{message}[/bold yellow]")

    def render_world_overview(self):
        """渲染世界概览"""
        self.console.print(Panel(
            self.world.describe(),
            title="世界概览",
            style="green"
        ))

    def render_characters_list(self):
        """渲染人物列表"""
        characters = self.world.get_all_characters()
        if not characters:
            self.console.print("[yellow]暂无人物数据[/yellow]")
            return

        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("ID", width=15)
        table.add_column("姓名", width=10)
        table.add_column("身份", width=20)
        table.add_column("修为", width=10)
        table.add_column("位置", width=15)

        for char in characters:
            location = self.world.get_location(char.location)
            table.add_row(
                char.id,
                char.name,
                char.identity[:18] + ".." if len(char.identity) > 18 else char.identity,
                str(char.age),
                location.name if location else "未知"
            )

        self.console.print(table)

    def render_locations_list(self):
        """渲染地点列表"""
        locations = self.world.get_all_locations()
        if not locations:
            self.console.print("[yellow]暂无地点数据[/yellow]")
            return

        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("ID", width=20)
        table.add_column("名称", width=15)
        table.add_column("类型", width=15)

        for loc_id, location in locations.items():
            table.add_row(
                loc_id,
                location.name,
                location.type_
            )

        self.console.print(table)

    def render_storage_info(self, info: dict):
        """渲染存储信息"""
        self.console.print("\n[bold cyan]━━━ 存储数据 ━━━[/bold cyan]")
        self.console.print(f"  存储年份数：{info['year_count']}")
        self.console.print(f"  总事件数：{info['total_events']}")
        if info['stored_years']:
            self.console.print(f"  年份列表：{', '.join(map(str, info['stored_years']))}")

    def render_success(self, message: str):
        """渲染成功消息"""
        self.console.print(f"[bold green]✓ {message}[/bold green]")

    def render_error(self, message: str):
        """渲染错误消息"""
        self.console.print(f"[bold red]✗ {message}[/bold red]")

    def render_warning(self, message: str):
        """渲染警告消息"""
        self.console.print(f"[bold yellow]⚠ {message}[/bold yellow]")

    def render_info(self, message: str):
        """渲染信息消息"""
        self.console.print(f"[bold blue]ℹ {message}[/bold blue]")

    def _get_category_style(self, category: str) -> str:
        """获取类别对应的样式"""
        styles = {
            "日常活动": "blue",
            "修炼相关": "purple",
            "商业交易": "green",
            "社交互动": "yellow",
            "突发事件": "red",
            "季节事件": "cyan"
        }
        return styles.get(category, "white")
