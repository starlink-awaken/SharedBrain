---
Type: LeafNavigator
Status: ACTIVE
Version: 2.1.0
Owner: '@Prime'
Updated: '2026-03-31'
Authority: ARCHITECTURE.md
Layer: L3
Domain: docs
Summary: Recommended vNext layer model for SharedBrain, extended by Project HIVE-CONTINUUM to cover multimodal surfaces, continuity, federation, approval, and legacy continuity.
Tags:
- architecture
- layering
- coordination
- hive
- sovereignty
- continuity
- federation
- approval
- multimodal
---

## 0. 形式化摘要 ≝

```logic
Document(SharedBrainVNextLayerModelV2_1) :
    Define(Goal)    : 给出 SharedBrain 从 overlay formalization 进入 HIVE-CONTINUUM 的正式分层表达
    Define(Scope)   : stable stack, semantic overlays, wave-2 seams, control-plane gates, constraints, contract routing
□ (Layer_Model_Useful ↔ Reviews_can_locate_surface_continuity_federation_approval_lifeform_changes_without_replatforming)
Constraint: "[!!] Preserve the physical runtime dependency law while extending semantic overlays"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户或 agent 需要判断某项变更属于哪个层、是否只是新增 surface、是否触及 continuity / federation / approval / lifeform semantics、是否应该新增 root runtime 包时，优先使用本页。
>
> **使用时机**:
> 1. 评估架构方向、ADR、swarm / hive 演进方案时
> 2. 需要把 `Z-* / D-* / bin` 与 `Coordination / Lifeform / Continuity / Federation / Approval` 联系起来时
>
> **禁止行为**:
> - 不要把本页误解为“必须马上重排所有目录”
> - 不要把 wave-2 seams 误解为新的物理 root runtime domain

# SharedBrain vNext Layer Model

## 🗺️ 位置与职责

本文件是 SharedBrain current-state packet 的正式分层页，负责冻结当前推荐的 layer model、semantic seams、owner-domain boundary 与 compatibility bridge 解释，帮助评审者在不重排目录的前提下定位 continuity / federation / approval / lifeform 变更。

## 📁 路由表

- 根架构总览：`/Volumes/Workspace/SharedBrain/ARCHITECTURE.md`
- 架构总入口：`/Volumes/Workspace/SharedBrain/docs/20-architecture/README.md`
- contract map：`/Volumes/Workspace/SharedBrain/docs/20-architecture/41-hive-continuum-contract-map.md`
- mapping registry：`/Volumes/Workspace/SharedBrain/docs/20-architecture/42-semantic-physical-mapping-matrix.md`
- active next-phase plan：`/Volumes/Workspace/SharedBrain/docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- active release gate：`/Volumes/Workspace/SharedBrain/docs/99-internal/05-wip/active/release-readiness-checklist.md`

## ✍️ 操作规范

- 当任务涉及 current-state layer、owner domain、surface-vs-truth boundary 或 seam classification 时，优先先读本页，再进入具体代码文件。
- 当任务需要把 semantic concern 落到具体代码时，使用 `42-semantic-physical-mapping-matrix.md`，而不是强行做 one-to-one 目录映射。
- 不要把本页中的 semantic seam 误解为新的 root runtime domain。
- 若 continuity / approval / federation ownership 发生变化，必须同步更新本页、`41-hive-continuum-contract-map.md` 与 active docs。

## 🔗 依赖关系

- 依赖 `ARCHITECTURE.md`
- 依赖 `docs/20-architecture/41-hive-continuum-contract-map.md`
- 依赖 `docs/20-architecture/42-semantic-physical-mapping-matrix.md`
- 依赖 `docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- 依赖 `docs/99-internal/05-wip/active/release-readiness-checklist.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/40-vnext-layer-model.md
```

## 📚 文档位置

- 当前分层页：本文件
- contract map：`docs/20-architecture/41-hive-continuum-contract-map.md`
- mapping registry：`docs/20-architecture/42-semantic-physical-mapping-matrix.md`
- active next-phase plan：`docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- active release gate：`docs/99-internal/05-wip/active/release-readiness-checklist.md`

## 🔄 如何更新本文件

- 当 layer 命名、owner-domain 解释、compatibility bridge 状态变化时同步更新。
- 修改后必须同步检查 `41-hive-continuum-contract-map.md` 与 active docs 是否仍一致。
- 修改后运行 `context_compiler --validate` 确认导航结构仍有效。

## 1. Why this document exists

SharedBrain 当前的物理分层仍然稳定且必要：

`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`

但系统语义已经不止于 “microkernel + organs”。
第一阶段已经把两类高阶语义正式命名：

- **Coordination Layer**
- **Sovereign Lifeform Layer**

最近的 current-state code 又把第二阶段能力推成了可观测现实：

- `D-Voice` + dashboard + MCP voice handlers 让 **multimodal surfaces** 成为实义对象
- `D-Continuity` 的 `session_store` / `session_sync` / `context_migration` / `conflict_resolution` 让 **continuity plane** 成为 explicit runtime concern
- `family_hive` / `collective_mind` / `approval_router` / `approval_queue` 让 **federation / collective cognition / approval journey** 进入控制面真实代码
- `legacy_keeper` + `D-Memory` URI policy surfaces 让 **legacy continuity** 进入可治理、可审计的 operator 语义

因此，当前推荐模型不再只是：

`Coordination + Sovereign Lifeform`

而是：

`Coordination + Sovereign Lifeform + HIVE-CONTINUUM seams`

当前执行 companion packet 位于：

- `docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- `docs/99-internal/05-wip/active/release-readiness-checklist.md`

旧的 `docs/25-implementation/active/20260325-hive-sovereignty-program/` 仍可作为兼容性历史材料读取，但不再是 current execution packet。

## 2. Current vs Better vs HIVE-CONTINUUM vs Ideal

### 2.1 Current

```mermaid
flowchart TB
    U["User / External Clients"] --> BIN["bin / CLI / daemon / API"]
    BIN --> ORG["organs/D-*"]
    ORG --> MK["Z-Microkernel"]
    MK --> CORE["Z-Core"]
    CORE --> SPORE["Z-Spore"]
    ORG -.implicit.-> COORD["workflow / orchestration"]
    ORG -.implicit.-> LIFE["node / hive / possession / cockpit"]
```

### 2.2 Better (phase 1)

```mermaid
flowchart TB
    U["User / @Prime / External Agents"] --> SURF["External Surfaces Layer<br/>bin / CLI / daemon / API / MCP / cockpit"]

    SURF --> COORD["Coordination Layer<br/>workflow / conductor / orchestration / scheduler / control plane"]
    SURF --> LIFE["Sovereign Lifeform Layer<br/>HiveNode / NodeAssembly / lineage / possession / native / collective / cockpit"]

    COORD --> DOM["Capability Domains Layer<br/>D-* organs"]
    LIFE --> DOM

    DOM --> MK["Kernel Substrate Layer<br/>Z-Microkernel"]
    MK --> CORE["Constitution & Law Layer<br/>Z-Core + SOUL"]
    CORE --> SPORE["Primal Substrate Layer<br/>Z-Spore"]
```

### 2.3 HIVE-CONTINUUM (phase 2 / current recommendation)

```mermaid
flowchart TB
    U["User / @Prime / External Agents"] --> SURF["External Surfaces Layer<br/>CLI / daemon / API / MCP / cockpit / dashboard / voice"]

    SURF --> COORD["Coordination Layer<br/>workflow / conductor / orchestration / scheduler / control plane"]
    SURF --> LIFE["Sovereign Lifeform Layer<br/>node / hive / possession / cockpit / lineage / assembly"]

    SURF -.multimodal.-> MM["Multimodal Surface Mesh<br/>D-Voice / dashboard / voice MCP"]
    COORD -.continuity.-> CONT["Continuity Plane<br/>D-Continuity session / sync / migration / conflict"]
    LIFE -.federation.-> FED["Federation & Collective Cognition Plane<br/>family hive / collective mind / approval journey"]
    LIFE -.legacy.-> LEG["Legacy Continuity Subplane<br/>memory export / transfer / archive / restore"]

    COORD --> DOM["Capability Domains Layer<br/>D-* organs"]
    LIFE --> DOM
    MM --> DOM
    CONT --> DOM
    FED --> DOM
    LEG --> DOM

    DOM --> MK["Kernel Substrate Layer<br/>Z-Microkernel"]
    MK --> CORE["Constitution & Law Layer<br/>Z-Core + SOUL"]
    CORE --> SPORE["Primal Substrate Layer<br/>Z-Spore"]
```

### 2.4 Ideal (long-term v2)

```mermaid
flowchart TB
    U["Users / External / Cockpit"] --> SURF["surfaces/"]
    SURF --> LIFE["lifeforms/"]
    LIFE --> COORD["systems/coordination/"]
    LIFE --> CONT["systems/continuity/"]
    LIFE --> FED["systems/federation/"]
    COORD --> CAPS["capabilities/"]
    CONT --> CAPS
    FED --> CAPS
    CAPS --> KERNEL["kernel/"]
    KERNEL --> CONST["constitution/"]
```

## 3. Stable formal model

The stable architecture stack remains:

1. **Primal Substrate Layer** — `nucleus/Z-Spore`
2. **Constitution & Law Layer** — `docs/archive/root_cleanup_20260428/SOUL.md`, `nucleus/Z-Core`
3. **Kernel Substrate Layer** — `nucleus/Z-Microkernel`
4. **Capability Domains Layer** — `organs/D-*`
5. **Coordination Layer** — workflow, orchestration, scheduler, control plane
6. **Sovereign Lifeform Layer** — node, hive, assembly, lineage, possession, cockpit
7. **External Surfaces Layer** — `bin/`, CLI, daemon, API, MCP

This stack is now extended by the named phase-2 program:

**Project HIVE-CONTINUUM / 蜂巢连续体计划**

Project HIVE-CONTINUUM does **not** add a new physical root layer.
It adds named semantic seams that must be reviewable and ownable. Their canonical concern-level mapping is maintained in `42-semantic-physical-mapping-matrix.md`, which exists specifically so reviewers can locate owners and truth objects without treating the system as a one-to-one directory remap:

- **Multimodal Surface Mesh**
- **Continuity Plane**
- **Federation & Collective Cognition Plane**
- **Legacy Continuity Subplane**

## 4. Base layer definitions

### 4.1 Primal Substrate Layer
- base membrane
- base event
- primordial substrate
- genome-like foundational primitives

### 4.2 Constitution & Law Layer
- axioms
- intent
- law
- sovereignty rules
- protocol boundaries

### 4.3 Kernel Substrate Layer
- routing
- session
- EventBus
- syscall
- rpc
- transport
- daemon substrate

### 4.4 Capability Domains Layer
- D-Continuity
- D-Execution
- D-Memory
- D-Gateway
- D-Governance
- D-Genesis
- D-Immunity
- D-Monitoring
- D-Economy
- D-Logos
- D-Harvest
- D-KnowledgeIntegration
- D-Excretion
- D-Voice

### 4.5 Coordination Layer
Cross-domain layer for:
- workflow
- conductor
- orchestration
- scheduler
- phase / cycle
- delegation
- control plane

### 4.6 Sovereign Lifeform Layer
Cross-domain layer for:
- HiveNode
- NodeAssembly
- lineage
- sovereignty
- possession
- cockpit
- native / collective runtime modes
- template / queen / hive spawning

### 4.7 External Surfaces Layer
- CLI
- daemon commands
- API
- MCP
- cockpit ingress
- dashboard ingress
- operator-facing surfaces

## 5. HIVE-CONTINUUM seam definitions

### 5.1 Multimodal Surface Mesh
Named seam for:
- voice I/O
- dashboard / cockpit operator view
- MCP-exposed voice actions
- future multimodal ingress unification

Subtype guidance:
- `Perception Surface` — e.g. `D-Voice`
- `Observability Surface` — e.g. dashboard
- `Sovereign Control Surface` — e.g. cockpit / control-plane projection

Primary code surfaces:
- `organs/D-Voice/**`
- `bin/bos_web_dashboard.py`
- `organs/D-Gateway/organs/mcp_tools.py`
- `nucleus/interfaces/cockpit_mode.py`

### 5.2 Continuity Plane
Named seam for:
- cross-device session persistence
- device registry
- session mobility
- context migration
- conflict arbitration for converging state
- session-aware handoff queueing

Primary code surfaces:
- `organs/D-Continuity/organs/session/session_store.py`
- `organs/D-Continuity/organs/session/session_sync.py`
- `organs/D-Continuity/organs/continuity/context_migration.py`
- `organs/D-Continuity/organs/continuity/conflict_resolution.py`
- `organs/D-Continuity/organs/session/voice_session_particle_queue.py`

Compatibility note:
- `organs/D-Execution/organs/session_store.py`
- `organs/D-Execution/organs/session_sync.py`
- `organs/D-Execution/organs/context_migration.py`
- `organs/D-Execution/organs/conflict_resolution.py`
- `organs/D-Execution/organs/voice_session_particle_queue.py`

这些 `D-Execution` continuity-named files 现在是 compatibility facades，不再构成 ownership evidence。

### 5.3 Federation & Collective Cognition Plane
Named seam for:
- family hive membership
- cross-twin sharing / delegation
- deliberation / federated learning / collective inference
- cluster-scope approval-gated governance actions
- collective governance semantics above single node sovereignty

Primary code surfaces:
- `organs/D-Governance/organs/governance/federation/family_hive.py`
- `organs/D-Governance/organs/governance/collaboration/collective_mind.py`
- `organs/D-Governance/organs/voting/approval_router.py`
- `organs/D-Governance/organs/voting/approval_queue.py`
- `organs/D-Governance/organs/uri/uri_registrar.py`
- `organs/D-Genesis/organs/queen_system.py`

### 5.4 Legacy Continuity Subplane
Named seam for:
- memory export
- identity transfer
- archival persistence
- restoration semantics
- policy / audit / blast-radius governance

Primary code surfaces:
- `organs/D-Memory/organs/legacy_keeper.py`
- `organs/D-Memory/organs/uri_registrar.py`

## 6. Contract routing map (condensed)

### 6.1 Phase-1 contracts stay valid

#### Coordination Layer
- `nucleus/interfaces/collective_orchestration.py`
- `nucleus/interfaces/worker_context.py`
- `nucleus/interfaces/external_onboarding.py`
- `organs/D-Governance/organs/execution/workflow_engine.py`
- `organs/D-Execution/organs/agent_orchestrator.py`

#### Sovereign Lifeform Layer
- `nucleus/interfaces/hive_node.py`
- `nucleus/interfaces/node_assembly.py`
- `nucleus/interfaces/node_identity.py`
- `nucleus/interfaces/possession.py`
- `nucleus/interfaces/cockpit_mode.py`
- `organs/D-Genesis/organs/queen_system.py`

### 6.2 Phase-2 contracts become explicit

#### Surface contracts
- `organs/D-Voice/interfaces/base_voice.py`
- `organs/D-Voice/interfaces/voice_io.py`
- `bin/bos_web_dashboard.py`
- `organs/D-Gateway/organs/mcp_tools.py`

#### Continuity contracts
- `SessionState` / `SessionContinuityArtifact` in `organs/D-Continuity/organs/session/session_store.py`
- `DeviceInfo` / `SessionContinuityProjection` in `organs/D-Continuity/organs/session/session_sync.py`
- `MigrationManifest` / `MigrationBundle` / `IntegrityReport` in `organs/D-Continuity/organs/continuity/context_migration.py`
- `ConflictRecord` / `ConflictEntry` / `ResolutionStrategy` in `organs/D-Continuity/organs/continuity/conflict_resolution.py`
- `QueuedSessionParticle` / `VoiceSessionParticleQueue` in `organs/D-Continuity/organs/session/voice_session_particle_queue.py`

#### Federation contracts
- `FamilyHiveNode` / `DelegationChain` in `organs/D-Governance/organs/governance/federation/family_hive.py`
- `DeliberationSession` / `Proposal` / `Vote` / `DeliberationOutcome` in `organs/D-Governance/organs/governance/collaboration/collective_mind.py`

#### Approval contracts
- `DecisionProposalRecord` / `DecisionRecord` in `nucleus/Z-Spore/interfaces/contracts/control_plane_work_items.py`
- `ApprovalRequest` / `Decision` in `organs/D-Governance/organs/voting/approval_router.py`
- `ApprovalItem` in `organs/D-Governance/organs/voting/approval_queue.py`
- operator surfaces in `nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py` and `bin/bos_cli/federation.py`

#### Legacy contracts
- `MemoryExportRecord` / `IdentityTransferPackage` / `EternalArchive` in `organs/D-Memory/organs/legacy_keeper.py`

Detailed ownership and public-surface mapping live in:

- [`41-hive-continuum-contract-map.md`](./41-hive-continuum-contract-map.md)

## 7. Shared seam rules

The following concepts must not splinter into multiple incompatible truths:

- `worker_context`
- `node_identity`
- `collective_orchestration`
- `external_onboarding`
- `session_state`
- `session_continuity_artifact`
- `device_registry`
- `migration_manifest`
- `task_record`
- `approval_proposal_record`
- `approval_decision`
- `family_hive_membership`
- `collective_deliberation`
- `legacy_export_record`

Rule of thumb:

`surface != truth`

Meaning:

- dashboard is not the truth object
- MCP handler is not the truth object
- CLI payload is not the truth object
- approval panel is not the truth object
- truth must live in owned domain contracts or canonical interfaces

## 8. Preserved constraints

### 8.1 Physical runtime dependency law remains mandatory
`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`

### 8.2 No new root runtime domain by default
Coordination, Sovereign Lifeform, and all HIVE-CONTINUUM seams are **architectural overlays / named seams**, not immediate filesystem replatforming.

### 8.3 `bin/` stays a surface
External surfaces must not become the canonical truth for contracts, continuity state, approval state, or lifecycle semantics.

### 8.4 D-Execution continuity facades stay compatibility bridges
Continuity-named modules that still exist under `D-Execution` are compatibility seams for callers and tests, not ownership declarations.

### 8.5 Continuity artifacts require explicit integrity semantics
Checksums, signatures, vector clocks, or equivalent integrity metadata are protocol concerns, not incidental implementation details.

### 8.6 Approval surfaces must converge through explicit proposal / decision records
CLI / HTTP / dashboard approval actions must route through explicit proposal and decision contracts rather than hidden flags or ad-hoc caches.

### 8.7 Federation extends sovereignty; it does not replace it
Family hive / collective cognition semantics must be layered on top of node sovereignty rather than bypassing it.

## 9. Why this model is the current recommendation

This model is recommended because it:

- preserves the current working runtime law
- keeps ADR-020 valid
- explains why recent code is not “random feature growth”
- creates reviewable nouns for voice, dashboard, continuity, federation, approval, and legacy continuity
- keeps `D-Continuity` as the explicit continuity truth owner while preserving `D-Execution` live dispatch truth
- avoids a high-risk physical replatform too early

## 10. See also

- [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md)
- [`./41-hive-continuum-contract-map.md`](./41-hive-continuum-contract-map.md)
- [`../99-internal/05-wip/active/20260327-hive-next-phase-plan.md`](../99-internal/05-wip/active/20260327-hive-next-phase-plan.md)
- [`../99-internal/05-wip/active/release-readiness-checklist.md`](../99-internal/05-wip/active/release-readiness-checklist.md)
- [`../90-internal/governance/adr/ADR-020-coordination-lifeform-layers.md`](../90-internal/governance/adr/ADR-020-coordination-lifeform-layers.md)
