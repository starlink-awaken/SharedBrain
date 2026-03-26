# SharedBrain Grand Cleanup: Debt Audit List

## 1. Mocks & Simulations (Priority: High)
- [ ] **EvolutionForge (D-Genesis)**: `organs/D-Genesis/organs/evolution_forge.py`: Mocked LLM diagnosis in `analyze_and_propose_healing`.
- [ ] **AgentOrchestrator (D-Execution)**: `organs/D-Execution/organs/agent_orchestrator.py`: Simulated @Devil review process and review time.
- [x] **BOS Swarm**: `nucleus/Z-Microkernel/infrastructure/bos_daemon/swarm.py`: former `time.sleep(1)` execution simulation removed; `_execute_swarm_task()` now dispatches through `RoleExecutionEngine` when available and falls back without artificial sleep (`tests/unit/nucleus/bos_daemon/test_swarm_bootstrap.py`).
- [ ] **Metabolic Monitor**: `nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py`: Simulated resource usage.
- [ ] **Peer Discovery**: `organs/D-Gateway/organs/discovery/peer_discovery.py`: Simulated ping.

## 2. Structural TODOs (Priority: Medium)
- [ ] **AutoFixEngine (D-Logos)**: `organs/D-Logos/organs/auto_fix_engine.py`: Integrate Quality Probe scanning.
- [ ] **AlignmentEngine (D-Logos)**: `organs/D-Logos/organs/alignment_engine.py`: Configurable fail-open/fail-closed via SOUL.
- [ ] **Execution Scheduler**: `nucleus/Z-Spore/archetypes/organs/execution_scheduler.py`: Future archive integration.

## 3. Review of Recent Tracks
- [ ] **Global Stability Cleanup**: Check if any `sys.path` hacks remain or if stub generation is complete.
- [ ] **Omni-Evolution**: Check if CRDT and P2P synchronization is fully operational and not just "triggered".

## 4. Documentation & Metadata
- [ ] **Type Stubs**: Regenerate all `.pyi` files.
- [ ] **NKS crystallization**: Force write recent architecture facts to NKS.

## 5. Remaining TODOs After Sovereignty Cleanup (2026-03-26)
- [ ] **Memory Sovereignty Phase 2**: remaining service-facing readers still need `MemorySovereigntyContext` or equivalent sovereign view projection; next concrete targets are `organs/D-Memory/organs/services/context_sandbox.py` and `organs/D-Memory/organs/services/memory_sifter.py`.
- [ ] **Import Topology Debt**: `docs/25-implementation/milestones/tech-debt-tracker.md` items `TD-021` / `TD-023` remain partial and still block full-repo static-analysis confidence.
- [ ] **Collection Purity Debt**: `docs/25-implementation/milestones/tech-debt-tracker.md` item `TD-024` remains open; test collection still has background-side-effect and environment impurity risk.
