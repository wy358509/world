"""
青溪镇仙侠世界模拟器 - 主程序入口
采用三层架构设计：
- 世界定义层 (WorldDefinition): 定义世界基本元素
- 时间推演引擎 (SimulationEngine): 负责时间推进、事件生成与持久化
- 叙事渲染器 (Narrator): 将事件以不同视角呈现
"""
from world.world_definition import WorldDefinition
from simulation.simulation_engine import SimulationEngine
from narrator.narrator import Narrator


class SimulationApp:
    """
    模拟器应用主类
    整合三层架构，提供用户交互界面
    """

    def __init__(self, init_database: bool = True):
        # 初始化数据库（如果需要）
        if init_database:
            self._init_database()

        # 初始化三层架构
        self.world = WorldDefinition("青溪镇")
        self.engine = SimulationEngine(self.world, use_database=True)
        self.narrator = Narrator(self.world)

        self.running = True

        # 加载已保存的游戏状态
        self._load_game_state()

    def _init_database(self):
        """初始化数据库并播种数据"""
        from database import get_database, DataSeeder
        db = get_database()
        seeder = DataSeeder(db)
        seeder.seed_all()

    def _load_game_state(self):
        """加载游戏状态"""
        state = self.engine.load_game_state()
        if state:
            self.engine.apply_game_state(state)

            perspective_data = state.get("perspective", {})
            persp_type = perspective_data.get("type")
            target_id = perspective_data.get("target_id")
            if persp_type:
                try:
                    self.narrator.set_perspective(persp_type, target_id)
                except ValueError:
                    pass

    def _save_game_state(self):
        """保存游戏状态"""
        target_id = (self.narrator.target_character_id or
                    self.narrator.target_location_id)
        self.engine.save_game_state(
            self.narrator.current_perspective,
            target_id
        )

    def run(self):
        """运行模拟器"""
        self.narrator.render_title("🏮 青溪镇仙侠世界模拟器 🏮")
        self.narrator.render_time(self.engine.game_time.format_time_long())
        self.narrator.render_success("欢迎来到青溪镇！")

        storage_info = self.engine.get_storage_info()
        if storage_info["year_count"] > 0:
            self.narrator.console.print(
                f"[blue]已存储数据：{storage_info['year_count']}个年份，共{storage_info['total_events']}个事件[/blue]"
            )

        while self.running:
            self._show_main_menu()

    def _show_main_menu(self):
        """显示主菜单"""
        options = [
            "查看当前时刻的事件",
            "调整时间",
            "自动推演",
            "切换视角",
            "查看小镇概览",
            "查看人物列表",
            "查看地点列表",
            "查看存储数据",
            "退出"
        ]
        self.narrator.render_menu(options)

        try:
            choice = int(self.narrator.render_prompt("请输入选择（1-9）："))
            if choice == 1:
                self._view_events()
            elif choice == 2:
                self._adjust_time()
            elif choice == 3:
                self._auto_advance()
            elif choice == 4:
                self._change_perspective()
            elif choice == 5:
                self._view_town_overview()
            elif choice == 6:
                self._view_characters()
            elif choice == 7:
                self._view_locations()
            elif choice == 8:
                self._view_storage_info()
            elif choice == 9:
                self._exit()
            else:
                self.narrator.render_error("无效的选择，请输入1-9之间的数字。")
        except ValueError:
            self.narrator.render_error("请输入有效的数字。")

    def _view_events(self):
        """查看当前时刻的事件"""
        self.narrator.console.print("\n" + "=" * 60)
        self.narrator.render_time(self.engine.game_time.format_time_long())
        self.narrator.console.print(f"[cyan]当前视角：{self.narrator.current_perspective}[/cyan]")
        self.narrator.console.print("=" * 60)

        events = self.engine.generate_events_at_current_time()

        if not events:
            self.narrator.console.print("[yellow]当前时刻没有特别的事情发生。[/yellow]")
            return

        self.narrator.render_events_table(events)

        self.narrator.console.print("-" * 60)
        try:
            event_num = int(self.narrator.render_prompt(
                f"请输入要查看详情的事件序号（1-{len(events)}），或按0返回："
            ))
            if event_num > 0 and event_num <= len(events):
                event = events[event_num - 1]
                self.narrator.console.print("\n" + "=" * 60)
                self.narrator.console.print(self.narrator.describe_event(event))
                self.narrator.console.print("=" * 60)
                self.narrator.render_prompt("按回车键继续...")
            elif event_num == 0:
                return
            else:
                self.narrator.render_error("无效的事件序号。")
        except ValueError:
            self.narrator.render_error("请输入有效的数字。")

    def _adjust_time(self):
        """调整时间"""
        self.narrator.console.print("\n" + "=" * 60)
        self.narrator.console.print(f"当前时间：{self.engine.game_time.format_time_long()}")
        self.narrator.console.print("=" * 60)

        options = [
            "推进1小时",
            "推进1天",
            "推进1月",
            "设置具体时间",
            "返回"
        ]
        self.narrator.render_menu(options)

        try:
            choice = int(self.narrator.render_prompt("请输入选择（1-5）："))
            if choice == 1:
                self.engine.advance_time(1)
                self.narrator.render_success(
                    f"时间已推进1小时：{self.engine.game_time.format_time_long()}"
                )
                self._save_game_state()
            elif choice == 2:
                self.engine.advance_time(24)
                self.narrator.render_success(
                    f"时间已推进1天：{self.engine.game_time.format_time_long()}"
                )
                self._save_game_state()
            elif choice == 3:
                self.engine.advance_time(24 * 30)
                self.narrator.render_success(
                    f"时间已推进1月：{self.engine.game_time.format_time_long()}"
                )
                self._save_game_state()
            elif choice == 4:
                self._set_specific_time()
            elif choice == 5:
                return
            else:
                self.narrator.render_error("无效的选择，请输入1-5之间的数字。")
        except ValueError:
            self.narrator.render_error("请输入有效的数字。")

    def _set_specific_time(self):
        """设置具体时间"""
        try:
            year = int(self.narrator.render_prompt("请输入年份："))
            month = int(self.narrator.render_prompt("请输入月份（1-12）："))
            day = int(self.narrator.render_prompt("请输入日期："))
            hour = int(self.narrator.render_prompt("请输入时辰（0-23）："))

            self.engine.set_time(year=year, month=month, day=day, hour=hour)
            self.narrator.render_success(
                f"时间已设置为：{self.engine.game_time.format_time_long()}"
            )
            self._save_game_state()
        except ValueError:
            self.narrator.render_error("请输入有效的数字。")

    def _auto_advance(self):
        """自动推演一年"""
        self.narrator.console.print("\n" + "=" * 60)
        self.narrator.console.print(f"【自动推演】当前时间：{self.engine.game_time.format_time_long()}")
        self.narrator.console.print("=" * 60)

        self.narrator.console.print("[yellow]即将自动推演1年，每天会记录3个时间点（辰时、午时、酉时）的事件...[/yellow]")

        try:
            confirm = self.narrator.render_prompt("确认开始自动推演？(y/n)：")
            if confirm.lower() != 'y':
                self.narrator.console.print("[blue]已取消自动推演[/blue]")
                return

            self.narrator.console.print("\n[green]开始自动推演...[/green]\n")

            result = self.engine.auto_advance_year()

            self.narrator.console.print("\n" + "=" * 60)
            self.narrator.console.print(f"【{result['year']}年】自动推演完成")
            self.narrator.console.print("=" * 60)

            month_names = {1: "一月", 2: "二月", 3: "三月", 4: "四月",
                          5: "五月", 6: "六月", 7: "七月", 8: "八月",
                          9: "九月", 10: "十月", 11: "十一月", 12: "十二月"}

            event_count = 0
            for month_str, month_data in result["months"].items():
                month = int(month_str)
                days = month_data.get("days", {})
                if days:
                    self.narrator.console.print(f"\n【{month_names[month]}】")
                    for day_str, events in sorted(days.items(), key=lambda x: int(x[0])):
                        day = int(day_str)
                        event_count += len(events)
                        self.narrator.console.print(f"  {day}日:")
                        for event in events:
                            self.narrator.console.print(f"    - {event.title}")

            if result["promotions"]:
                self.narrator.console.print("\n【修为突破】")
                for prom in result["promotions"]:
                    self.narrator.console.print(f"  • {prom['character']}：{prom['from']} → {prom['to']}")

            self.narrator.console.print(f"\n[blue]共计 {event_count} 个事件[/blue]")
            self.narrator.console.print(f"[blue]推演后时间：{self.engine.game_time.format_time_long()}[/blue]")

            self._save_game_state()

            self.narrator.render_prompt("\n按回车键继续...")

        except Exception as e:
            self.narrator.render_error(f"自动推演出错：{str(e)}")

    def _change_perspective(self):
        """切换视角"""
        self.narrator.console.print("\n" + "=" * 60)
        self.narrator.console.print(f"当前视角：{self.narrator.current_perspective}")
        self.narrator.console.print("=" * 60)

        perspectives = Narrator.PERSPECTIVES
        for i, persp in enumerate(perspectives, 1):
            self.narrator.console.print(f"[cyan]{i}.[/cyan] {persp}")

        try:
            choice = int(self.narrator.render_prompt(
                f"请选择视角（1-{len(perspectives)}）："
            ))
            if choice > 0 and choice <= len(perspectives):
                perspective_type = perspectives[choice - 1]

                if perspective_type == "特定人物视角":
                    characters = self.world.get_all_characters()
                    self.narrator.console.print("\n可用人物：")
                    for i, char in enumerate(characters, 1):
                        self.narrator.console.print(f"[cyan]{i}.[/cyan] {char.name}")
                    char_choice = int(self.narrator.render_prompt(
                        f"请选择人物（1-{len(characters)}）："
                    ))
                    if char_choice > 0 and char_choice <= len(characters):
                        character = characters[char_choice - 1]
                        self.narrator.set_perspective(perspective_type, character.id)
                        self.narrator.render_success(
                            f"视角已切换为：{character.name}的视角"
                        )
                        self._save_game_state()
                    else:
                        self.narrator.render_error("无效的人物选择。")

                elif perspective_type == "地点视角":
                    locations = list(self.world.get_all_locations().values())
                    self.narrator.console.print("\n可用地点：")
                    for i, loc in enumerate(locations, 1):
                        self.narrator.console.print(f"[cyan]{i}.[/cyan] {loc.name}")
                    loc_choice = int(self.narrator.render_prompt(
                        f"请选择地点（1-{len(locations)}）："
                    ))
                    if loc_choice > 0 and loc_choice <= len(locations):
                        location = locations[loc_choice - 1]
                        self.narrator.set_perspective(perspective_type, location.id)
                        self.narrator.render_success(
                            f"视角已切换为：{location.name}的视角"
                        )
                        self._save_game_state()
                    else:
                        self.narrator.render_error("无效的地点选择。")

                else:
                    self.narrator.set_perspective(perspective_type)
                    self.narrator.render_success(f"视角已切换为：{perspective_type}")
                    self._save_game_state()
            else:
                self.narrator.render_error("无效的选择。")
        except ValueError:
            self.narrator.render_error("请输入有效的数字。")

    def _view_town_overview(self):
        """查看小镇概览"""
        self.narrator.console.print("\n" + "=" * 60)
        self.narrator.render_world_overview()
        self.narrator.console.print("=" * 60)
        self.narrator.render_prompt("按回车键继续...")

    def _view_characters(self):
        """查看人物列表"""
        self.narrator.console.print("\n" + "=" * 60)
        characters = self.world.get_all_characters()
        self.narrator.render_characters_list()

        self.narrator.console.print("-" * 60)
        try:
            char_num = int(self.narrator.render_prompt(
                f"请输入要查看详情的人物序号（1-{len(characters)}），或按0返回："
            ))
            if char_num > 0 and char_num <= len(characters):
                character = characters[char_num - 1]
                self.narrator.console.print("\n" + "=" * 60)
                self._display_character_detail(character)
                self.narrator.console.print("=" * 60)
                self.narrator.render_prompt("按回车键继续...")
            elif char_num == 0:
                return
            else:
                self.narrator.render_error("无效的人物序号。")
        except ValueError:
            self.narrator.render_error("请输入有效的数字。")

    def _display_character_detail(self, character):
        """显示人物详情"""
        location = self.world.get_location(character.location)
        faction = self.world.get_faction(character.faction)

        self.narrator.console.print(f"姓名：{character.name}")
        self.narrator.console.print(f"年龄：{character.age}")
        self.narrator.console.print(f"性别：{character.gender}")
        self.narrator.console.print(f"修为：{character.cultivation_level}")
        self.narrator.console.print(f"势力：{faction.name if faction else '无'}")
        self.narrator.console.print(f"地点：{location.name if location else '未知'}")
        self.narrator.console.print(f"职业：{character.occupation}")
        self.narrator.console.print(f"性格：{character.personality}")
        self.narrator.console.print(f"状态：{character.status}")
        self.narrator.console.print(f"\n描述：{character.description}")

        if character.relationships:
            self.narrator.console.print("\n人物关系：")
            for rel_id, rel_type in character.relationships.items():
                rel_char = self.world.get_character(rel_id)
                if rel_char:
                    self.narrator.console.print(f"  • {rel_char.name}：{rel_type}")

    def _view_locations(self):
        """查看地点列表"""
        self.narrator.console.print("\n" + "=" * 60)
        self.narrator.render_locations_list()

        locations = list(self.world.get_all_locations().values())
        self.narrator.console.print("-" * 60)
        try:
            loc_num = int(self.narrator.render_prompt(
                f"请输入要查看详情的地点序号（1-{len(locations)}），或按0返回："
            ))
            if loc_num > 0 and loc_num <= len(locations):
                location = locations[loc_num - 1]
                self.narrator.console.print("\n" + "=" * 60)
                self._display_location_detail(location)
                self.narrator.console.print("=" * 60)
                self.narrator.render_prompt("按回车键继续...")
            elif loc_num == 0:
                return
            else:
                self.narrator.render_error("无效的地点序号。")
        except ValueError:
            self.narrator.render_error("请输入有效的数字。")

    def _display_location_detail(self, location):
        """显示地点详情"""
        self.narrator.console.print(f"名称：{location.name}")
        self.narrator.console.print(f"类型：{location.type_}")
        importance = "★" * location.importance if hasattr(location, 'importance') else "★"
        self.narrator.console.print(f"重要性：{importance}")
        self.narrator.console.print(f"\n描述：{location.description}")

        if hasattr(location, 'connected_locations') and location.connected_locations:
            self.narrator.console.print("\n连接地点：")
            for conn_id in location.connected_locations:
                conn_loc = self.world.get_location(conn_id)
                if conn_loc:
                    self.narrator.console.print(f"  • {conn_loc.name}")

    def _view_storage_info(self):
        """查看存储信息"""
        self.narrator.console.print("\n" + "=" * 60)
        storage_info = self.engine.get_storage_info()
        self.narrator.render_storage_info(storage_info)

        self.narrator.console.print("-" * 60)
        try:
            choice = int(self.narrator.render_prompt("1. 返回\n2. 清空所有存储数据\n请选择："))
            if choice == 2:
                confirm = self.narrator.render_prompt("确定要清空所有存储数据吗？(y/n)：")
                if confirm.lower() == 'y':
                    self.engine.clear_all_data()
                    self.narrator.render_success("存储数据已清空")
        except ValueError:
            pass

    def _exit(self):
        """退出程序"""
        self._save_game_state()
        self.narrator.render_title("感谢游玩青溪镇仙侠世界模拟器！")
        self.running = False


if __name__ == "__main__":
    app = SimulationApp()
    app.run()
