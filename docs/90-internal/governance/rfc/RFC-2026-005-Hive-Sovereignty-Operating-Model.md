---
id: RFC-2026-005
title: Hive Sovereignty Operating Model
status: PROPOSED
owner: '@Prime'
created: 2026-03-25
authority: docs/90-internal/governance/rfc
tags: [governance, sovereignty, hive, operating-model]
---

# RFC-2026-005: Hive Sovereignty Operating Model

## 1. 背景

SharedBrain 当前已经具备附身、群体协作、事件解耦、记忆闭环、扩展注册等核心能力，但这些能力还缺少统一的上位治理模型。

如果继续仅以“专项文档 + 分域实现”方式推进，项目会逐步出现：

- 术语分裂
- 边界漂移
- 文档失真
- 实现脱节
- 交付节奏不可持续

因此需要一个 Operating Model，把蓝图、职责、节奏、门禁和交付流程固定下来。

## 2. 提案

建立 Hive Sovereignty Operating Model，要求后续与数字生命、附身、群体协作、模板、挂载、治理相关的改动，统一纳入以下治理结构。

## 3. 四层文档治理

### 3.1 Constitution

- 权威源：`SOUL.md`
- 描述系统公理、主权边界、不可违背规则

### 3.2 Strategy

- 权威源：PRD、Roadmap、Program 说明
- 描述业务目标、用户价值、阶段规划

### 3.3 Blueprint

- 权威源：蓝图文档、协议文档、目标对象模型
- 描述系统应如何组织

### 3.4 Implementation

- 权威源：active program、tasks、phase checkpoint、review report
- 描述当前阶段实际推进内容

## 4. 变更入口

所有重要变更必须走以下入口之一：

- RFC：跨域规则、架构与治理变更
- ADR：局部技术决策
- Track Plan：实施计划与 backlog

## 5. 阶段门禁

每个 Program / Phase 必须通过五道 gate：

1. `Blueprint Gate`
   - 关键概念是否有统一定义
   - 是否明确当前与终局边界

2. `Architecture Review Gate`
   - 是否满足层级依赖
   - 是否复用现有器官能力
   - 是否引入新的跨域风险

3. `Implementation Readiness Gate`
   - 是否有明确 task backlog
   - 是否有测试与验证策略
   - 是否有责任人

4. `Verification Gate`
   - 是否有单元测试/集成测试/文档校验
   - 是否明确剩余风险

5. `Operational Readiness Gate`
   - 是否有 runbook
   - 是否有降级/冻结/回滚路径
   - 是否有监控与审计口径

## 6. 职责矩阵

### Prime / Product Sovereign

- 决定愿景、目标和主权边界
- 拥有最终冻结权与仲裁权

### Chief Architect

- 维护蓝图、协议、对象模型
- 审核跨域一致性

### Track Owner

- 对单个 program / phase 结果负责
- 负责推进 backlog、同步风险和交付节奏

### Domain Owner

- 对器官域边界和实现一致性负责

### Governance Owner

- 负责权限、审计、风险分级、冻结和回收机制

### Operations Owner

- 负责运行、发布、回滚、可观测性

### Documentation Steward

- 负责权威源同步、文档可追溯性和入口清晰度

## 7. 评审节奏

### 周节奏

- Track Sync
- 风险清单更新

### 双周节奏

- Architecture Review
- Governance Review

### 月节奏

- Program Review
- Backlog Reprioritization

### 季度节奏

- North-Star 校准
- Compatibility Track 收口评估
- 运营成熟度复盘

## 8. 执行原则

- 先收束协议，再推进实现
- 先兼容现状，再逐步迁移终局模型
- 不把愿景文档当作已实现事实
- 不在缺少 gate 的情况下推进高影响改动

## 8.1 治理动作反馈闭环

对于 Hive Sovereignty 相关运行节点，`freeze / downgrade / reclaim / restore` 不再只是文档动作，必须具备最小闭环：

- 可以通过治理入口显式执行
- 会回写到结果审计链
- 会在 `audit-results` 视图中反映最新 `governance_status`
- 会保留最后一次治理动作与原因

当前兼容轨的最小操作面包括：

- `bos governance apply-action`
- `bos governance audit-results`

## 9. 首个适用 Program

本 Operating Model 首先适用于：

- `20260325-hive-sovereignty-program`

## 10. 预期收益

- 降低术语和对象模型分裂
- 提升跨域协作稳定性
- 提升文档和实现的一致性
- 让项目具备可持续的商业化大项目迭代能力
