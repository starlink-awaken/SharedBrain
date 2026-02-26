# Implementation Plan - RFC-032: Global Coherence & Evolution Solidification

## Phase 1: Reality Repair (Phase A)
- [ ] Task: Re-initialize `l0_audit.db` with robust Schema (including `violations` and `ledger` tables).
- [ ] Task: Update `10-support/03-bridge/brain.ts` to strictly require ZK-PoA fingerprinting.
- [ ] Task: Verify identity hardening via `./brain whoami` and mock unauthenticated execution.
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Reality Repair' (Protocol in workflow.md)

## Phase 2: Physical Consolidation (Phase B)
- [ ] Task: Implement `08-infrastructure/02-systems/memory/hive_core_migrator.py` to merge existing databases.
- [ ] Task: Create `HIVE_CORE.db` and migrate data from `audit`, `memory`, `event_log`, and `embeddings`.
- [ ] Task: Update `VectorStoreManager` and `HiveMemory` to point to the new unified substrate.
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Physical Consolidation' (Protocol in workflow.md)

## Phase 3: Vision & Autonomy (Phase C)
- [ ] Task: Update `SOUL.md` and `vision-manifesto.md` with "Intent Assimilation" (Feeding) axioms.
- [ ] Task: Implement `EvolutionSubscriber` in the pulse engine to trigger automatic back-propagation.
- [ ] Task: Verify the "Self-Feeding" logic via a mock high-entropy task assimilation.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Vision & Autonomy' (Protocol in workflow.md)

## Phase 4: Process Solidification (The 9-Step Loop)
- [ ] Task: Draft `04-governance/04-sops/evolution-loop-protocol.md` (The 9 steps: Deduction -> Evolve).
- [ ] Task: Implement `./brain evolve` CLI command in `sharedbrain-interface.py` and `brain.ts`.
- [ ] Task: Update `00-origin/00-arche/LOGOS.yaml` to include the "Evolutionary Reflex" constant.
- [ ] Task: Perform a full-cycle `./brain evolve` run to evaluate the 1.0 coherence state.
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Process Solidification' (Protocol in workflow.md)
