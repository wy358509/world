# 测试错误修复建议报告

生成时间: 2026-06-19 10:26:04

错误总数: 2

---


## 错误 1: ('tests\\integration\\test_app_integration.py', 99, 'TestSimulationAppInitialization.test_initial_time_setting')

- **错误类型**: `AssertionError`
- **错误描述**: 断言失败，预期结果与实际结果不符
- **错误消息**: 初始年份应为 328
assert 329 == 328
 +  where 329 = <simulation.simulation_engine.GameTime object at 0x0000025B4E6E3FE0>.year
 +    where <simulation.simulation_engine.GameTime object at 0x0000025B4E6E3FE0> = <simulation.simulation_engine.SimulationEngine object at 0x0000025B4E6E2990>.game_time
 +      where <simulation.simulation_engine.SimulationEngine object at 0x0000025B4E6E2990> = <main.SimulationApp object at 0x0000025B4E61CBF0>.engine
- **发生时间**: 2026-06-19 10:26:02

### 修复建议

1. 检查断言条件是否正确，预期值是否符合实际业务逻辑
2. 使用 print() 或调试工具查看实际值
3. 检查测试数据是否正确初始化
4. 验证被测试函数的返回值是否符合预期
5. 检查是否存在浮点数精度问题，考虑使用近似比较

### 堆栈跟踪

```
tests\integration\test_app_integration.py:113: in test_initial_time_setting
    assert app.engine.game_time.year == 328, "初始年份应为 328"
E   AssertionError: 初始年份应为 328
E   assert 329 == 328
E    +  where 329 = <simulation.simulation_engine.GameTime object at 0x0000025B4E6E3FE0>.year
E    +    where <simulation.simulation_engine.GameTime object at 0x0000025B4E6E3FE0> = <simulation.simulation_engine.SimulationEngine object at 0x0000025B4E6E2990>.game_time
E    +      where <simulation.simulation_engine.SimulationEngine object at 0x0000025B4E6E2990> = <main.SimulationApp object at 0x0000025B4E61CBF0>.engine
```


---


## 错误 2: ('tests\\integration\\test_app_integration.py', 132, 'TestSimulationAppInitialization.test_default_behavior_without_stored_state')

- **错误类型**: `AssertionError`
- **错误描述**: 断言失败，预期结果与实际结果不符
- **错误消息**: 无存储状态时应使用默认年份
assert 329 == 328
 +  where 329 = <simulation.simulation_engine.GameTime object at 0x0000025B4E715A00>.year
 +    where <simulation.simulation_engine.GameTime object at 0x0000025B4E715A00> = <simulation.simulation_engine.SimulationEngine object at 0x0000025B4E715F40>.game_time
 +      where <simulation.simulation_engine.SimulationEngine object at 0x0000025B4E715F40> = <main.SimulationApp object at 0x0000025B4E715AF0>.engine
- **发生时间**: 2026-06-19 10:26:02

### 修复建议

1. 检查断言条件是否正确，预期值是否符合实际业务逻辑
2. 使用 print() 或调试工具查看实际值
3. 检查测试数据是否正确初始化
4. 验证被测试函数的返回值是否符合预期
5. 检查是否存在浮点数精度问题，考虑使用近似比较

### 堆栈跟踪

```
tests\integration\test_app_integration.py:146: in test_default_behavior_without_stored_state
    assert app.engine.game_time.year == 328, "无存储状态时应使用默认年份"
E   AssertionError: 无存储状态时应使用默认年份
E   assert 329 == 328
E    +  where 329 = <simulation.simulation_engine.GameTime object at 0x0000025B4E715A00>.year
E    +    where <simulation.simulation_engine.GameTime object at 0x0000025B4E715A00> = <simulation.simulation_engine.SimulationEngine object at 0x0000025B4E715F40>.game_time
E    +      where <simulation.simulation_engine.SimulationEngine object at 0x0000025B4E715F40> = <main.SimulationApp object at 0x0000025B4E715AF0>.engine
```


---


## 错误统计摘要

- AssertionError: 2 次