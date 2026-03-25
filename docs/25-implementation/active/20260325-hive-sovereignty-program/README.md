---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-25'
Authority: docs/AGENTS.md
Summary: Active program index for the Hive Sovereignty Blueprint and its phased implementation.
Tags:
- implementation
- sovereignty
- hive
- digital-life
- program
---

# Hive Sovereignty Program

## 1. 项目定位

本 Program 用于把 SharedBrain 从“具备附身、群体协作、记忆和扩展骨架的数字生命操作系统”推进为“具备统一主权协议、统一节点模型、统一治理流程的蜂巢数字生命平台”。

该 Program 不替换现有 B-OS 架构，而是在其上建立一层上位组织协议。

## 2. Program 目标

建立以下能力的统一权威源：

- 主权树
- 三模式运行协议
- 节点装配模板
- 记忆/设定/技能/工具挂载
- 群体运行治理
- 冻结、降级、回收与谱系
- 商业化大型项目持续迭代机制

## 3. 双轨策略

### 3.1 兼容轨

最大化兼容现有实现：

- `SOUL.md`
- `nucleus/`
- `organs/D-*`
- `RoleRegistry / Possession / Worker / EventBus / Extension / Memory`

### 3.2 终局轨

逐步推进到未来标准对象模型：

- `HiveNode`
- `SovereigntyTree`
- `AssemblyTemplate`
- `MountSet`
- `RunModeBinding`
- `LineageRecord`
- `GovernanceEnvelope`

## 4. 核心交付

### Program A — Identity & Sovereignty

- Node Identity Contract
- Sovereignty Contract
- Possession Contract v2
- Cockpit Mode 定义（第一版已落地）

### Program B — Mount & Memory

- Memory Mount Contract
- Persona Mount Contract
- Skill / Tool Mount Contract
- Federated Memory View Spec

### Program C — Collective Runtime

- Collective Runtime Contract
- Worker Assembly Contract
- External Agent Onboarding Contract
- Worker Governance Envelope

### Program D — Evolution & Governance

- Lineage Protocol
- Queen Protocol
- Freeze / Downgrade / Reclaim SOP
- Release Governance Model

## 5. 与现有模块的映射

- `RoleRegistry / RoleProfile / config/roles/*.yaml`
  - 现阶段视为模板与人格挂载的前身
- `PossessionSession / PossessionManager`
  - 现阶段视为附身运行绑定
- `WorkerContext / Hatcher / Swarm`
  - 现阶段视为群体运行绑定
- `MemoryManager / RoleMemoryManager / ContextInjector`
  - 现阶段视为记忆挂载与运行时注入
- `UnifiedExtension / ExtensionManager / DomainCapabilityCatalog`
  - 现阶段视为技能/工具挂载与能力目录
- `EventBus / MemoryExcretionBridge`
  - 现阶段视为生命周期事件与演化反馈闭环

## 6. Program 门禁

每个阶段必须通过：

1. Blueprint Gate
2. Architecture Review Gate
3. Implementation Readiness Gate
4. Verification Gate
5. Operational Readiness Gate

## 7. 权威文档入口

- 完整蓝图：
  - `docs/plans/2026-03-25-hive-sovereignty-blueprint-design.md`
- 实施计划：
  - `docs/plans/2026-03-25-hive-sovereignty-implementation-plan.md`
- 治理运行模型：
  - `docs/90-internal/governance/rfc/RFC-2026-005-Hive-Sovereignty-Operating-Model.md`
- 恢复记忆：
  - `MEMORY/WORK/20260325-hive-sovereignty-blueprint/README.md`

## 8. 当前阶段

当前阶段：`Phase 1 / 定义期`

目标：

- 冻结术语
- 明确对象模型
- 建立 Program 治理机制
- 形成第一版 task backlog

## 9. 下一步

执行顺序见：

- `docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
