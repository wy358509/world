# 自动化测试流程 Spec

## Why
当前项目缺少自动化测试体系，无法验证代码正确性，也无法在出错时自动修复。需要建立完整的测试流程确保代码质量和稳定性。

## What Changes
- 创建 pytest 测试框架配置
- 初始化测试数据库（测试数据目录隔离）
- 编写三层架构各模块的单元测试
- 编写接口集成测试
- 配置报错自动修复脚本（捕获异常并记录，提供修复建议）

## Impact
- Affected specs: 无（新增功能）
- Affected code: 所有核心模块（world_definition.py, simulation_engine.py, narrator.py）

## ADDED Requirements

### Requirement: 测试框架配置
系统应提供 pytest 测试框架配置，支持自动发现和运行测试。

#### Scenario: 运行测试
- **WHEN** 用户执行 `pytest` 命令
- **THEN** 系统自动发现并运行所有测试文件

### Requirement: 测试数据初始化
系统应提供独立的测试数据目录，与生产数据隔离。

#### Scenario: 初始化测试数据
- **WHEN** 测试开始运行
- **THEN** 系统自动创建独立的测试数据目录
- **AND** 测试结束后清理测试数据

### Requirement: 单元测试覆盖
系统应为三层架构各模块提供单元测试。

#### Scenario: 世界定义层测试
- **WHEN** 运行世界定义层测试
- **THEN** 验证地点、势力、人物数据正确加载
- **AND** 验证世界规则计算正确

#### Scenario: 时间推演引擎测试
- **WHEN** 运行时间推演引擎测试
- **THEN** 验证时间推进逻辑正确
- **AND** 验证确定性随机数生成一致
- **AND** 验证事件生成和存储正确

#### Scenario: 叙事渲染器测试
- **WHEN** 运行叙事渲染器测试
- **THEN** 验证视角切换功能正确
- **AND** 验证事件描述生成正确

### Requirement: 接口集成测试
系统应提供模块间交互的集成测试。

#### Scenario: 应用启动测试
- **WHEN** 创建 SimulationApp 实例
- **THEN** 三层架构正确初始化
- **AND** 游戏状态正确加载

#### Scenario: 事件查看流程测试
- **WHEN** 用户查看事件
- **THEN** 事件正确生成并存储
- **AND** 多视角描述正确渲染

### Requirement: 报错自动修复
系统应捕获测试异常并提供修复建议。

#### Scenario: 测试失败处理
- **WHEN** 测试执行失败
- **THEN** 系统记录错误详情到日志文件
- **AND** 系统生成修复建议报告