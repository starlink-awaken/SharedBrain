# SharedBrain B-OS: Technical Debt Registry

This document tracks identified technical debt, mocks, and structural TODOs that require remediation.

## 1. Mocks & Simulations (In Progress)

| ID | Component | Description | Strategy | Priority | Status |
|----|-----------|-------------|----------|----------|--------|
| DEBT-001 | AgentOrchestrator | `@Devil` review persona uses LLM but needs better conflict resolution logic. | Improve Prompt and integrate with D-Logos. | Medium | [x] (Resolved: LLM → DeterministicConflictResolver fallback chain + composite scoring) |
| DEBT-002 | BOS Swarm | Passive worker uses `time.sleep` for work simulation. | Integrate with real executor and EU metabolic tax. | Low | [x] Resolved: replaced sleep simulation with `_execute_swarm_task` real executor dispatch + wall-clock metabolic tax |
| DEBT-003 | PeerDiscovery | `ping` uses DHT RPC but relies on `asyncio.run` (sync bridge). | Migrate entire discovery to full async. | Low | [x] (Resolved: `ping` is now `async def`; `ping_sync` uses `run_sync` bridge) |
| DEBT-005 | AgentOrchestrator | `bos task submit` writes to legacy `visions`/`tasks` tables while `LocalWorker` polls from `task_records` table, causing tasks to hang in Queued state. | Align `AgentOrchestrator` to use the new `TaskStore` paradigm. | Critical | [ ] |
| DEBT-006 | CLI Bootstrap | `runpy.run_module` triggers RuntimeWarning due to duplicate module presence in `sys.modules`. | Adjust `bin/bos` to avoid `run_module` when module is already loaded, or use `run_path`. | Low | [ ] |
| DEBT-007 | Daemon CLI | `bos daemon status` displays `Uptime: Nones` when JSON payload contains `null`. | Add explicit `None` handling in `daemon_cmd.py`. | Low | [ ] |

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
