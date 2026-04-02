---
Type: LeafNavigator
Status: ACTIVE
Version: 1.1.0
Owner: '@Prime'
Updated: '2026-03-31'
Authority: docs/20-architecture/40-vnext-layer-model.md
Layer: L3
Domain: docs
Summary: Contract map for Project HIVE-CONTINUUM covering multimodal surfaces, continuity, federation, approval, and legacy continuity.
Tags:
- architecture
- contracts
- continuity
- federation
- approval
- multimodal
- legacy
---

## 0. 形式化摘要 ≝

```logic
Map(HIVE_CONTINUUM) :
    Define(Goal)    : 让 wave-2 seams 可定位、可评审、可归属
    Define(Seams)   : {MultimodalSurfaceMesh, ContinuityPlane, FederationPlane, LegacyContinuitySubplane}
□ (Contract_Map_Useful ↔ Reviewers_can_locate_truth_owners_without_confusing_surfaces_for_state)
Constraint: "[!!] These seams extend ADR-020; they do not repeal the runtime dependency law"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当需要判断 voice / dashboard / session continuity / family hive / collective mind / approval journey / legacy export 归谁、哪份文件是 canonical contract、哪个入口只是 surface 时，优先使用本页。
>
> **使用时机**:
> 1. 审查 HIVE-CONTINUUM 相关变更时
> 2. 需要把 public surface 与 truth object 区分开时

# HIVE-CONTINUUM Contract Map

## 🗺️ 位置与职责

本文件是 SharedBrain current-state packet 的 contract routing 页，负责冻结 HIVE-CONTINUUM 相关 seams 的 truth objects、route families、blast radius、approval journey 与 owner-domain boundary，避免把 operator surface 误写成 canonical truth。

## 📁 路由表

- layer model：`/Volumes/Workspace/SharedBrain/docs/20-architecture/40-vnext-layer-model.md`
- mapping registry：`/Volumes/Workspace/SharedBrain/docs/20-architecture/42-semantic-physical-mapping-matrix.md`
- 架构总入口：`/Volumes/Workspace/SharedBrain/docs/20-architecture/README.md`
- active glossary：`/Volumes/Workspace/SharedBrain/docs/99-internal/05-wip/active/glossary.md`
- active next-phase plan：`/Volumes/Workspace/SharedBrain/docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- active release gate：`/Volumes/Workspace/SharedBrain/docs/99-internal/05-wip/active/release-readiness-checklist.md`

## ✍️ 操作规范

- 当任务需要判断“哪个 surface 是入口、哪个对象才是真相”时，优先引用本页。
- 当任务需要 concern 级 owner / truth / surface / verification 收敛时，引用 `42-semantic-physical-mapping-matrix.md`，不要把本页扩张成全局 registry。
- 若新增 approval route、legacy BOS-URI 或 continuity truth object，必须先同步本页，再更新 active docs。
- 不要把 compatibility facade、dashboard projection 或 CLI payload 写成 ownership evidence。

## 🔗 依赖关系

- 依赖 `docs/20-architecture/40-vnext-layer-model.md`
- 依赖 `docs/20-architecture/42-semantic-physical-mapping-matrix.md`
- 依赖 `docs/99-internal/05-wip/active/glossary.md`
- 依赖 `docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- 依赖 `docs/99-internal/05-wip/active/release-readiness-checklist.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/41-hive-continuum-contract-map.md
```

## 📚 文档位置

- 当前 contract map：本文件
- layer model：`docs/20-architecture/40-vnext-layer-model.md`
- mapping registry：`docs/20-architecture/42-semantic-physical-mapping-matrix.md`
- active glossary：`docs/99-internal/05-wip/active/glossary.md`
- active next-phase plan：`docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- active release gate：`docs/99-internal/05-wip/active/release-readiness-checklist.md`

## 🔄 如何更新本文件

- 新增 seam truth object、route family、blast radius 规则时同步更新。
- 若 owner domain 或 approval journey 发生变化，必须同步更新 `40-vnext-layer-model.md`、`42-semantic-physical-mapping-matrix.md` 和 active docs。
- 修改后运行 `context_compiler --validate` 确认导航结构仍有效。

## 1. Named seam matrix

| Seam | Canonical code surfaces | Ownership | Function |
|---|---|---|---|
| **Multimodal Surface Mesh** | `organs/D-Voice/interfaces/base_voice.py`, `organs/D-Voice/interfaces/voice_io.py`, `organs/D-Voice/voice_session_manager.py`, `organs/D-Voice/voice_intent_digestor.py`, `bin/bos_web_dashboard.py`, `organs/D-Gateway/organs/mcp_tools.py`, `nucleus/interfaces/cockpit_mode.py` | `D-Voice` + `D-Gateway` + `bin/` surfaces | voice I/O, operator ingress, cockpit/control projection, read-only live handoff observability |
| **Continuity Plane** | `organs/D-Continuity/organs/session/session_store.py`, `organs/D-Continuity/organs/session/session_sync.py`, `organs/D-Continuity/organs/continuity/context_migration.py`, `organs/D-Continuity/organs/continuity/conflict_resolution.py`, `organs/D-Continuity/organs/session/voice_session_particle_queue.py` | `D-Continuity` | session persistence, device mobility, migration, conflict convergence, session-aware handoff queue |
| **Federation & Collective Cognition Plane** | `organs/D-Governance/organs/governance/federation/family_hive.py`, `organs/D-Governance/organs/governance/collaboration/collective_mind.py`, `organs/D-Governance/organs/voting/approval_router.py`, `organs/D-Governance/organs/voting/approval_queue.py`, `organs/D-Governance/organs/uri/uri_registrar.py`, `organs/D-Genesis/organs/queen_system.py` | `D-Governance` + `D-Genesis` bootstrap bridge | membership, delegation, deliberation, federated cognition, approval-gated cluster actions |
| **Legacy Continuity Subplane** | `organs/D-Memory/organs/legacy_keeper.py`, `organs/D-Memory/organs/uri_registrar.py` | `D-Memory` | export, transfer, archival continuity, restore, policy / audit |

## 2. Canonical truth objects

| Concern | Truth object(s) | File | Notes |
|---|---|---|---|
| Voice config/result | `VoiceConfig`, `VoiceResult` | `organs/D-Voice/interfaces/voice_io.py` | multimodal I/O payload model |
| Voice session state | `SessionState` enum + `VoiceSessionManager` runtime | `organs/D-Voice/voice_session_manager.py` | conversational audio lifecycle |
| Voice session observability snapshot | `get_session_info()` projection via `get_voice_session_snapshot`, `list_voice_session_snapshots` | `organs/D-Voice/voice_session_manager.py` | process-local, weakref-backed read-only mirror for operator surfaces; not canonical truth |
| Session persistence | `SessionState`, `SessionContinuityArtifact` | `organs/D-Continuity/organs/session/session_store.py` | signed, checksummed continuity truth |
| Voice session handoff queue | `QueuedSessionParticle`, `VoiceSessionParticleQueue` | `organs/D-Continuity/organs/session/voice_session_particle_queue.py` | ephemeral accelerator and payload bridge; not canonical truth |
| Device registry / continuity projection | `DeviceInfo`, `SessionContinuityProjection` | `organs/D-Continuity/organs/session/session_sync.py` | twin↔device binding plus explicit continuity projection |
| Migration protocol | `MigrationManifest`, `MigrationBundle`, `IntegrityReport` | `organs/D-Continuity/organs/continuity/context_migration.py` | mobility / integrity truth |
| Conflict record | `ConflictRecord`, `ConflictEntry`, `ResolutionStrategy` | `organs/D-Continuity/organs/continuity/conflict_resolution.py` | convergence / arbitration truth |
| Live handoff execution lifecycle | `TaskRecord` | `organs/D-Execution/organs/engine/task_store.py` | adjacent execution truth for dispatch / ack / recovery; not the continuity owner |
| Family membership | `FamilyHiveNode` | `organs/D-Governance/organs/governance/federation/family_hive.py` | member identity inside family hive |
| Delegation | `DelegationChain` | `organs/D-Governance/organs/governance/federation/family_hive.py` | consent-scoped delegation truth |
| Deliberation | `DeliberationSession`, `Proposal`, `Vote`, `DeliberationOutcome` | `organs/D-Governance/organs/governance/collaboration/collective_mind.py` | collective decision truth |
| Control-plane proposal / decision records | `DecisionProposalRecord`, `DecisionRecord` | `nucleus/Z-Spore/interfaces/contracts/control_plane_work_items.py` | daemon gate proposal truth for approval-required operations |
| Governance approval routing | `ApprovalRequest`, `Decision` | `organs/D-Governance/organs/voting/approval_router.py` | routed approval lifecycle truth inside `D-Governance`; ingress surfaces project into it |
| User-facing approval queue | `ApprovalItem` | `organs/D-Governance/organs/voting/approval_queue.py` | human review queue projection; not a second truth store |
| Legacy continuity artifacts | `MemoryExportRecord`, `IdentityTransferPackage`, `EternalArchive` | `organs/D-Memory/organs/legacy_keeper.py` | export / transfer / archive / restore artifacts |

## 3. Public surfaces and ingress points

### 3.1 Surface mesh ingress

| Surface | File / endpoint | Classification |
|---|---|---|
| Voice perception | `organs/D-Voice/voice_intent_digestor.py` | perception surface |
| Voice speak | `tool_voice_speak` in `organs/D-Gateway/organs/mcp_tools.py` | MCP surface |
| Voice session info | `tool_voice_session_info` in `organs/D-Gateway/organs/mcp_tools.py` | MCP surface |
| Voice intent digest | `tool_voice_intent_digest` in `organs/D-Gateway/organs/mcp_tools.py` | MCP surface |
| Dashboard HTTP/WebSocket | `bin/bos_web_dashboard.py` | operator surface |
| Cockpit control semantics | `nucleus/interfaces/cockpit_mode.py` | sovereign control surface contract |
| CLI / daemon / API | `bin/` + daemon | external surface |

### 3.2 BOS-URI surfaces

| Capability | BOS-URI / route family | Route owner |
|---|---|---|
| Family hive membership / sharing / delegation | `bos://hive/members`, `bos://hive/share`, `bos://hive/delegate`, `bos://hive/revoke` | `organs/D-Governance/organs/uri/uri_registrar.py` |
| Deliberation / federation / insights | `bos://hive/deliberate`, `bos://hive/federate`, `bos://hive/insights` | `organs/D-Governance/organs/uri/uri_registrar.py` |
| Governance approval queue | `bos://governance/approval/request`, `bos://governance/approval/approve`, `bos://governance/approval/reject`, `bos://governance/approval/pending`, `bos://governance/approval/history`, `bos://governance/approval/stats` | `organs/D-Governance/organs/uri/uri_registrar.py` |
| Memory export / transfer / archive / restore | `bos://memory/export`, `bos://memory/transfer`, `bos://memory/archive`, `bos://memory/restore` | `organs/D-Memory/organs/uri_registrar.py` |

### 3.3 Operator approval surfaces

| Surface | Endpoint / command | Classification |
|---|---|---|
| Pending approvals list | `GET /approval/pending` | daemon read surface |
| Pending approval detail | `GET /approval/pending/{proposal_id}` | daemon read surface |
| Approval submit | `POST /approval/submit` | daemon write surface |
| Governance approval ingress router | `organs/D-Governance/organs/governance/routes/approval.py` | ingress surface (`surface != truth`) |
| Approval proposal list (CLI namespace retained under `federation`) | `bos federation approval-pending` | CLI read surface |
| Approval proposal detail (CLI namespace retained under `federation`) | `bos federation approval-show <proposal_id>` | CLI read surface |
| Approval proposal submit (CLI namespace retained under `federation`) | `bos federation approval-submit <proposal_id> --approver <name> --reason <text> [--decision approve|deny]` | CLI write surface |

## 4. Ownership rules

### 4.1 Multimodal Surface Mesh
- `D-Voice` owns voice I/O contracts and runtime voice loop
- `D-Gateway` owns MCP exposure of voice actions
- `bin/` owns operator surface composition
- surface handlers must not become the canonical state store
- dashboard may project process-local voice session observability for operator UX, but that projection remains a read-only mirror of runtime/session state rather than a truth object

### 4.2 Continuity Plane
- `D-Continuity` owns session persistence, device sync, migration, conflict resolution, and explicit continuity artifacts
- `D-Execution` owns live task dispatch truth (`TaskRecord`) for handoff execution, but its continuity-named modules are compatibility facades only
- continuity state must remain reviewable as explicit typed artifacts
- production continuity must not rely on undocumented process-local truth
- handoff queue is ephemeral and accelerates dispatch; envelope payloads may project continuity metadata, but canonical continuity truth still lives in `D-Continuity`
- voice runtimes may trigger live dispatch through the queue bridge, but worker policy and task lifecycle still belong to `D-Execution`

### 4.3 Federation & Collective Cognition Plane
- `D-Governance` owns membership / delegation / deliberation / federated learning / emergent insight semantics
- `D-Genesis` remains assembly / hive-template bootstrap bridge where needed
- federation cannot bypass sovereignty, consent, or governance scope
- default blast radius is `family`; `cluster` requires explicit federated governance scope plus approval evidence on the operator path
- federation follow-up slices may consume typed continuity artifacts from `D-Continuity`, but must not reassign continuity truth ownership

### 4.4 Legacy Continuity Subplane
- `D-Memory` owns export / transfer / archive / restore semantics and the policy gates around them
- continuity is transferable; credentials are not
- archival continuity must remain governed, auditable, and policy-aware
- default blast radius is `node`; `family` transfer / restore stays policy-gated; `cluster` export / transfer / archive / restore must surface `approval_required` and replay with an operator-visible `approval_receipt`
- legacy follow-up slices reuse typed continuity discipline from `D-Continuity`, but export / restore truth remains in `D-Memory`

### 4.5 Approval control-plane journey
- `nucleus/Z-Microkernel` may surface `approval_required` and mint `DecisionProposalRecord` for operator-visible gates
- `D-Governance` owns the routed approval lifecycle in `organs/D-Governance/organs/voting/approval_router.py` and user-facing queue semantics in `organs/D-Governance/organs/voting/approval_queue.py`
- `organs/D-Governance/organs/governance/routes/approval.py` is an ingress surface only (`surface != truth`); approval routing truth stays in `organs/D-Governance/organs/voting/approval_router.py`, and the route file must not become a second truth store
- CLI / HTTP / dashboard surfaces are operator ingress and read models, not approval truth stores
- current CLI approval commands remain namespaced under `bos federation approval-*` for operator compatibility, but the surfaces project generic approval proposals spanning federation and legacy continuity
- live split for the current approval journey is explicit:
  - truth owner: `organs/D-Governance/organs/voting/approval_router.py`
  - runtime replay owner: `nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py`
  - ingress surfaces: `organs/D-Governance/organs/governance/routes/hive.py`, `organs/D-Governance/organs/governance/routes/approval.py`, `organs/D-Memory/organs/uri_registrar.py`, daemon `/approval/*`, CLI approval commands
- cluster-scope federation or legacy actions must flow through explicit proposal / decision records rather than hidden booleans or implicit cache state

## 5. Cross-seam invariants

1. `surface != truth`
2. `ingress != ownership`
3. `continuity != silent fallback`
4. `federation extends sovereignty`
5. `legacy continuity != credential transfer`
6. `approval surface != approval truth`
7. `multimodal ingress must remain compatible with future swarm control`

## 6. Review questions

For any HIVE-CONTINUUM change, answer:

- Which seam is touched?
- Which truth object is changed?
- Which file is canonical?
- Which public surface exposes it?
- Is the change local-only, node-wide, family-wide, or cluster-wide?
- If blast radius reaches `cluster`, which proposal / decision record proves approval?
- Does it preserve runtime law and avoid introducing a new root runtime domain?

## 7. See also

- [`40-vnext-layer-model.md`](./40-vnext-layer-model.md)
- [`../99-internal/05-wip/active/glossary.md`](../99-internal/05-wip/active/glossary.md)
- [`../99-internal/05-wip/active/20260327-hive-next-phase-plan.md`](../99-internal/05-wip/active/20260327-hive-next-phase-plan.md)
- [`../99-internal/05-wip/active/release-readiness-checklist.md`](../99-internal/05-wip/active/release-readiness-checklist.md)
