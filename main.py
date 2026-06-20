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
            "【新】实时模式（1秒=1小时）",
            "切换视角",
            "查看小镇概览",
            "查看人物列表",
            "查看职业列表",
            "查看地点列表",
            "【新】商店系统",
            "【新】背包管理",
            "查看存储数据",
            "退出"
        ]
        self.narrator.render_menu(options)

        try:
            choice = int(self.narrator.render_prompt("请输入选择（1-13）："))
            if choice == 1:
                self._view_events()
            elif choice == 2:
                self._adjust_time()
            elif choice == 3:
                self._auto_advance()
            elif choice == 4:
                self._run_realtime_mode()
            elif choice == 5:
                self._change_perspective()
            elif choice == 6:
                self._view_town_overview()
            elif choice == 7:
                self._view_characters()
            elif choice == 8:
                self._view_professions()
            elif choice == 9:
                self._view_locations()
            elif choice == 10:
                self._shop_system()
            elif choice == 11:
                self._inventory_system()
            elif choice == 12:
                self._view_storage_info()
            elif choice == 13:
                self._exit()
            else:
                self.narrator.render_error("无效的选择，请输入1-13之间的数字。")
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

            if result.get("deaths"):
                self.narrator.console.print("\n【人物逝世】")
                for death in result["deaths"]:
                    self.narrator.console.print(f"  • {death['character']}：享年{death['age']}岁，{death['cause']}")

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

    def _run_realtime_mode(self):
        """运行实时模式（1秒=1小时）"""
        from simulation.time_driver import TimeDriver, TimeScale
        from simulation.realtime_logger import RealtimeLogger, LogLevel

        self.narrator.console.print("\n" + "=" * 60)
        self.narrator.console.print("🌿 实时模式 - 上帝视角 🌿")
        self.narrator.console.print("=" * 60)
        self.narrator.console.print(f"当前时间：{self.engine.game_time.format_time_long()}")
        self.narrator.console.print("\n【说明】")
        self.narrator.console.print("• 实时模式：现实1秒 = 游戏1小时")
        self.narrator.console.print("• 每小时会显示：镇民活动、发生的事件")
        self.narrator.console.print("• 季节变化时会有特别提示")
        self.narrator.console.print("\n【控制】")
        self.narrator.console.print("• 输入 q 退出实时模式")
        self.narrator.console.print("• 输入 p 暂停/恢复")
        self.narrator.console.print("• 输入 s 加速（2x）")
        self.narrator.console.print("• 输入 n 正常速度")
        self.narrator.console.print("=" * 60)

        try:
            confirm = self.narrator.render_prompt("确认进入实时模式？(y/n)：")
            if confirm.lower() != 'y':
                return
        except:
            return

        # 初始化时间驱动器
        time_driver = TimeDriver(
            start_year=self.engine.game_time.year,
            start_month=self.engine.game_time.month,
            start_day=self.engine.game_time.day,
            start_hour=self.engine.game_time.hour
        )

        # 设置时间更新回调
        def on_time_update(state):
            # 生成并显示上帝视角报告
            report = self.engine.generate_hourly_report()
            self.narrator.console.print(report)

            # 检查是否到新的一天，保存状态
            if state.hour == 0:
                self._save_game_state()

        time_driver.add_listener(on_time_update)

        # 启动时间驱动器
        time_driver.start()

        self.narrator.console.print("\n[green]实时模式已启动！[/green]")
        self.narrator.console.print(f"当前时间：{self.engine.game_time.format_time_long()}")
        self.narrator.console.print("输入命令（q退出/p暂停/s加速/n正常）：\n")

        # 控制循环
        import sys
        import threading

        def input_handler():
            """处理用户输入"""
            while time_driver.is_running:
                try:
                    user_input = input().strip().lower()
                    if user_input == 'q':
                        self.narrator.console.print("\n[yellow]正在退出实时模式...[/yellow]")
                        time_driver.stop()
                        break
                    elif user_input == 'p':
                        if time_driver.time_scale == TimeScale.PAUSE:
                            time_driver.resume()
                            self.narrator.console.print("[green]已恢复[/green]")
                        else:
                            time_driver.pause()
                            self.narrator.console.print("[yellow]已暂停[/yellow]")
                    elif user_input == 's':
                        time_driver.set_time_scale(TimeScale.FAST)
                        self.narrator.console.print("[green]已加速(2x)[/green]")
                    elif user_input == 'n':
                        time_driver.set_time_scale(TimeScale.REALTIME)
                        self.narrator.console.print("[green]已恢复正常速度[/green]")
                except EOFError:
                    time_driver.stop()
                    break
                except KeyboardInterrupt:
                    time_driver.stop()
                    break

        # 启动输入处理线程
        input_thread = threading.Thread(target=input_handler, daemon=True)
        input_thread.start()

        # 等待时间驱动器停止
        while time_driver.is_running:
            import time
            time.sleep(0.5)

        # 更新时间到引擎
        state = time_driver.get_state()
        self.engine.set_time(state.year, state.month, state.day, state.hour)

        self.narrator.console.print("\n[blue]已退出实时模式[/blue]")
        self.narrator.console.print(f"当前时间：{self.engine.game_time.format_time_long()}")
        self._save_game_state()
        self.narrator.render_prompt("\n按回车键继续...")

    def _view_professions(self):
        """查看职业列表"""
        self.narrator.console.print("\n" + "=" * 60)
        self.narrator.console.print("📋 职业列表")
        self.narrator.console.print("=" * 60)

        professions = self.world.get_all_professions()

        # 按类别分组显示
        by_category = {}
        for pid, prof in professions.items():
            cat = prof.category
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(prof)

        for cat, prods in sorted(by_category.items()):
            self.narrator.console.print(f"\n【{cat}】")
            for prof in prods:
                self.narrator.console.print(f"  • {prof.name}")
                self.narrator.console.print(f"    工作时间: {prof.work_hours_start}:00 - {prof.work_hours_end}:00")
                self.narrator.console.print(f"    月收入: {prof.monthly_income_min}-{prof.monthly_income_max}灵石")

                # 显示从事该职业的人物
                chars = self.world.get_characters_by_profession(prof.id)
                if chars:
                    char_names = ", ".join([c.name for c in chars])
                    self.narrator.console.print(f"    从业者: {char_names}")

        self.narrator.console.print("=" * 60)
        self.narrator.render_prompt("按回车键继续...")

    def _shop_system(self):
        """商店系统"""
        from database import ShopRepository, PillRepository, MineralRepository, ItemRepository, InventoryRepository, CharacterRepository, get_database

        db = get_database()
        shop_repo = ShopRepository(db)
        pill_repo = PillRepository(db)
        mineral_repo = MineralRepository(db)
        item_repo = ItemRepository(db)
        inventory_repo = InventoryRepository(db)
        char_repo = CharacterRepository(db)

        shops = shop_repo.get_all()
        if not shops:
            self.narrator.render_error("没有找到商店")
            return

        while True:
            self.narrator.console.print("\n" + "=" * 60)
            self.narrator.console.print("🏪 商店系统")
            self.narrator.console.print("=" * 60)

            for i, shop in enumerate(shops, 1):
                self.narrator.console.print(f"\n[cyan]{i}.[/cyan] {shop['name']}")
                self.narrator.console.print(f"   类型: {shop['shop_type']}")
                self.narrator.console.print(f"   描述: {shop['description']}")

            self.narrator.console.print("\n[yellow]0. 返回[/yellow]")

            try:
                choice = int(self.narrator.render_prompt("请选择商店（输入序号）："))
                if choice == 0:
                    return
                if choice < 1 or choice > len(shops):
                    self.narrator.render_error("无效的商店序号")
                    continue

                shop = shops[choice - 1]
                self._display_shop_detail(shop, pill_repo, mineral_repo, item_repo, inventory_repo, char_repo)

            except ValueError:
                self.narrator.render_error("请输入有效的数字")

    def _display_shop_detail(self, shop, pill_repo, mineral_repo, item_repo, inventory_repo, char_repo):
        """显示商店详情和购买界面"""
        pills = []
        minerals = []
        items = []

        if shop.get('pills'):
            try:
                import json
                pill_names = json.loads(shop['pills'])
                for name in pill_names:
                    pill = pill_repo.get_by_name(name)
                    if pill:
                        pills.append(pill)
            except:
                pass

        if shop.get('minerals'):
            try:
                import json
                mineral_names = json.loads(shop['minerals'])
                for name in mineral_names:
                    mineral = mineral_repo.get_by_name(name)
                    if mineral:
                        minerals.append(mineral)
            except:
                pass

        if shop.get('items'):
            try:
                import json
                item_names = json.loads(shop['items'])
                for name in item_names:
                    item = item_repo.get_by_name(name)
                    if item:
                        items.append(item)
            except:
                pass

        while True:
            self.narrator.console.print("\n" + "=" * 60)
            self.narrator.console.print(f"🏪 {shop['name']}")
            self.narrator.console.print("=" * 60)

            if pills:
                self.narrator.console.print("\n【丹药】")
                for i, pill in enumerate(pills, 1):
                    self.narrator.console.print(f"  [cyan]{i}.[/cyan] {pill['name']} - {pill['base_price']}灵石")
                    self.narrator.console.print(f"     效果: {pill['effect']}")

            if minerals:
                self.narrator.console.print("\n【矿物】")
                for i, mineral in enumerate(minerals, 1):
                    idx = len(pills) + i
                    self.narrator.console.print(f"  [cyan]{idx}.[/cyan] {mineral['name']} - {mineral['base_price']}灵石")
                    self.narrator.console.print(f"     用途: {mineral['usage']}")

            if items:
                self.narrator.console.print("\n【物品】")
                for i, item in enumerate(items, 1):
                    idx = len(pills) + len(minerals) + i
                    self.narrator.console.print(f"  [cyan]{idx}.[/cyan] {item['name']} - {item['base_price']}灵石")
                    self.narrator.console.print(f"     效果: {item.get('effect', '')}")

            self.narrator.console.print("\n[yellow]0. 返回[/yellow]")

            try:
                choice = int(self.narrator.render_prompt("请选择要购买的物品（输入序号）："))
                if choice == 0:
                    return

                total_items = len(pills) + len(minerals) + len(items)
                if choice < 1 or choice > total_items:
                    self.narrator.render_error("无效的物品序号")
                    continue

                # 获取选中的物品
                if choice <= len(pills):
                    item = pills[choice - 1]
                    item_type = 'pill'
                elif choice <= len(pills) + len(minerals):
                    item = minerals[choice - len(pills) - 1]
                    item_type = 'mineral'
                else:
                    item = items[choice - len(pills) - len(minerals) - 1]
                    item_type = 'item'

                # 选择购买人物
                characters = self.world.get_all_characters()
                self.narrator.console.print("\n【选择购买人物】")
                for i, char in enumerate(characters, 1):
                    self.narrator.console.print(f"  [cyan]{i}.[/cyan] {char.name}")

                char_choice = int(self.narrator.render_prompt("请选择人物（输入序号）："))
                if char_choice < 1 or char_choice > len(characters):
                    self.narrator.render_error("无效的人物序号")
                    continue

                character = characters[char_choice - 1]
                price = item['base_price']

                # 检查灵石数量
                char_data = char_repo.get(character.id)
                money = char_data.get('money', 0) if char_data else 0

                if money < price:
                    self.narrator.render_error(f"{character.name}的灵石不足（{money} < {price}）")
                    continue

                # 确认购买
                confirm = self.narrator.render_prompt(f"确认花费{price}灵石购买{item['name']}？(y/n)：")
                if confirm.lower() != 'y':
                    continue

                # 扣除灵石
                char_repo.update(character.id, {'money': money - price})

                # 添加到背包
                existing = inventory_repo.get_by_character_and_item(character.id, item_type, item['id'])
                if existing:
                    inventory_repo.update_quantity(existing['id'], existing['quantity'] + 1)
                else:
                    inventory_repo.create({
                        'character_id': character.id,
                        'item_type': item_type,
                        'item_id': item['id'],
                        'item_name': item['name'],
                        'quantity': 1
                    })

                # 如果是突破丹药，添加到突破物品列表
                if item_type == 'pill' and item['name'] in ['筑基丹', '金丹丹', '元婴丹', '化神丹']:
                    character.add_breakthrough_item(item['name'])
                    self.world.update_character(character.id, {
                        'breakthrough_items': character.breakthrough_items
                    })

                self.narrator.render_success(f"{character.name}成功购买了{item['name']}！")

            except ValueError:
                self.narrator.render_error("请输入有效的数字")

    def _inventory_system(self):
        """背包管理系统"""
        from database import InventoryRepository, CharacterRepository, get_database

        db = get_database()
        inventory_repo = InventoryRepository(db)
        char_repo = CharacterRepository(db)

        characters = self.world.get_all_characters()
        if not characters:
            self.narrator.render_error("没有找到人物")
            return

        while True:
            self.narrator.console.print("\n" + "=" * 60)
            self.narrator.console.print("🎒 背包管理")
            self.narrator.console.print("=" * 60)

            for i, char in enumerate(characters, 1):
                inventory = inventory_repo.get_by_character(char.id)
                item_count = sum(item['quantity'] for item in inventory) if inventory else 0
                self.narrator.console.print(f"  [cyan]{i}.[/cyan] {char.name}（{item_count}件物品）")

            self.narrator.console.print("\n[yellow]0. 返回[/yellow]")

            try:
                choice = int(self.narrator.render_prompt("请选择人物查看背包（输入序号）："))
                if choice == 0:
                    return
                if choice < 1 or choice > len(characters):
                    self.narrator.render_error("无效的人物序号")
                    continue

                character = characters[choice - 1]
                self._display_inventory(character, inventory_repo)

            except ValueError:
                self.narrator.render_error("请输入有效的数字")

    def _display_inventory(self, character, inventory_repo):
        """显示人物背包"""
        inventory = inventory_repo.get_by_character(character.id)

        while True:
            self.narrator.console.print("\n" + "=" * 60)
            self.narrator.console.print(f"🎒 {character.name}的背包")
            self.narrator.console.print("=" * 60)

            if not inventory:
                self.narrator.console.print("[yellow]背包空空如也[/yellow]")
            else:
                for i, item in enumerate(inventory, 1):
                    item_type_name = {
                        'pill': '丹药',
                        'mineral': '矿物',
                        'item': '物品'
                    }.get(item['item_type'], '其他')
                    self.narrator.console.print(f"  [cyan]{i}.[/cyan] {item['item_name']} x{item['quantity']}")
                    self.narrator.console.print(f"     类型: {item_type_name}")

            # 显示突破物品
            if character.breakthrough_items:
                self.narrator.console.print("\n【突破物品】")
                for item in character.breakthrough_items:
                    self.narrator.console.print(f"  • {item}")

            self.narrator.console.print("\n[yellow]0. 返回[/yellow]")

            try:
                choice = int(self.narrator.render_prompt("请选择要使用的物品（输入序号）："))
                if choice == 0:
                    return
                if choice < 1 or choice > len(inventory):
                    self.narrator.render_error("无效的物品序号")
                    continue

                item = inventory[choice - 1]
                self._use_item(character, item, inventory_repo)

            except ValueError:
                self.narrator.render_error("请输入有效的数字")

    def _use_item(self, character, item, inventory_repo):
        """使用物品"""
        from database import PillRepository, CharacterRepository, get_database

        db = get_database()
        pill_repo = PillRepository(db)
        char_repo = CharacterRepository(db)

        if item['item_type'] == 'pill':
            pill = pill_repo.get(item['item_id'])
            if pill:
                # 处理丹药效果
                effect = pill['effect']
                self.narrator.console.print(f"\n{character.name}服用了{pill['name']}！")
                self.narrator.console.print(f"效果: {effect}")

                # 特殊丹药效果
                if pill['pill_type'] == '突破丹':
                    # 突破丹自动添加到突破物品列表
                    if pill['name'] not in character.breakthrough_items:
                        character.add_breakthrough_item(pill['name'])
                        self.world.update_character(character.id, {
                            'breakthrough_items': character.breakthrough_items
                        })
                    self.narrator.render_success(f"{pill['name']}已存入突破物品！")

                elif pill['pill_type'] == '辅助丹':
                    if pill['name'] == '灵神丹':
                        # 增加修炼进度
                        character.cultivation_progress = min(100, character.cultivation_progress + 20)
                        self.world.update_character(character.id, {
                            'cultivation_progress': character.cultivation_progress
                        })
                        self.narrator.render_success(f"修炼进度增加20%！当前: {character.cultivation_progress}%")

                    elif pill['name'] == '延寿丹':
                        # 增加寿命
                        if not character.lifespan_extended:
                            character.lifespan_extended = True
                            character.lifespan = min(character.lifespan + 20, 
                                                   self.world.rules.lifespan_rules.get(character.cultivation_level, {}).get('extended_max', character.lifespan + 20))
                            self.world.update_character(character.id, {
                                'lifespan': character.lifespan,
                                'lifespan_extended': 1
                            })
                            self.narrator.render_success(f"寿命增加20年！当前: {character.lifespan}年")
                        else:
                            self.narrator.render_error("已服用过延寿丹")

                elif pill['pill_type'] == '疗伤丹':
                    self.narrator.render_success("伤势已恢复！")

                elif pill['pill_type'] == '解毒丹':
                    self.narrator.render_success("毒素已清除！")

                # 扣除物品
                if item['quantity'] > 1:
                    inventory_repo.update_quantity(item['id'], item['quantity'] - 1)
                else:
                    inventory_repo.delete(item['id'])

                # 刷新背包
                inventory = inventory_repo.get_by_character(character.id)

        else:
            self.narrator.render_error("该物品无法使用")

        self.narrator.render_prompt("按回车键继续...")


if __name__ == "__main__":
    app = SimulationApp()
    app.run()
