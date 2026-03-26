# SharedBrain B-OS: Technical Debt Registry (Historical Reference)

> Historical reference only. The active source of truth for debt status is
> `docs/25-implementation/milestones/tech-debt-tracker.md`.
> Use this file for legacy remediation context and dated cleanup notes, not for
> current open-item status.

This document preserves previously identified technical debt, mocks, and structural TODOs that were tracked during earlier cleanup phases.

## 1. Mocks & Simulations (Historical Snapshot)

| ID | Component | Description | Strategy | Priority | Status |
|----|-----------|-------------|----------|----------|--------|
| DEBT-001 | AgentOrchestrator | `@Devil` review persona uses LLM but needs better conflict resolution logic. | Improve Prompt and integrate with D-Logos. | Medium | [x] (Resolved: LLM → DeterministicConflictResolver fallback chain + composite scoring) |
| DEBT-002 | BOS Swarm | Passive worker uses `time.sleep` for work simulation. | Integrate with real executor and EU metabolic tax. | Low | [x] Resolved: replaced sleep simulation with `_execute_swarm_task` real executor dispatch + wall-clock metabolic tax |
| DEBT-003 | PeerDiscovery | `ping` uses DHT RPC but relies on `asyncio.run` (sync bridge). | Migrate entire discovery to full async. | Low | [x] (Resolved: `ping` is now `async def`; `ping_sync` uses `run_sync` bridge) |
- [x] **Task Database Divergence**: `AgentOrchestrator` writes to legacy `visions`/`tasks` tables while `LocalWorker` polls from `task_records` table. (Resolved in TRK-026: Hard Cutover to TaskStore)
- [x] **CLI Bootstrap**: `runpy.run_module` triggers RuntimeWarning due to duplicate module presence in `sys.modules`. (Resolved in TRK-027: Switched to direct import)
- [x] **Daemon CLI**: `bos daemon status` displays `Uptime: Nones` when JSON payload contains `null`. (Resolved in TRK-027: Implemented psutil fallback and duration formatting)

## 2. Structural TODOs

| ID | Component | Description | Priority | Status |
|----|-----------|-------------|----------|--------|
| TODO-001 | AutoFixEngine | Missing direct integration with Quality Probe for batch fixes. | Medium | [x] (Resolved via AutoHealer v2.1) |
| TODO-002 | AlignmentEngine | Configurable fail-open/fail-closed via SOUL not implemented. | Medium | [x] (Resolved in Omega: FaultTolerancePolicy + SOUL integration) |
| TODO-003 | ExecutionScheduler | Future archive integration for vision results. | Low | [x] Resolved (v5.5.0 — sandbox copytree archive) |

## 3. Implementation Inconsistencies

- **LLM Provider Redundancy**: Duplicate implementations in `nucleus` and `organs/D-Execution`. (Unified completely in TRK-019).
- **Import Topology**: Active `bin/` entrypoints now route direct-mode path setup through local `bootstrap.py` helpers; remaining `sys.path` mutation is centralized there.

## 4. Remediation Log

### 2026-03-14 (Grand Cleanup Phase 2)
- ✅ Implemented real `OllamaProvider` in `D-Execution`.
- ✅ Replaced mocked ROI scoring in `EvolutionForge` with LLM evaluation.
- ✅ Replaced mocked `SYNC_FACTS` in `DHTNode` with real `D-Memory` writes.
- ✅ Improved `SelfHealer` path resolution heuristic.
- ✅ Replaced simulated `@Devil` review with real LLM analysis.
- ✅ Replaced simulated `ping` with DHT RPC check.

### 2026-03-14 (Geek Audit Phase 3)
- [x] **CLI Fragmentation**: Current system has `bin/bos_cli.py` (simple) and `bin/bos_cli/main.py` (advanced). Need to unify into a single high-performance `bos` entrypoint. (Resolved in TRK-018)
- [x] **Registry Cold Start**: Daemon startup fails if registries (Synapse, etc.) are unavailable. (Resolved in TRK-022 via Standalone Mode and Fail-soft Discovery)
- [x] **P2P Query Congestion**: Concurrent `query_facts` lacks rate-limiting across the swarm. (Resolved in TRK-021 via Token Bucket & Circuit Breaker)

### 2026-03-14 (Omni-Debt Audit Phase 2)
- [x] **Import Hygiene (Critical)**: Legacy active `sys.path.insert` points in `bin/` tools were converted to local `bootstrap.py` helpers and are now guarded by unit tests.

### 2026-03-17 (Cognitive Sync Phase)
- ✅ Centralized direct-run `bin/` path setup in local `bootstrap.py` helpers.
- ✅ Added regression coverage to keep active `sys.path` mutation limited to shared bootstrap helpers.
- [x] **Docstring Coverage**: 45% of L3 method documentation gap (Resolved in TRK-020).
- [x] **AGENTS.md Divergence**: `D-Gateway` and `D-Memory` documentation synchronization (Resolved in TRK-020).
- [x] **LLM Logic Bloat**: Duplicate provider abstractions between kernel and execution domains. (Resolved in TRK-019)

### 2026-03-21 (Omni-Sovereign Singularity — v7.0.0)
- ✅ All DEBT-001 through DEBT-004 and TODO-001 through TODO-003 remain resolved
- ✅ Mock/Stub Audit (2026-03-21): 27 items found across P0–P3 severity levels, ALL resolved
  - P0 (6 items): Random rewards → real computation, fake telemetry → psutil, StubProvider error signals
  - P1 (9 items): LLM retry fallback, URI registrar proper errors, intent decomposition expansion
  - P2/P3 (12 items): Logging improvements, config merge, environment variable support
- ⚠️ Only remaining minor item: `test_bos_cli_has_daemon_command` pre-existing test assertion (non-blocking)

## 4. Future Evolution & Stability (Post-TRK-026)

| ID | Component | Description | Strategy |
|---|---|---|---|
| TODO-004 | HotLoader | Instance Patching & State Migration during reload | Implement 'Shadow Execution' and state transfer buffers. |
| TODO-005 | Swarm-Sync | Sovereign Gene Exchange (P2P Gene Broadcast) | Integrate HotLoader with P2P Swarm to broadcast distilled archetypes across nodes. |
