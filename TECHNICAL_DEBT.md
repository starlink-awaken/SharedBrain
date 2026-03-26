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

## Layer Isolation Violations (P0, 2026-03-26)

> **Severity: CRITICAL** — Violates B-OS layer dependency rules (Z-Spore L0, Z-Microkernel L1, Organs L2)
> **Rule**: L0 may not import nucleus.interfaces; L1 should import via Z-Spore abstractions; L2 must go through Z-Microkernel facades.
> **Action**: DO NOT modify import paths without an architectural refactor plan. Document only.

### Z-Spore (L0) Violations — 1 found

| File | Line | Import | Architecture Violation |
|------|------|--------|------------------------|
| `nucleus/Z-Spore/init/base_membrane.py` | 60 | `from nucleus.interfaces import IOrgan` | L0 (Z-Spore) must not import from nucleus.interfaces — violates layer boundary |

### Z-Microkernel (L1) Violations — 11 found

| File | Line | Import | Architecture Violation |
|------|------|--------|------------------------|
| `nucleus/Z-Microkernel/utilities/output_reshaper.py` | 42 | `from nucleus.interfaces import IOrgan` | L1 (Z-Microkernel) bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/syscall/security_manager.py` | 42 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/orchestrator/lifecycle/health_monitor.py` | 39 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/gateways/uri_router.py` | 38 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/syscall/sovereign_shield.py` | 36 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/infrastructure/config/config_loader.py` | 38 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py` | 39 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/infrastructure/monitoring/system_logger.py` | 40 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/mesh/bus/domain_bus_client.py` | 41 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/infrastructure/monitoring/metrics_collector.py` | 77 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/organs/meta_protocol/worker.py` | 44–46 | `from nucleus.interfaces import AgentCard, ISynapseWorker, MessageEnvelope, Receipt` | L1 bypasses Z-Spore abstractions (multiple imports) |

### Organs (L2) Violations — 2 found

| File | Line | Import | Architecture Violation |
|------|------|--------|------------------------|
| `organs/D-Immunity/organs/immunity_guard.py` | 21 | `from nucleus.interfaces import ISecurity` | L2 (Organ) must not import nucleus directly — must go through Z-Microkernel facade |
| `organs/D-Memory/organs/output_reshaper.py` | 21 | `from nucleus.interfaces import IOrgan` | L2 (Organ) must not import nucleus directly — must go through Z-Microkernel facade |

### Total: 14 violations (1 L0, 11 L1, 2 L2)

### Required Fix Strategy

1. **Phase 1 (Immediate)**: Add `# TODO(ARCH): Layer isolation violation — see TECHNICAL_DEBT.md LAYER-2026-03-26` comment to each violating file at import line
2. **Phase 2 (Short-term)**: Create Z-Microkernel facade modules that re-export nucleus.interfaces types, update L1 imports to use facades
3. **Phase 3 (Long-term)**: Introduce formal layer boundary enforcement (e.g., `import-linter` tool in CI)
4. **L0 special case**: `base_membrane.py` needs architectural review — Z-Spore should define its own types or use a shared contracts package

---

## 4. Future Evolution & Stability (Post-TRK-026)

| ID | Component | Description | Strategy |
|---|---|---|---|
| TODO-004 | HotLoader | Instance Patching & State Migration during reload | Implement 'Shadow Execution' and state transfer buffers. |
| TODO-005 | Swarm-Sync | Sovereign Gene Exchange (P2P Gene Broadcast) | Integrate HotLoader with P2P Swarm to broadcast distilled archetypes across nodes. |
