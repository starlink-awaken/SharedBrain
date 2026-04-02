# Implementation Plan: Epoch Zeta+3: Multi-Domain Refactor (TRK-034-EVO)

## Phase 1: Foundation - Dependency Decoupling (D_KI)
- [~] Task: Extract all concrete service instantiations from `D_KnowledgeIntegration/core/interfaces.py`.
- [ ] Task: Implement `OrganServiceRegistry` in `nucleus/Z_Microkernel/infrastructure/organ_service_registry.py`.
- [ ] Task: TDD - Verify that all services can be resolved via the registry without circular imports.
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Decoupling' (Protocol in workflow.md)

## Phase 2: Core - Hardened Sandbox [checkpoint: 41f9df5] (D_Execution)
- [x] Task: Implement `IsolatedProcessRunner` (feb4bde) in `organs/D_Execution/organs/isolated_process_runner.py`.
    - [ ] Use `ProcessPoolExecutor` for Sub-Agent isolation.
    - [ ] Implement serialization for `VisionParticle` and Context data.
- [x] Task: Update `SubAgentRunner` (feb4bde) to use the new isolated executor.
- [x] Task: TDD - Verify that Sub-Agents (feb4bde) run in a different PID than the Microkernel.
- [x] Task: Conductor - User Manual Verification .Phase 2 (41f9df5): Sandbox' (Protocol in workflow.md)

## Phase 3: Swarm - Identity & Trust [checkpoint: f38f311] (D_Gateway)
- [x] Task: Implement `ReputationLedger` (8046012) in `organs/D_Gateway/organs/reputation_ledger.py`.
- [x] Task: Define `SwarmHandshake` (8046012) protocol using existing public-key infrastructure.
- [x] Task: TDD - Verify node-to-node (8046012) reputation updates upon successful task completion.
- [x] Task: Conductor - User Manual Verification .Phase 3 (f38f311): Swarm' (Protocol in workflow.md)

## Phase 4: Final Canonicalization
- [~] Task: Batch update all `from organs.D-X` imports to `from organs.D_X`.
- [ ] Task: Remove hyphenated symlinks and verify `sys.path` consistency.
- [ ] Task: Final Regression: Run end-to-end `SporeDistiller` -> `HotLoader` cycle in the new architecture.
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Cleanup' (Protocol in workflow.md)
