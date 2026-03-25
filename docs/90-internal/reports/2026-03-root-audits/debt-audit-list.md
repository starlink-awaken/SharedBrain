# SharedBrain Grand Cleanup: Debt Audit List

## 1. Mocks & Simulations (Priority: High)
- [ ] **EvolutionForge (D-Genesis)**: `organs/D-Genesis/organs/evolution_forge.py`: Mocked LLM diagnosis in `analyze_and_propose_healing`.
- [ ] **AgentOrchestrator (D-Execution)**: `organs/D-Execution/organs/agent_orchestrator.py`: Simulated @Devil review process and review time.
- [ ] **BOS Swarm**: `nucleus/Z-Microkernel/infrastructure/bos_daemon/swarm.py`: time.sleep(1) simulating execution.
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
