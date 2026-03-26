---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-26'
Layer: L1
Domain: docs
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

当前阶段：`Phase 2 / 集成与收口期`

目标：

- 将 `HiveNode / Possession v2 / NodeRegistrationView / MemorySovereigntyContext` 统一为可复用的运行契约
- 收束 `附身 / 自身 / 群体` 三模式的控制链与观测面
- 让 `queen`、`execution synth`、`memory views`、`cockpit` 的实现状态与协议保持一致
- 补齐发布准备与回归入口

## 9. 下一步

执行顺序见：

- `docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md`
- `docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`

当前已落地的第一批应用角色入口：

- `bos genesis twin describe/spawn`：数字分身 MVP 入口
- `bos genesis steward describe/spawn`：数字管家 MVP 入口
- `bos genesis work describe/spawn`：工作助手 MVP 入口
- `bos genesis health describe/spawn`：家庭健康助手 MVP 入口
- `bos genesis historian describe/spawn`：史官 MVP 入口
- `bos genesis member describe/spawn`：家庭成员子蜂巢入口
- `bos genesis family describe/spawn`：家庭中枢入口
- `bos genesis personal describe/spawn`：个人主蜂巢入口
- `bos genesis hive list`：蜂巢模板联动视图
- `bos genesis hive overview`：蜂巢模板分组总览
- `bos genesis role list`：角色模板浏览入口
- `bos genesis hive linkage`：个人主蜂巢与家庭中枢联动视图

下一步优先推进：

- 家庭成员与个人/家庭联动矩阵

## 🗺️ 位置与职责

本文件是 Hive Sovereignty Program 的活跃入口页，用于把蓝图、任务、发布准备与验证入口统一到一处，方便后续按阶段推进与回看。

## 📁 路由表

- 蓝图：`docs/25-implementation/active/20260325-sovereign-hive-blueprint.md`
- 任务：`docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
- 发布准备：`docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md`
- 恢复记忆：`MEMORY/WORK/20260325-sovereign-hive-blueprint/PRD.md`

## ✍️ 操作规范

- 先更新协议与任务，再补实现，避免角色/记忆/治理字段四处散落。
- 与现有 `SOUL / nucleus / organs` 冲突时，优先融合改造，不新增平行体系。
- 发布前优先看 `release-readiness-checklist.md`，而不是依赖口头状态。

## 🔗 依赖关系

- 依赖于 `SOUL.md`、`docs/20-architecture/`、`nucleus/`、`organs/`
- 被 `docs/30-user-guides/`、`demos/`、`tests/` 与执行类入口引用
- 任何新增节点/模板/主权协议都应回写到这里的路由表与任务入口

## ✅ 验证与测试

- 已验证 `tests/unit/organs/D-Execution/test_possession_multi_session.py`
- 已验证 `python demos/tools/run_all_demos.py --list`
- 已验证 `python demos/tools/run_all_demos.py --only governance-cockpit`
- 已验证 `context_compiler --validate docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md`

## 📚 文档位置

- 当前程序索引：本文件
- 当前蓝图：`docs/25-implementation/active/20260325-sovereign-hive-blueprint.md`
- 运行收口：`docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md`

## 🔄 如何更新本文件

- 更新当前阶段时，同步修改任务清单与发布准备清单。
- 若新增子阶段或新 contract，先补路由表，再补对应验证入口。
- 更新后运行 `context_compiler --validate`，确保导航结构仍然合规。
