---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-27'
Layer: L1
Domain: docs
Authority: docs/25-implementation/active/README.md
Summary: Blueprint, strategy, tactics, and execution plan for the next SharedBrain hive phase.
Tags:
- hive
- next-phase
- blueprint
- strategy
- tactics
- execution
---

# Hive Next Phase Plan

## 🗺️ 位置与职责

本文件把下一阶段蜂巢工作拆成四层：

- 蓝图：要建立什么样的统一对象与边界
- 战略：按什么顺序推进、先做什么后做什么
- 战术：每一类能力怎么切成可执行工作包
- 执行：落到什么文档、什么入口、什么验证面

## 📁 路由表

- 上位蓝图：`docs/25-implementation/active/20260325-sovereign-hive-blueprint.md`
- 当前程序：`docs/25-implementation/active/20260325-hive-sovereignty-program/README.md`
- 当前任务清单：`docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
- 研究入口：`docs/15-research/README.md`
- 文档恢复摘要：`MEMORY/WORK/20260325-sovereign-hive-blueprint/PRD.md`

## ✍️ 操作规范

- 先做可复用协议，再做角色细节
- 先打通主蜂巢与家庭中枢，再继续扩展更多子蜂巢
- 先保证唯一真实源和最小必要加载，再谈更大范围自治
- 与现有 `SOUL / nucleus / organs` 冲突时，优先融合，不另起一套平行系统

## 🔗 依赖关系

- 依赖于 `SOUL.md`
- 依赖于 `docs/20-architecture/README.md`
- 依赖于 `docs/25-implementation/active/20260325-sovereign-hive-blueprint.md`
- 依赖于 `docs/25-implementation/active/20260325-hive-sovereignty-program/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/20260327-hive-next-phase-plan.md
```

## 📚 文档位置

- [20260327-hive-next-phase-plan.md](20260327-hive-next-phase-plan.md) — 下一阶段完整拆解

## 🔄 如何更新本文件

- 当路线变化时同步更新蓝图、任务清单和程序索引
- 当新增阶段入口时先更新本文件，再补相关 contract / tests / CLI
- 每次修改后更新 `Updated:` 字段

## 1. 蓝图

### 1.1 目标

下一阶段不再扩大入口面，而是把蜂巢体系长成一个可持续演化的“主权树 + 模板树 + 运行树”。

### 1.2 需要冻结的对象

- `HiveNode`
- `HiveTemplate`
- `RoleTemplate`
- `NodeTemplate`
- `MemoryMountSet`
- `SovereigntyTree`
- `RunModeBinding`
- `LineageRecord`
- `GovernanceEnvelope`

### 1.3 需要维持的一致性

- `SOUL` 继续作为唯一宪法
- `nucleus / organs` 继续作为底层实现骨架
- `附身 / 自身 / 群体` 继续作为三种统一运行模式
- `驾驶舱` 继续作为你操控群体模式的高权限视角

## 2. 战略

### 2.1 优先级顺序

1. 个人主蜂巢与家庭中枢联动
2. 蜂巢模板体系
3. 角色能力包
4. 联邦记忆交换
5. 驾驶舱操作面

### 2.2 阶段目标

- 让新节点可以靠模板生成
- 让记忆、设定、技能、工具、权限分别有各自的权威源
- 让家庭成员可以递归分化，而不是直接堆成一个大平面
- 让主权、共享与联邦交换边界清晰

### 2.3 成功标准

- 能一键实例化个人/家庭/成员/工作角色
- 能解释每个节点的归属、继承与升级路径
- 能在不污染唯一真实源的前提下扩展更多子蜂巢

## 3. 战术

### 3.1 个人主蜂巢与家庭中枢

拆成三块：

- 个人主权视图
- 家庭共享视图
- 桥接角色与桥接记忆

重点先做：

- 哪些信息共享
- 哪些角色继承
- 哪些权限只在个人域有效

### 3.2 蜂巢模板体系

拆成三层模板：

- `NodeTemplate`
- `RoleTemplate`
- `HiveTemplate`

模板必须描述：

- 主原型 / 副原型
- 默认记忆挂载
- 默认技能包
- 默认工具权限
- 默认治理规则
- 是否允许继续分化

### 3.3 角色能力包

第一批角色能力包只覆盖：

- 数字分身
- 数字管家
- 工作助手
- 家庭健康助手
- 蜂后体系
- 史官

每个角色必须明确：

- 它会什么
- 它能调什么工具
- 它能看什么记忆
- 它不能做什么
- 什么情况必须升级

### 3.4 联邦记忆交换

记忆分五类：

- 基础常识层
- 公共知识层
- 主权分层记忆
- 联邦记忆
- 项目 / 运行时记忆

战术上先保证：

- 统一读路径
- 最小必要加载
- 继承视图优先
- 联邦交换只交换事实 / 摘要 / 共识结果

### 3.5 驾驶舱操作面

重点不是再造一个 UI，而是把以下控制链做成可解释、可审计、可回收：

- 附身
- 授权
- 分化
- 冻结
- 降级
- 回收
- 升级

## 4. 执行

### 4.1 推荐实施顺序

1. 先写模板和对象契约
2. 再把个人主蜂巢与家庭中枢联动打通
3. 再做角色能力包
4. 再做联邦记忆交换
5. 最后补驾驶舱操作面

### 4.2 文档落点

执行时所有新内容都应该优先回写到：

- `docs/25-implementation/active/20260325-sovereign-hive-blueprint.md`
- `docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
- `docs/25-implementation/active/20260325-hive-sovereignty-program/README.md`

### 4.3 验证方式

每一阶段都要验证：

- 文档是否通过 `context_compiler --validate`
- 相关 contract 是否一致
- CLI / tests / docs 是否描述同一件事
- 旧路径是否还有残留引用

## 5. Gaps / Assumptions

- 这份计划是下一阶段的拆解，不是实现本身。
- 目前默认先按个人主蜂巢 + 家庭中枢展开，而不是直接扩到更多家庭成员。
- 这份计划与 Hive Sovereignty Program 保持同一主线，不引入新的并行体系。
