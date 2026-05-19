---
task: SharedBrain sovereign hive blueprint and strategic roadmap
slug: 20260325-sovereign-hive-blueprint
effort: extended
phase: design
progress: 1/1
mode: interactive
started: 2026-03-25T00:00:00Z
updated: 2026-03-25T00:00:00Z
Authority: docs/AGENTS.md
---

## Context

目标是把 SharedBrain 逐步演化成一个“主权分层、分形扩张、可持续演化”的数字生命蜂巢系统。

设计要求：

- 与现有 `SOUL / nucleus / organs / CLI / MCP / worker` 思想保持一致
- 不重做底层架构，而是在其上增加“蜂巢生命组织协议层”
- 支持三种模式：
  - 附身模式
  - 自身模式
  - 群体模式
- 未来支持家庭成员接入，并形成递归子蜂巢

## Canonical Decisions

### 1. 组织结构

- 推荐结构：`主链 + 侧网`
- 不是严格金字塔，也不是第一天就上完全联邦蜂巢

### 2. 基础原型层

固定 6 类：

- 主权原型
- 代理原型
- 协调原型
- 专业原型
- 治理原型
- 演化原型

### 3. 第一批应用角色

- 数字分身
- 数字管家
- 工作助手
- 家庭健康助手
- 蜂后体系
- 预留：史官

### 4. 蜂后

统一名词：`蜂后`

蜂后不是单人格 agent，而是三中枢控制面：

- 繁衍中枢
- 进化中枢
- 治理中枢

### 5. 记忆模型

推荐方案：

- `分层主权记忆 + 联邦同步 + 统一读取`

五类逻辑记忆：

- 基础常识层
- 公共知识层
- 主权分层记忆
- 联邦记忆
- 项目 / 运行时记忆

关键原则：

- 唯一真实源
- 最小必要加载
- 最大共享可能
- 最低维护成本
- 持续蒸馏与演化

### 6. 四类挂载

每个节点都通过四类挂载装配：

- 记忆挂载
- 设定挂载
- 技能挂载
- 工具挂载

### 7. 模板体系

三层模板：

- 原型模板
- 角色模板
- 蜂巢模板

## Critical Review Findings

1. 当前 `PossessionManager` 还是单活 session + 全局环境变量模型，不足以支撑驾驶舱 + 群体模式。
2. 当前角色定义有两套格式：
   - `RoleRegistry` 的扁平角色格式
   - `laowang.yaml` 的嵌套数字分身格式
   尚未统一。
3. 当前 `MemoryManager` 还是 Alpha 级的“按 agent/task 分层存储”，还不是主权继承视图模型。
4. 当前 `WorkerContext` 只有任务/记忆切片，不足以承载主权、技能、工具、权限挂载。
5. 当前 `Extension / Capability Catalog` 偏能力注册，不是完整节点模型。
6. 当前测试大量是 smoke test，缺少跨模式、跨主权、跨角色的集成验证。

## Recommended Next Phases

### Phase 0

- 完成统一蓝图
- 固定命名和 glossary
- 定义 `HiveNode` canonical schema

### Phase 1

- 定义 4 个基础 contract：
  - Node Identity Contract
  - Sovereignty & Possession Contract
  - Memory Mount Contract
  - Role/Skill/Tool Assembly Contract

### Phase 2

- 升级 possession 到 cockpit-aware multi-session model
- 升级 WorkerContext

### Phase 3

- 升级 D-Memory 到主权分层记忆视图模型

### Phase 4

- 实现蜂后模板化孵化、升级、回收

### Phase 5

- 落地第一批角色 MVP

## Recovery Instructions

新电脑或新会话恢复时，先读：

1. `/Volumes/Workspace/SharedBrain/docs/archive/root_cleanup_20260428/SOUL.md`
2. `/Volumes/Workspace/SharedBrain/docs/25-implementation/active/20260325-sovereign-hive-blueprint.md`
3. 本文件
4. `/Volumes/Workspace/SharedBrain/AGENTS.md`

如果需要继续推进，应默认从：

- 统一节点模型
- possession v2
- memory mount contract

这三项开始，而不是直接写具体角色实现。
