---
Type: LeafNavigator
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Updated: '2026-03-27'
Layer: L1
Domain: docs
Authority: docs/AGENTS.md
Summary: Active execution index for the Hive Sovereignty Program under the HIVE-CONTINUUM convergence frame.
Tags:
- implementation
- sovereignty
- hive
- hive-continuum
- digital-life
- program
---

# Hive Sovereignty Program — HIVE-CONTINUUM Execution Frame

## 1. 项目定位

本 Program 是 SharedBrain 当前 active execution track。

它复用既有 Hive Sovereignty 路径，但现在明确承载 **Project HIVE-CONTINUUM / 蜂巢连续体计划** 的实施准备与 wave-2 执行工作。

该 Program 不替换现有 B-OS 架构，而是在其上把 sovereignty、continuity、federation、multimodal surfaces、legacy continuity 收束为同一条执行主线。

## 2. Program 目标

建立以下能力与 gate vocabulary 的统一权威源：

- impacted layer
- impacted seam
- canonical truth object / contract
- owner domain
- blast radius
- success criteria / validation evidence

## 3. Execution frame

### 3.1 Phase-1 foundation stays valid

最大化兼容现有实现：

- `SOUL.md`
- `nucleus/`
- `organs/D-*`
- `RoleRegistry / Possession / Worker / EventBus / Extension / Memory`
- `ADR-020`

### 3.2 Phase-2 execution frame

以 HIVE-CONTINUUM 的四个 seams 作为当前执行框架：

- `Multimodal Surface Mesh`
- `Continuity Plane`
- `Federation & Collective Cognition Plane`
- `Legacy Continuity Subplane`

## 4. Current workstreams

### Program A — Multimodal Surface Mesh

- `D-Voice` operator/perception contracts
- dashboard vs cockpit surface semantics
- MCP voice ingress boundary
- `surface != truth` enforcement for multimodal surfaces

### Program B — Continuity Plane

- session persistence semantics
- device sync / mobility semantics
- migration integrity semantics
- conflict convergence semantics

### Program A × B — First runtime slice

- slice name: `Multimodal Surface Mesh × Continuity Plane`
- canonical truth objects: `TaskRecord` for live handoff execution, plus typed continuity artifacts for session / migration / conflict state
- owner domain: `D-Execution` owns canonical runtime and continuity truth; `D-Voice` / `D-Gateway` / `bin/` stay as surface owners only
- blast radius vocabulary: `local / device / node / family / cluster`
- gate vocabulary: active program, release readiness, PR template, and architecture workflow must classify this slice with the same seam / truth object / owner domain / blast radius nouns

### Program C — Federation & Collective Cognition

- family hive membership / delegation semantics
- collective deliberation / federated cognition semantics
- queen / assembly bridge for federated ownership
- governance scope above single-node sovereignty
- follow-up slice owner domain: `D-Governance` owns membership / delegation / deliberation truth; `D-Genesis` stays only as queen / assembly bootstrap bridge
- follow-up slice blast radius: default `family`, escalate to `cluster` only for explicit cross-family federation
- relation to first runtime slice: federation consumes the `Multimodal Surface Mesh × Continuity Plane` vocabulary and typed continuity artifacts, but does not take ownership of `TaskRecord` or `D-Execution` continuity truth
- success / validation entrypoints: freeze criteria and commands in `20260327-hive-next-phase-plan.md`, `release-readiness-checklist.md`, and `hive-sovereignty-runbook.md` before runtime work starts

### Program D — Legacy Continuity

- export / transfer / archive / restore semantics
- continuity transfer vs credential transfer boundary
- audit / policy / reversibility semantics
- follow-up slice owner domain: `D-Memory` owns `MemoryExportRecord` and export / transfer / archive / restore truth
- follow-up slice blast radius: default `node`, expand to `family` only for governed transfer / restore; any `cluster` archive campaign needs separate approval
- relation to first runtime slice: legacy continuity reuses the typed continuity discipline from `Multimodal Surface Mesh × Continuity Plane`, but keeps execution/session truth in `D-Execution` and keeps credentials out of scope
- success / validation entrypoints: freeze criteria and commands in `20260327-hive-next-phase-plan.md`, `release-readiness-checklist.md`, and `hive-sovereignty-runbook.md` before runtime work starts

### Program E — Cross-cutting gates

- PR classification
- seam-aware release readiness
- architecture governance workflow vocabulary
- first slice success criteria and validation commands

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
- `organs/D-Voice/**` / `bin/bos_web_dashboard.py` / `organs/D-Gateway/organs/mcp_tools.py`
  - 现阶段视为 Multimodal Surface Mesh 的 perception / observability / ingress surfaces
- `session_store.py / session_sync.py / context_migration.py / conflict_resolution.py`
  - 现阶段视为 Continuity Plane 的 truth-bearing runtime seams
- `family_hive.py / collective_mind.py / queen_system.py`
  - 现阶段视为 Federation & Collective Cognition 的 owner-domain surfaces
- `legacy_keeper.py`
  - 现阶段视为 Legacy Continuity Subplane 的治理入口

## 6. Program 门禁

每个阶段必须通过：

1. Change Classification Gate
2. Blueprint Gate
3. Architecture Review Gate
4. Implementation Readiness Gate
5. Verification Gate
6. Operational Readiness Gate

## 7. 权威文档入口

- `docs/20-architecture/40-vnext-layer-model.md`
- `docs/20-architecture/41-hive-continuum-contract-map.md`
- `docs/90-internal/governance/adr/ADR-021-hive-continuum-extension.md`
- `docs/25-implementation/active/20260327-hive-next-phase-plan.md`
- `docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
- `docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md`

## 8. 当前阶段

当前阶段：`Wave 2 / HIVE-CONTINUUM convergence`

目标：

- 让 public docs、active program、PR template、CI workflow 使用同一套 HIVE-CONTINUUM nouns
- 让 Multimodal / Continuity / Federation / Legacy 的 owner domain 与 truth object 可定位
- 让 release/readiness gate 可以直接审查 `surface != truth`
- 为第一个 runtime slice 提前准备成功标准与验证命令

## 9. 下一步

执行顺序见：

- `docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md`
- `docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`

当前已落地的基础入口：

- `bos genesis *` 系列入口：Hive Sovereignty 既有装配与运行基础
- `bin/bos_web_dashboard.py`：observability surface
- `D-Voice` + MCP voice handlers：multimodal ingress baseline
- `session_store / session_sync / context_migration / conflict_resolution`：continuity baseline
- `family_hive / collective_mind / legacy_keeper`：federation / legacy baseline

下一步优先推进：

- `Multimodal Surface Mesh × Continuity Plane` 第一实施 slice
- seam-aware tasks / readiness gates / PR classification
- federation / legacy 后续 slices 的 owner / blast radius / success / validation freeze

## 🗺️ 位置与职责

本文件是 Hive Sovereignty Program 的活跃入口页，用于把 HIVE-CONTINUUM 的执行框架、任务、发布准备与验证入口统一到一处。

## 📁 路由表

- 下一阶段计划：`docs/25-implementation/active/20260327-hive-next-phase-plan.md`
- 形式分层：`docs/20-architecture/40-vnext-layer-model.md`
- contract map：`docs/20-architecture/41-hive-continuum-contract-map.md`
- 任务：`docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
- 发布准备：`docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md`
- ADR：`docs/90-internal/governance/adr/ADR-021-hive-continuum-extension.md`

## ✍️ 操作规范

- 先更新协议、任务与 gate vocabulary，再补实现，避免 layer / seam / truth object 描述四处漂移。
- 与现有 `SOUL / nucleus / organs` 冲突时，优先融合改造，不新增平行体系。
- 发布前优先看 `release-readiness-checklist.md`，而不是依赖口头状态。

## 🔗 依赖关系

- 依赖于 `SOUL.md`、`docs/20-architecture/`、`nucleus/`、`organs/`
- 被 `docs/30-user-guides/`、`demos/`、`tests/`、PR review 与 CI gate 引用
- 任何新增 seam、truth object、first slice 或主权协议都应回写到这里的路由表与任务入口

## ✅ 验证与测试

- `python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/20260325-hive-sovereignty-program/README.md`
- `python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
- `python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md`

## 📚 文档位置

- 当前程序索引：本文件
- 下一阶段计划：`docs/25-implementation/active/20260327-hive-next-phase-plan.md`
- 运行收口：`docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md`

## 🔄 如何更新本文件

- 更新当前阶段时，同步修改任务清单与发布准备清单。
- 若新增 seam、first slice 或新 contract，先补路由表，再补对应验证入口。
- 更新后运行 `context_compiler --validate`，确保导航结构仍然合规。
