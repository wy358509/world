# 测试错误修复建议报告

生成时间: 2026-06-20 19:11:26

错误总数: 3

---


## 错误 1: ('tests\\integration\\test_app_integration.py', 409, 'TestGameStateSaveAndLoad.test_load_game_state')

- **错误类型**: `AssertionError`
- **错误描述**: 断言失败，预期结果与实际结果不符
- **错误消息**: 年份应正确恢复
assert 328 == 335
 +  where 328 = <simulation.simulation_engine.GameTime object at 0x000001D5B7793D70>.year
 +    where <simulation.simulation_engine.GameTime object at 0x000001D5B7793D70> = <simulation.simulation_engine.SimulationEngine object at 0x000001D5B76BF470>.game_time
 +      where <simulation.simulation_engine.SimulationEngine object at 0x000001D5B76BF470> = <main.SimulationApp object at 0x000001D5B776BDD0>.engine
- **发生时间**: 2026-06-20 19:10:56

### 修复建议

1. 检查断言条件是否正确，预期值是否符合实际业务逻辑
2. 使用 print() 或调试工具查看实际值
3. 检查测试数据是否正确初始化
4. 验证被测试函数的返回值是否符合预期
5. 检查是否存在浮点数精度问题，考虑使用近似比较

### 堆栈跟踪

```
tests\integration\test_app_integration.py:432: in test_load_game_state
    assert new_app.engine.game_time.year == 335, "年份应正确恢复"
E   AssertionError: 年份应正确恢复
E   assert 328 == 335
E    +  where 328 = <simulation.simulation_engine.GameTime object at 0x000001D5B7793D70>.year
E    +    where <simulation.simulation_engine.GameTime object at 0x000001D5B7793D70> = <simulation.simulation_engine.SimulationEngine object at 0x000001D5B76BF470>.game_time
E    +      where <simulation.simulation_engine.SimulationEngine object at 0x000001D5B76BF470> = <main.SimulationApp object at 0x000001D5B776BDD0>.engine
```


---


## 错误 2: ('tests\\integration\\test_app_integration.py', 439, 'TestGameStateSaveAndLoad.test_reload_after_exit')

- **错误类型**: `AssertionError`
- **错误描述**: 断言失败，预期结果与实际结果不符
- **错误消息**: 年份应恢复
assert 328 == 340
 +  where 328 = <simulation.simulation_engine.GameTime object at 0x000001D5B77D1310>.year
 +    where <simulation.simulation_engine.GameTime object at 0x000001D5B77D1310> = <simulation.simulation_engine.SimulationEngine object at 0x000001D5B77D1940>.game_time
 +      where <simulation.simulation_engine.SimulationEngine object at 0x000001D5B77D1940> = <main.SimulationApp object at 0x000001D5B776B0E0>.engine
- **发生时间**: 2026-06-20 19:11:09

### 修复建议

1. 检查断言条件是否正确，预期值是否符合实际业务逻辑
2. 使用 print() 或调试工具查看实际值
3. 检查测试数据是否正确初始化
4. 验证被测试函数的返回值是否符合预期
5. 检查是否存在浮点数精度问题，考虑使用近似比较

### 堆栈跟踪

```
tests\integration\test_app_integration.py:469: in test_reload_after_exit
    assert new_app.engine.game_time.year == 340, "年份应恢复"
E   AssertionError: 年份应恢复
E   assert 328 == 340
E    +  where 328 = <simulation.simulation_engine.GameTime object at 0x000001D5B77D1310>.year
E    +    where <simulation.simulation_engine.GameTime object at 0x000001D5B77D1310> = <simulation.simulation_engine.SimulationEngine object at 0x000001D5B77D1940>.game_time
E    +      where <simulation.simulation_engine.SimulationEngine object at 0x000001D5B77D1940> = <main.SimulationApp object at 0x000001D5B776B0E0>.engine
```


---


## 错误 3: ('tests\\integration\\test_app_integration.py', 478, 'TestGameStateSaveAndLoad.test_save_with_location_perspective')

- **错误类型**: `FileNotFoundError`
- **错误描述**: 文件未找到错误
- **错误消息**: [Errno 2] No such file or directory: 'tests/test_data/game_state.json'
- **发生时间**: 2026-06-20 19:11:12

### 修复建议

1. 检查文件路径是否正确
2. 确认文件是否存在
3. 使用 os.path.exists() 验证路径
4. 检查工作目录是否正确
5. 考虑使用绝对路径

### 堆栈跟踪

```
tests\integration\test_app_integration.py:496: in test_save_with_location_perspective
    app._save_game_state()
main.py:60: in _save_game_state
    self.engine.save_game_state(
simulation\simulation_engine.py:1042: in save_game_state
    self.state_storage.save_state(time_data, perspective_data)
simulation\simulation_engine.py:384: in save_state
    with open(self.state_file, "w", encoding="utf-8") as f:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   FileNotFoundError: [Errno 2] No such file or directory: 'tests/test_data/game_state.json'
```


---


## 错误统计摘要

- AssertionError: 2 次
- FileNotFoundError: 1 次