---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: System Refinement and Architectural Loop Closure

## Overview
This track addresses several architectural and functional gaps identified during the EPOCH BETA review of SharedBrain B-OS. The primary goal is to close the metabolic energy loop, standardize data persistence patterns, and transition from mock algorithmic logic to real semantic processing.

## Functional Requirements
### 1. Metabolic Energy Loop Closure
- **Requirement**: `BaseMembrane` must report energy consumption to `D_Economy` for every operation that triggers a constraint check.
- **Implementation**: `BaseMembrane._deduct_metabolic_tax` should attempt a `bos://economy/ledger/consume` call via the `Z-Microkernel` dispatcher.
- **D_Economy Update**: Ensure `EnergyLedger` has a corresponding action to receive and record these transactions.

### 2. Standardized Data Persistence
- **Requirement**: All Organs (D_Domains) must use a consistent pattern for identifying their metadata and managing their physical data storage.
- **Implementation**:
    - Ensure `metadata_path` is correctly initialized in all `BaseMembrane` subclasses.
    - Standardize the `data/` directory creation logic during Organ initialization (ensure it exists before SQLite connections).

### 3. Database Schema Evolution
- **Requirement**: Standardize how database tables are initialized and updated without a heavy migration framework.
- **Implementation**: Establish a pattern in `_init_db` methods that uses `PRAGMA table_info` or `CREATE TABLE IF NOT EXISTS` with explicit column checks for forward compatibility.

### 4. Semantic Algorithmic Depth
- **Requirement**: Move beyond simple regex/keyword matching in core cognitive organs.
- **Implementation**:
    - Enhance `KnowledgeExtractor` or `MappingEngine` to use real vector embeddings (using `bge-m3` via Ollama as defined in `tech-stack.md`) for similarity calculations.
    - Provide a fallback mechanism if the embedding service is unavailable.

## Non-Functional Requirements
- **Observability**: Every energy deduction must be logged at the `INFO` level.
- **Resilience**: Energy reporting must not block the main operation; it should be robust to `D_Economy` unavailability.

## Acceptance Criteria
- [ ] `BaseMembrane` operations successfully decrease balance in `EnergyLedger`.
- [ ] All `D_Domain` databases are stored in standardized `organs/<Domain>/data/` directories.
- [ ] `KnowledgeExtractor` successfully identifies entities based on semantic similarity rather than just keyword matching.
- [ ] All existing 1011 tests remain PASS.

## Out of Scope
- Full migration to a third-party migration tool (e.g., Alembic).
- High-performance vector database integration (e.g., `sqlite-vec`).
