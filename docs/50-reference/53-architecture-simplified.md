---
Type: LeafNavigator
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Updated: '2026-03-30'
Domain: docs/reference
Authority: docs/20-architecture/40-vnext-layer-model.md
Layer: L3
Summary: Plain-English guide to the recommended SharedBrain architecture, including the Coordination Layer and Sovereign Lifeform Layer.
Tags:
- reference
- architecture
- onboarding
- plain-english
- swarm
---

## 0. 形式化摘要 ≝

```logic
Document(ArchitectureGuidePlainEnglishV2) :
    Define(Goal)    : 用更易读的方式解释 SharedBrain 的推荐架构表达与未来蜂群演进方向
    Define(Scope)   : 宪法层、内核层、能力域、协调层、生命层、外部表面
□ (Architecture_Guide_Clear ↔ New_readers_can_explain_both_runtime_law_and_semantic_layers)
Constraint: "[!!] Plain-English docs must stay aligned with canonical architecture and ADR decisions"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户需要“通俗版架构解释”或“为什么还需要协调层/生命层”时，优先使用本页。
>
> **使用时机**:
> 1. 新开发者第一次理解 SharedBrain
> 2. 需要把复杂架构翻译成 plain-English 时
>
> **禁止行为**:
> - 不要让本页与 `ARCHITECTURE.md`、`docs/20-architecture/40-vnext-layer-model.md` 或 `docs/20-architecture/41-hive-continuum-contract-map.md` 产生语义冲突

> **Truth boundary**: This page is a reference-only plain-English companion.
> If it conflicts with `ARCHITECTURE.md` or `docs/20-architecture/`, the
> canonical architecture packet wins.

# Architecture Guide (Plain English)

## 🗺️ 位置与职责

本页用 plain-English 方式解释 SharedBrain 的 current-state 架构表达，帮助新读者快速理解 layer model、owner domains 与 federation approval surface。

## 📁 路由表

| 关注点 | 主路径 | 说明 |
|---|---|---|
| canonical layer model | ../20-architecture/40-vnext-layer-model.md | current-state layer / owner-domain map |
| contract map | ../20-architecture/41-hive-continuum-contract-map.md | truth objects、blast radius、approval journey |
| mapping registry | ../20-architecture/42-semantic-physical-mapping-matrix.md | concern 级 owner / truth / surface / verification |
| root overview | ../../ARCHITECTURE.md | 顶层 architecture summary |

## ✍️ 操作规范

- 本页负责解释，不负责定义 truth ownership
- 需要 authoritative contract / owner answer 时，跳转到 vNext layer model、contract map 或 `42-semantic-physical-mapping-matrix.md`
- 保持与 canonical docs 同步，不要在此页引入新的 owner-domain 说法

## 🔗 依赖关系

- 上游：../../ARCHITECTURE.md, ../20-architecture/README.md, ../20-architecture/40-vnext-layer-model.md, ../20-architecture/41-hive-continuum-contract-map.md
- 上游：../20-architecture/42-semantic-physical-mapping-matrix.md
- 下游：onboarding、plain-English architecture explanation

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/50-reference/53-architecture-simplified.md
```

## 📚 文档位置

- [../20-architecture/README.md](../20-architecture/README.md) — architecture navigator
- [../20-architecture/40-vnext-layer-model.md](../20-architecture/40-vnext-layer-model.md) — formal current-state layer model
- [../20-architecture/41-hive-continuum-contract-map.md](../20-architecture/41-hive-continuum-contract-map.md) — control-plane and federation contract map
- [../20-architecture/42-semantic-physical-mapping-matrix.md](../20-architecture/42-semantic-physical-mapping-matrix.md) — semantic / physical concern registry
- ../../docs/archive/root_cleanup_20260428/SOUL.md — constitutional source

## 🔄 如何更新本文件

- canonical architecture packet 更新时同步更新本页语言表达
- 不新增独立 truth-object 定义；只解释 canonical docs
- 每次修改后重新运行 `context_compiler --validate`

## SharedBrain in one sentence

SharedBrain 不是单纯的“microkernel + organs”。
它更准确地说是一个 **constitutional swarm operating system**：
有宪法、有内核、有能力域、有协调层、有生命层，也有统一对外表面。

## The shortest possible model

```mermaid
flowchart TB
    U["Users / External Agents"] --> SURF["External Surfaces<br/>bin / CLI / daemon / API / MCP / cockpit"]
    SURF --> COORD["Coordination<br/>workflow / conductor / orchestration"]
    SURF --> LIFE["Sovereign Lifeforms<br/>node / hive / possession / cockpit"]
    COORD --> DOM["Capability Domains<br/>D-* organs"]
    LIFE --> DOM
    DOM --> MK["Z-Microkernel"]
    MK --> CORE["Z-Core + SOUL"]
    CORE --> SPORE["Z-Spore"]
```

## The physical law vs the semantic model

### Physical runtime law

This part is strict and technical:

`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`

It tells you who can depend on whom.

### Semantic architecture

This part explains what the system *means*:

- **Primal Substrate** — the base primitives (`Z-Spore`)
- **Constitution & Law** — axioms, intent, rules (`docs/archive/root_cleanup_20260428/SOUL.md`, `Z-Core`)
- **Kernel Substrate** — routing, session, events, transport (`Z-Microkernel`)
- **Capability Domains** — actual organs that do work (`D-*`)
- **Coordination Layer** — workflow, conductor, orchestration, scheduler
- **Sovereign Lifeform Layer** — HiveNode, NodeAssembly, lineage, possession, cockpit
- **External Surfaces** — `bin/`, daemon, API, MCP

The main insight is: the repo already has the last two layers in fragments; vNext gives them official names.

## Why this is not a one-to-one mapping

SharedBrain should not force semantic architecture into a **one-to-one** directory mapping.

- semantic concerns often span multiple physical files
- one physical module can support several semantic concerns
- what must stay stable is owner / truth / verification, not a full directory bijection

So this is **not a directory remap**.  
The canonical concern-level answer lives in `42-semantic-physical-mapping-matrix.md`.

The current second-stage extension also has a formal name:

- **Project HIVE-CONTINUUM / 蜂巢连续体计划**

It makes four additional seams explicit without changing the physical runtime law:

- **Multimodal Surface Mesh** — voice, dashboard, operator cockpit, voice MCP handlers
- **Continuity Plane** — session persistence, device sync, migration, conflict convergence
- **Federation & Collective Cognition Plane** — family hive, deliberation, collective inference
- **Legacy Continuity Subplane** — export, transfer, archive, restore

## What the Coordination Layer means

Think of it as the equivalent of a biological organ system.
A single organ can do one thing. The coordination layer makes many organs work together.

It owns concerns like:

- workflow
- conductor
- orchestration
- phase / cycle
- scheduler
- delegation
- control plane

Most of it is implemented today across:

- `organs/D-Governance/organs/execution/`
- `organs/D-Governance/organs/voting/`
- `organs/D-Execution/`
- `nucleus/interfaces/`
- `nucleus/Z-Microkernel/`

## What the Sovereign Lifeform Layer means

This is the layer where the system stops looking like a toolbox and starts looking like a digital being.

It owns concerns like:

- HiveNode
- NodeAssembly
- lineage
- sovereignty
- possession
- cockpit
- native / collective runtime modes
- queen / template / hive spawning

Most of it is implemented today across:

- `nucleus/interfaces/`
- `organs/D-Genesis/`
- `organs/D-Memory/`
- `organs/D-Gateway/`
- governance seams in `organs/D-Governance/organs/governance/` and `organs/D-Governance/organs/voting/`

## Why this matters for future swarm mode

If SharedBrain stays framed only as “kernel + organs”, it will be hard to reason about:

- multi-machine operation
- many roles
- hierarchy between nodes and hives
- cockpit control
- distributed session/possession
- lineage and memory continuity

The new framing solves that by making **coordination** and **lifeform realization** explicit architectural concerns.

## What changed in the current repo

Recent code pushed the architecture one step further:

- `D-Voice` means SharedBrain now has a real multimodal ingress organ
- `bin/bos_web_dashboard.py` means cockpit/dashboard is now a concrete operator surface
- `session_store.py`, `session_sync.py`, `context_migration.py`, and `conflict_resolution.py` mean continuity is no longer theoretical
- `family_hive.py`, `collective_mind.py`, and `legacy_keeper.py` mean family/federation/legacy semantics are now explicit runtime concerns

So the updated mental model is:

`base stack + Coordination + Sovereign Lifeform + HIVE-CONTINUUM seams`

## Directory guide

| Layer | Primary locations |
|---|---|
| External Surfaces | `bin/` |
| Coordination Layer | `organs/D-Governance/organs/execution/`, `organs/D-Governance/organs/voting/`, `organs/D-Execution/`, `nucleus/interfaces/` |
| Sovereign Lifeform Layer | `nucleus/interfaces/`, `organs/D-Genesis/`, `organs/D-Memory/`, `organs/D-Gateway/` |
| Capability Domains | `organs/D-*` |
| Kernel Substrate | `nucleus/Z-Microkernel/` |
| Constitution & Law | `docs/archive/root_cleanup_20260428/SOUL.md`, `nucleus/Z-Core/` |
| Primal Substrate | `nucleus/Z-Spore/` |

## Wave-2 seam guide

| Seam | Primary locations |
|---|---|
| Multimodal Surface Mesh | `organs/D-Voice/`, `bin/bos_web_dashboard.py`, `organs/D-Gateway/organs/mcp_tools.py` |
| Continuity Plane | `organs/D-Continuity/organs/session/session_store.py`, `organs/D-Continuity/organs/session/session_sync.py`, `organs/D-Continuity/organs/continuity/context_migration.py`, `organs/D-Continuity/organs/continuity/conflict_resolution.py` |
| Federation & Collective Cognition Plane | `organs/D-Governance/organs/governance/federation/family_hive.py`, `organs/D-Governance/organs/governance/collaboration/collective_mind.py`, `organs/D-Governance/organs/voting/approval_router.py`, `organs/D-Governance/organs/uri/uri_registrar.py`, `organs/D-Genesis/organs/queen_system.py` |
| Legacy Continuity Subplane | `organs/D-Memory/organs/legacy_keeper.py` |

## What not to confuse

- `bin/` is a surface, not the source of truth.
- `D-*` organs provide capabilities, not the full global order of the system.
- `HiveNode`, `NodeAssembly`, `possession`, and `cockpit` should not become separate incompatible models.
- A local single-node setup should be treated as the smallest case of a future swarm, not a separate philosophy.

## Post-PR13 / current operator approval journey

- Cluster-scope `bos://hive/federate/*` calls and cluster-scope `bos://memory/export|transfer|archive|restore` calls can return `approval_required` with a durable `DecisionProposalRecord`.
- `GET /approval/pending`, `GET /approval/pending/{proposal_id}`, `bos approval pending --limit 10`, and `bos approval show <proposal_id>` are the current read surfaces over the same queued approval truth. `bos federation approval-pending` and `bos federation approval-show` remain compatibility aliases only for older operator flows.
- `POST /approval/submit` and `bos approval submit <proposal_id> --approver <name> --reason <text>` are the preferred operator write surfaces across both federation and legacy continuity approvals; `bos federation approval-submit` remains a compatibility alias and `DecisionProposalRecord` / `ApprovalRequest` remain the control-plane truth contracts.

## See also

- [`ARCHITECTURE.md`](../../ARCHITECTURE.md) — canonical architecture overview
- [`docs/20-architecture/README.md`](../20-architecture/README.md) — architecture navigator
- [`docs/20-architecture/40-vnext-layer-model.md`](../20-architecture/40-vnext-layer-model.md) — formal current-state layer model
- [`docs/20-architecture/41-hive-continuum-contract-map.md`](../20-architecture/41-hive-continuum-contract-map.md) — control-plane and federation contract map
- `docs/archive/root_cleanup_20260428/SOUL.md` — constitutional source
