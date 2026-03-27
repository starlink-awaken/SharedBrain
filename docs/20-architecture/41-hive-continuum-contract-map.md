---
Type: ArchitectureSpec
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-27'
Authority: docs/20-architecture/40-vnext-layer-model.md
Layer: L3
Summary: Contract map for Project HIVE-CONTINUUM covering multimodal surfaces, continuity, federation, and legacy continuity.
Tags:
- architecture
- contracts
- continuity
- federation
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

> **AI 指引**: 当需要判断 voice / dashboard / session continuity / family hive / collective mind / legacy export 归谁、哪份文件是 canonical contract、哪个入口只是 surface 时，优先使用本页。
>
> **使用时机**:
> 1. 审查 HIVE-CONTINUUM 相关变更时
> 2. 需要把 public surface 与 truth object 区分开时

# HIVE-CONTINUUM Contract Map

## 1. Named seam matrix

| Seam | Canonical code surfaces | Ownership | Function |
|---|---|---|---|
| **Multimodal Surface Mesh** | `organs/D-Voice/interfaces/base_voice.py`, `organs/D-Voice/interfaces/voice_io.py`, `organs/D-Voice/voice_session_manager.py`, `organs/D-Voice/voice_intent_digestor.py`, `bin/bos_web_dashboard.py`, `organs/D-Gateway/organs/mcp_tools.py`, `nucleus/interfaces/cockpit_mode.py` | `D-Voice` + `D-Gateway` + `bin/` surfaces | voice I/O, operator ingress, cockpit/control projection, read-only live handoff observability |
| **Continuity Plane** | `organs/D-Execution/organs/session_store.py`, `session_sync.py`, `context_migration.py`, `conflict_resolution.py`, `voice_session_particle_queue.py`, `worker_dispatcher.py`, `engine/result_bus.py` | `D-Execution` | session persistence, device mobility, migration, conflict convergence, session-aware handoff, live dispatch bridge, result-event convergence, live cohort projection |
| **Federation & Collective Cognition Plane** | `organs/D-Governance/organs/family_hive.py`, `collective_mind.py`, `organs/D-Genesis/organs/queen_system.py` | `D-Governance` + `D-Genesis` | membership, delegation, deliberation, federated cognition |
| **Legacy Continuity Subplane** | `organs/D-Memory/organs/legacy_keeper.py` | `D-Memory` | export, transfer, archival continuity |

## 2. Canonical truth objects

| Concern | Truth object(s) | File | Notes |
|---|---|---|---|
| Voice config/result | `VoiceConfig`, `VoiceResult` | `organs/D-Voice/interfaces/voice_io.py` | multimodal I/O payload model |
| Voice session state | `SessionState` enum + `VoiceSessionManager` runtime | `organs/D-Voice/voice_session_manager.py` | conversational audio lifecycle |
| Voice session observability snapshot | `get_session_info()` projection via `get_voice_session_snapshot`, `list_voice_session_snapshots` | `organs/D-Voice/voice_session_manager.py` | process-local, weakref-backed read-only mirror for operator surfaces; not canonical truth |
| Session persistence | `SessionState` | `organs/D-Execution/organs/session_store.py` | signed, checksummed continuity object |
| Voice session handoff queue | `QueuedSessionParticle`, `VoiceSessionParticleQueue` | `organs/D-Execution/organs/voice_session_particle_queue.py` | ephemeral dispatch accelerator and payload bridge; not canonical truth |
| Execution task lifecycle | `TaskRecord` | `organs/D-Execution/organs/engine/task_store.py` | canonical dispatch / ack / recovery truth for live handoff execution |
| Device registry | `DeviceInfo` | `organs/D-Execution/organs/session_sync.py` | twin↔device binding truth |
| Migration protocol | `MigrationManifest`, `MigrationBundle`, `IntegrityReport` | `organs/D-Execution/organs/context_migration.py` | mobility / integrity truth |
| Conflict record | `ConflictRecord`, `ConflictEntry`, `ResolutionStrategy` | `organs/D-Execution/organs/conflict_resolution.py` | convergence / arbitration truth |
| Family membership | `FamilyHiveNode` | `organs/D-Governance/organs/family_hive.py` | member identity inside family hive |
| Deliberation | `DeliberationSession`, `Proposal`, `Vote`, `DeliberationOutcome` | `organs/D-Governance/organs/collective_mind.py` | collective decision truth |
| Legacy continuity | `MemoryExportRecord` | `organs/D-Memory/organs/legacy_keeper.py` | export / transfer / archive artifacts |

## 3. Public surfaces and ingress points

### 3.1 Surface mesh ingress

| Surface | File / endpoint | Classification |
|---|---|---|
| Voice perception | `organs/D-Voice/voice_intent_digestor.py` | perception surface |
| Voice speak | `tool_voice_speak` in `organs/D-Gateway/organs/mcp_tools.py` | MCP surface |
| Voice session info | `tool_voice_session_info` in `organs/D-Gateway/organs/mcp_tools.py` | MCP surface |
| Voice intent digest | `tool_voice_intent_digest` in `organs/D-Gateway/organs/mcp_tools.py` | MCP surface |
| Dashboard HTTP/WebSocket | `bin/bos_web_dashboard.py` | operator surface |
| Dashboard voice session observability | `GET /api/voice/sessions` + `state_update.voice_sessions` + inline `Voice Sessions` panel in `bin/bos_web_dashboard.py` | operator surface |
| Cockpit control semantics | `nucleus/interfaces/cockpit_mode.py` | sovereign control surface contract |
| CLI / daemon / API | `bin/` + daemon | external surface |

### 3.2 BOS-URI surfaces

| Capability | BOS-URI / route family | File |
|---|---|---|
| Family hive membership | `bos://hive/members` | `family_hive.py` |
| Cross-twin share | `bos://hive/share` | `family_hive.py` |
| Delegation / revoke | `bos://hive/delegate`, `bos://hive/revoke` | `family_hive.py` |
| Deliberation / federation / insights | `bos://hive/deliberate`, `bos://hive/federate`, `bos://hive/insights` | `collective_mind.py` |
| Memory export / transfer / archive / restore | `bos://memory/export`, `bos://transfer`, `bos://archive`, `bos://restore` | `legacy_keeper.py` |

## 4. Ownership rules

### 4.1 Multimodal Surface Mesh
- `D-Voice` owns voice I/O contracts and runtime voice loop
- `D-Gateway` owns MCP exposure of voice actions
- `bin/` owns operator surface composition
- surface handlers must not become the canonical state store
- dashboard may project process-local voice session observability for operator UX, but that projection remains a read-only mirror of runtime/session state rather than a truth object

### 4.2 Continuity Plane
- `D-Execution` owns session persistence, device sync, migration, conflict resolution
- `D-Execution` also owns session-aware particle handoff queues and worker dispatch acceleration
- continuity state must remain reviewable as explicit typed artifacts
- production continuity must not rely on undocumented process-local truth
- handoff queue is ephemeral and accelerates dispatch; envelope payloads may project continuity/cohort metadata, but DB-backed execution truth still wins on divergence
- voice runtimes may trigger live dispatch only through the queue/dispatcher bridge; worker policy still belongs to `D-Execution`
- live voice handoff must bootstrap a canonical `TaskRecord` inside `D-Execution` before worker transition so dispatch, recovery, and future ack paths share one truth object
- voice/session observability may mirror execution outcome for UX and continuity, but `TaskRecord` remains the canonical execution result owner
- `ResultBus` is an event relay, not a truth store; task-scoped drains may target one completion event without consuming unrelated worker results
- live handoff may auto-subscribe `ResultBus` callbacks using task→worker bindings from dispatch, but callback delivery still converges through `TaskRecord` before surfacing in voice/session observability
- callback-driven completion must release task-scoped `ResultBus` subscriptions after convergence or session reset so operator surfaces do not accumulate stale listeners

### 4.3 Federation & Collective Cognition Plane
- `D-Governance` owns membership / delegation / deliberation semantics
- `D-Genesis` remains assembly / hive-template bridge where needed
- federation cannot bypass sovereignty, consent, or governance scope
- default blast radius is `family`; `cluster` requires explicit federated governance scope
- federation follow-up slices may consume typed continuity artifacts from `D-Execution`, but must not reassign `TaskRecord` or continuity truth ownership

### 4.4 Legacy Continuity Subplane
- `D-Memory` owns export / transfer / archive / restore semantics
- continuity is transferable; credentials are not
- archival continuity must remain governed, auditable, and policy-aware
- default blast radius is `node`; `family` transfer / restore stays policy-gated; `cluster` archive / restore needs separate approval
- legacy follow-up slices reuse continuity artifact discipline from `D-Execution`, but export / restore truth remains in `D-Memory`

## 5. Cross-seam invariants

1. `surface != truth`
2. `ingress != ownership`
3. `continuity != silent fallback`
4. `federation extends sovereignty`
5. `legacy continuity != credential transfer`
6. `multimodal ingress must remain compatible with future swarm control`

## 6. Review questions

For any HIVE-CONTINUUM change, answer:

- Which seam is touched?
- Which truth object is changed?
- Which file is canonical?
- Which public surface exposes it?
- Is the change local-only, node-wide, family-wide, or cluster-wide?
- Does it preserve runtime law and avoid introducing a new root runtime domain?

## 7. See also

- [`40-vnext-layer-model.md`](./40-vnext-layer-model.md)
- [`../90-internal/governance/adr/ADR-021-hive-continuum-extension.md`](../90-internal/governance/adr/ADR-021-hive-continuum-extension.md)
