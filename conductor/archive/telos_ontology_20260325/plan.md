---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: 灵魂注入与本体基建 (TRK-028-SYS)

## Phase 1: TELOS Infrastructure [checkpoint: b60262a]
- [x] Task: Create `.system/TELOS/` directory structure.
    - [ ] Add `MISSION.md`, `GOALS.md`, `BELIEFS.md`, and `LIMITS.md`.
- [x] Task: Implement `TelosOracle` (821feda) in `nucleus/Z_Core/L0_Genome/telos_oracle.py`.
    - [ ] Create parser for the Markdown-based TELOS files.
    - [ ] Add method `is_aligned(intent)` for preliminary goal checking.
- [x] Task: TDD - Verify TELOS (821feda) loading and parsing logic.
- [x] Task: Conductor - User Manual Verification .Phase 1 (b60262a): TELOS' (Protocol in workflow.md)

## Phase 2: Ontology Store [checkpoint: 4c9ccdf]
- [x] Task: Implement `OntologyStore` (83290a1) in `organs/D_Memory/organs/ontology_store.py`.
    - [ ] Setup SQLite schema for storing class/property relationships.
    - [ ] Implement `register_concept(json_ld)` and `get_concept(id)`.
- [x] Task: Define core B-OS ontology (83290a1) (base classes).
- [x] Task: TDD - Verify CRUD (83290a1) operations for ontology concepts.
- [x] Task: Conductor - User Manual Verification .Phase 2 (4c9ccdf): Ontology' (Protocol in workflow.md)

## Phase 3: Semantic Integration
- [x] Task: Update `URIRouter` (db4e1ea) to support semantic annotation.
- [x] Task: Implement a "Semantic Bridge" (db4e1ea) that maps existing Organ classes to Ontology concepts.
- [x] Task: Integration Test: Query (db4e1ea) an Organ capability via its Ontology definition.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Integration' (Protocol in workflow.md)
