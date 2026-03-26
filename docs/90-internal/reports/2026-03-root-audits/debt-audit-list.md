# SharedBrain Grand Cleanup: Debt Audit List

> Reconciliation note: this audit list is a point-in-time audit artifact. The
> active source of truth is `docs/25-implementation/milestones/tech-debt-tracker.md`.
> Where this file and the tracker diverge, the tracker wins; stale entries below
> are explicitly annotated instead of silently removed.

## 1. Mocks & Simulations (Priority: High)
- [x] **EvolutionForge (D-Genesis)**: `organs/D-Genesis/organs/evolution_forge.py`: historical audit item; resolved in legacy cleanup notes (`TECHNICAL_DEBT.md`, 2026-03-14 Grand Cleanup Phase 2: mocked ROI scoring replaced with LLM evaluation).
- [x] **AgentOrchestrator (D-Execution)**: `organs/D-Execution/organs/agent_orchestrator.py`: historical audit item; resolved in legacy cleanup notes (`TECHNICAL_DEBT.md`, 2026-03-14 Grand Cleanup Phase 2: simulated `@Devil` review replaced with real LLM analysis).
- [x] **BOS Swarm**: `nucleus/Z-Microkernel/infrastructure/bos_daemon/swarm.py`: former `time.sleep(1)` execution simulation removed; `_execute_swarm_task()` now dispatches through `RoleExecutionEngine` when available and falls back without artificial sleep (`tests/unit/nucleus/bos_daemon/test_swarm_bootstrap.py`).
- [x] **Metabolic Monitor**: `nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py`: historical audit item; legacy registry records fake telemetry/resource simulation as resolved in the 2026-03-21 mock/stub audit, and this is not carried as an active SSOT debt item.
- [x] **Peer Discovery**: `organs/D-Gateway/organs/discovery/peer_discovery.py`: historical audit item; resolved in legacy cleanup notes (`TECHNICAL_DEBT.md`, 2026-03-14 Grand Cleanup Phase 2: simulated ping replaced with DHT RPC check).

## 2. Structural TODOs (Priority: Medium)
- [x] **AutoFixEngine (D-Logos)**: `organs/D-Logos/organs/auto_fix_engine.py`: historical audit item; resolved in legacy registry as `TODO-001` (AutoHealer v2.1).
- [x] **AlignmentEngine (D-Logos)**: `organs/D-Logos/organs/alignment_engine.py`: historical audit item; resolved in legacy registry as `TODO-002` (FaultTolerancePolicy + SOUL integration).
- [x] **Execution Scheduler**: `nucleus/Z-Spore/archetypes/organs/execution_scheduler.py`: historical audit item; resolved in legacy registry as `TODO-003` (v5.5.0 sandbox copytree archive).

## 3. Review of Recent Tracks
- [ ] **Global Stability Cleanup**: narrowed to active SSOT carry-forward only — see `TD-021` (import topology, PARTIAL), `TD-023` (package topology/static analysis, PARTIAL), and `TD-024` (test collection purity, OPEN) in the tracker.
- [ ] **Omni-Evolution**: not currently tracked as an active technical-debt item in the SSOT; treat as a broader architecture/program validation question unless reopened in the tracker.

## 4. Documentation & Metadata
- [ ] **Type Stubs**: not a standalone active debt item in the SSOT; only reopen if it maps to `TD-002`, `TD-021`, `TD-023`, or `TD-024`.
- [ ] **NKS crystallization**: documentation/process follow-up, not currently tracked as active technical debt in the SSOT.

## 5. Remaining TODOs After Sovereignty Cleanup (2026-03-26)
- [ ] **Memory Sovereignty Phase 2**: remaining service-facing readers still need `MemorySovereigntyContext` or equivalent sovereign view projection; next concrete targets are `organs/D-Memory/organs/services/context_sandbox.py` and `organs/D-Memory/organs/services/memory_sifter.py`.
- [ ] **Import Topology Debt**: `docs/25-implementation/milestones/tech-debt-tracker.md` items `TD-021` / `TD-023` remain partial and still block full-repo static-analysis confidence.
- [ ] **Collection Purity Debt**: `docs/25-implementation/milestones/tech-debt-tracker.md` item `TD-024` remains open; test collection still has background-side-effect and environment impurity risk.
