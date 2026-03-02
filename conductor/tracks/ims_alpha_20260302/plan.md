# Implementation Plan: Implement Intent Metabolism System (IMS) Alpha

## Phase 1: Foundation (Intent Materialization) [checkpoint: e9da210]
- [x] Task: Define `IntentParticle` data model [cf684ec]
    - [x] Write unit tests for `IntentParticle` serialization
    - [x] Implement `IntentParticle` class in `organs/D-Execution/organs/intent_particle.py`
- [x] Task: Establish Metabolic Ledger Schema [0f9b875]
    - [x] Write migration script for `metabolic_particles` table in `tasks.db`
    - [x] Verify schema integrity via SQL check
- [x] Task: Conductor - User Manual Verification 'Phase 1: Foundation' (Protocol in workflow.md)

## Phase 2: Orchestration (Intent Digestion) [checkpoint: f5e7622]
- [x] Task: Implement `IntentDigestor` Scaffolding [9844a2d]
    - [x] Write unit tests for `ingest` and `digest` methods
    - [x] Implement `IntentDigestor` in `organs/D-Execution/organs/intent_digestor.py` inheriting from `BaseMembrane`
- [x] Task: Implement Heuristic Decomposition [9844a2d]
    - [x] Create static mapping patterns for common intents (e.g., "refactor", "build")
    - [x] Verify DAG generation accuracy in unit tests
- [x] Task: Conductor - User Manual Verification 'Phase 2: Orchestration' (Protocol in workflow.md)

## Phase 3: Integration & Validation [checkpoint: 4336927]
- [x] Task: End-to-End Integration [ce3f96f]
    - [x] Create `tests/integration/test_metabolism_smoke.py`
    - [x] Implement full cycle: Ingest -> Digest -> Persist -> Query
- [x] Task: Final Polish [843411f]
    - [x] Audit code against `product-guidelines.md`
    - [x] Generate documentation for the new metabolic API
- [x] Task: Conductor - User Manual Verification 'Phase 3: Integration & Validation' (Protocol in workflow.md)

## Phase: Review Fixes
- [x] Task: Apply review suggestions [1333cc5]
