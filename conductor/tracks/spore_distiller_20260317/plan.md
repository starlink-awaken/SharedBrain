---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: SporeDistiller — Autonomous Reverse Transcription (TRK-025-GEN)

## Phase 1: Foundation & Pattern Harvesting
- [~] Task: Create `SporeDistiller` organ class in `organs/D_Genesis/organs/spore_distiller.py`.
- [x] Task: Implement pattern harvesting (c77a9ad) logic to query `FactGraph` for high-utility triples.
    - [ ] Write unit tests for `_harvest_patterns` ensuring correct filtering of `access_count` and `importance`.
    - [ ] Implement query logic using `self._storage` (Universal DAL).
- [x] Task: Implement causal chain (c77a9ad) extraction for `AutoHealer` success patterns.
    - [ ] Write tests for recursive causal tracing.
    - [ ] Implement `_trace_causal_chains` in `SporeDistiller`.
- [x] Task: Conductor - User Manual Verification .Phase 1: Foundation & Harvesting' (Protocol in workflow.md)

## Phase 2: Distillation & Integration
- [x] Task: Bridge `SporeDistiller` (86a2480) with `ArchetypeExtractor`.
    - [ ] Write integration tests for data handover between distiller and extractor.
    - [ ] Implement `distill_batch` logic.
- [x] Task: Refine LLM Prompts (86a2480) for reverse transcription.
    - [ ] Define `REVERSE_TRANSCRIPTION_AXIOM` in `SporeDistiller`.
    - [ ] Verify generated code quality in a sandbox.
- [x] Task: Conductor - User Manual Verification .Phase 2: Distillation & Integration' (Protocol in workflow.md)

## Phase 3: Dynamic Governance & Persistence
- [x] Task: Implement "Multi-mode Governance Gate" (a1d6b52).
    - [ ] Write unit tests for risk assessment logic (complexity vs. utility).
    - [ ] Implement `_assess_risk` and delegation to `CommitteeHall`.
- [x] Task: Implement genomic persistence (a1d6b52).
    - [ ] Write tests for safe file writing to `nucleus/Z-Spore/archetypes/cells/`.
    - [ ] Implement `_commit_to_genome` with `distilled_` prefix.
- [x] Task: Conductor - User Manual Verification .Phase 3: Governance & Persistence' (Protocol in workflow.md)

## Phase 4: Autonomous Lifecycle
- [x] Task: Integrate `SporeDistiller` (2b51c2d) into the system heartbeat.
    - [ ] Implement `MetabolicTrigger` logic (EU > 80% check).
    - [ ] Register `bos://genesis/spore/distill` URI route.
- [x] Task: Full integration test (2b51c2d) - "The Self-Evolving Loop".
    - [ ] Simulate 100+ fact writes, trigger high EU, verify new archetype generation.
- [x] Task: Conductor - User Manual Verification .Phase 4: Autonomous Lifecycle' (Protocol in workflow.md)
