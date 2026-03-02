# Track Specification: Implement Intent Metabolism System (IMS) Alpha

## Overview
This track aims to implement the Alpha version of the Intent Metabolism System (IMS) for SharedBrain B-OS. The goal is to move beyond static task management into a dynamic, lifeform-like "digestion" of user intents into actionable, materialized `IntentParticles`.

## Functional Requirements
1. **Intent Materialization**: Define and implement the `IntentParticle` data model to represent tasks as physical systemic units with metabolic stages.
2. **Intent Digestion**: Implement the `IntentDigestor` component to ingest raw text intents and decompose them into a Directed Acyclic Graph (DAG) of `IntentParticles`.
3. **Metabolic Ledger**: Establish a persistent storage mechanism (SQLite) to track the lifecycle of every intent particle from `INGESTED` to `SYNTHESIZED`.
4. **Dependency Management**: Ensure that intent particles correctly track and respect their dependencies during the digestion process.

## Non-Functional Requirements
- **Strict Protocol Alignment**: Must adhere to the biological metaphors defined in `product-guidelines.md`.
- **Fault Isolation**: Every component must inherit from `BaseMembrane` and implement `validate_internal_state`.
- **Performance**: Digestion of a standard intent should occur within <500ms (excluding LLM calls).

## Acceptance Criteria
- [ ] `IntentParticle` data model is implemented and supports 6 metabolic stages.
- [ ] `IntentDigestor` can ingest a raw string and persist it as a root particle.
- [ ] `IntentDigestor` correctly decomposes an intent into at least two sub-particles with a defined dependency.
- [ ] Integration test `tests/integration/test_metabolism_smoke.py` passes 100%.

## Out of Scope
- Dynamic LLM-based decomposition (Alpha will use static heuristic patterns).
- Real-time `MetabolicMonitor` feedback loops.
- `D-Economy` real EU/Nectar settlement (simulated or mocked for Alpha).
