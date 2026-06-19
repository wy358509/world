# Tasks

- [x] Task 1: 配置 pytest 测试框架
  - [x] SubTask 1.1: 创建 pytest.ini 配置文件
  - [x] SubTask 1.2: 创建 tests 目录结构
  - [x] SubTask 1.3: 创建 conftest.py 测试配置（fixtures）

- [x] Task 2: 实现测试数据初始化
  - [x] SubTask 2.1: 创建 TestDataStorage 类（隔离测试数据目录）
  - [x] SubTask 2.2: 创建测试 fixtures 自动初始化和清理

- [x] Task 3: 编写世界定义层单元测试
  - [x] SubTask 3.1: 测试地点系统加载
  - [x] SubTask 3.2: 测试势力系统加载
  - [x] SubTask 3.3: 测试人物系统加载
  - [x] SubTask 3.4: 测试世界规则计算

- [x] Task 4: 编写时间推演引擎单元测试
  - [x] SubTask 4.1: 测试 GameTime 时间推进
  - [x] SubTask 4.2: 测试 DeterministicRandom 确定性随机数
  - [x] SubTask 4.3: 测试 Event 事件创建和转换
  - [x] SubTask 4.4: 测试 EventStorage 存储功能
  - [x] SubTask 4.5: 测试 GameStateStorage 状态存储

- [x] Task 5: 编写叙事渲染器单元测试
  - [x] SubTask 5.1: 测试视角切换功能
  - [x] SubTask 5.2: 测试事件多视角描述

- [x] Task 6: 编写接口集成测试
  - [x] SubTask 6.1: 测试 SimulationApp 初始化流程
  - [x] SubTask 6.2: 测试事件生成-存储-渲染完整流程

- [x] Task 7: 实现报错自动修复脚本
  - [x] SubTask 7.1: 创建错误日志记录模块
  - [x] SubTask 7.2: 创建修复建议生成脚本
  - [x] SubTask 7.3: 配置 pytest 错误钩子

# Task Dependencies
- [Task 2] depends on [Task 1]
- [Task 3, Task 4, Task 5] 可并行执行，依赖 [Task 1, Task 2]
- [Task 6] depends on [Task 3, Task 4, Task 5]
- [Task 7] depends on [Task 1]