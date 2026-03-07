---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: System Refinement

## Phase 1: Data Persistence and Schema Standardization [checkpoint: 1b26df0]
Ensure all organs have a solid physical storage foundation.

- [x] Task: Standardize `BaseMembrane` and subclasses metadata initialization. [73cbb2e]
    - [ ] Write tests verifying `metadata_path` and `data/` directory presence for each domain.
    - [ ] Implement automatic `data/` directory creation in `BaseMembrane.__init__`.
- [x] Task: Standardize `_init_db` pattern across all SQL-backed Organs. [2052e65]
    - [ ] Create a utility or base method for schema evolution (safe column adding).
    - [ ] Apply this pattern to `D-Genesis`, `D-Memory`, and `D-Execution` databases.
- [x] Task: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md)

## Phase 2: Metabolic Energy Loop Closure [checkpoint: 1df38b0]
Connect the physical action to the economic ledger.

- [x] Task: Implement `bos://economy/ledger/consume` in `EnergyLedger`. [0ced40e]
    - [ ] Write integration tests for deducting EU via URI call.
    - [ ] Implement the `consume` action in `D-Economy/organs/energy_ledger.py`.
- [x] Task: Integrate Energy Reporting in `BaseMembrane`. [ff7a06f]
    - [ ] Write tests verifying `BaseMembrane` calls the economy endpoint upon constraint check.
    - [ ] Update `BaseMembrane._deduct_metabolic_tax` to perform the `bos://` call.
- [x] Task: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md)

## Phase 3: Semantic Algorithmic Depth [checkpoint: bc3eef4]
Replace regex/keyword mocks with real vector-based logic.

- [x] Task: Integrate Vector Embedding Synapse. [70829a0]
    - [ ] Write tests for a standalone Embedding service call (Ollama wrapper).
    - [ ] Implement or refine `synapse_ollama` to support embedding generation.
- [x] Task: Refactor `KnowledgeExtractor` for Semantic Similarity. [528d43a]
    - [ ] Write tests for entity extraction using semantic similarity thresholds.
    - [ ] Implement vector-based matching in `_extract_entities_semantic`.
- [x] Task: Refactor `MappingEngine` for Semantic Context. [3eb3433]
    - [ ] Write tests for cross-domain mapping using embedding distance.
    - [ ] Implement vector-based confidence scoring in `MappingEngine`.
- [x] Task: Conductor - User Manual Verification 'Phase 3' (Protocol in workflow.md)

## Phase 4: Full System Validation [checkpoint: e4add8c]
Final sweep to ensure stability and coverage.

- [x] Task: Verify 100% Test Pass and Coverage. [e4add8c]
    - [ ] Run full test suite `./venv/bin/pytest tests/`.
    - [ ] Generate coverage report and ensure >80% for modified modules.
- [x] Task: Conductor - User Manual Verification 'Phase 4' (Protocol in workflow.md)
