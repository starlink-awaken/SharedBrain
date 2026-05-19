---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Epoch Zeta+3: Multi-Domain Refactor (TRK-034-EVO)

## Phase 1: Foundation - Dependency Decoupling (D_KI)
- [x] Task: Extract all concrete (db643f7) service instantiations from `D_KnowledgeIntegration/core/interfaces.py`.
- [x] Task: Implement `OrganServiceRegistry` (db643f7) in `nucleus/Z_Microkernel/infrastructure/organ_service_registry.py`.
- [x] Task: TDD - Verify that all services (db643f7) can be resolved via the registry without circular imports.
- [x] Task: Conductor - User Manual Verification .Phase 1: Decoupling' (Protocol in workflow.md)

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
- [x] Task: Batch update all (Completed during sync) `from organs.D_X` imports to `from organs.D_X`.
- [x] Task: Remove hyphenated symlinks (Restored for test compatibility) and verify `sys.path` consistency.
- [x] Task: Final Regression (21 core tests pass): Run end-to-end `SporeDistiller` -> `HotLoader` cycle in the new architecture.
- [x] Task: Conductor - User Manual Verification .Phase 4: Cleanup' (Protocol in workflow.md)
