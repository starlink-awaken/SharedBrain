---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: Execution Engine Data Alignment (TRK-026-ALIGN)

## Overview
This track addresses **DEBT-005 (Execution Heart Disease)**: the divergence between `AgentOrchestrator` (writing to legacy `visions`/`tasks` tables) and `LocalWorker` (polling from `task_records`). We will unify the data access pattern by migrating the entire execution domain to the `TaskStore` paradigm.

## Functional Requirements
### 1. Unified Persistence
- **Refactor `AgentOrchestrator`**: Replace raw SQL operations on `visions` and `tasks` with calls to `TaskStore`.
- **Refactor `ExecutionCoordinator`**: Ensure status queries and task listing logic use `TaskStore`.
- **Schema Parity**: Ensure `TaskStore` supports `parent_id` (hierarchical tasks) and metadata mapping (EU, Role ID).

### 2. Data Migration
- **One-time Migration**: Implement a utility to move existing `pending`/`queued` records from legacy tables to `task_records` to prevent data loss.
- **Table Deprecation**: Once logic is verified, the legacy tables will be treated as read-only or dropped.

### 3. CLI Alignment
- **Hybrid View**: `bos task list` will be updated to display tasks from both the legacy storage (for history) and the new `TaskStore` until the cutover is complete.

## Non-Functional Requirements
- **Performance**: Use WAL mode and efficient indexing in `TaskStore`.
- **Maintainability**: Remove redundant raw SQL strings from organ implementations.

## Acceptance Criteria
- [ ] New tasks submitted via `bos task submit` are visible in `task_records`.
- [ ] `LocalWorker` successfully claims and executes tasks from `task_records`.
- [ ] `bos task list` shows a correct merged view of the execution state.
- [ ] Codebase is free of direct SQL calls to the `visions` and `tasks` tables in the execution domain.

## Out of Scope
- Migrating `D_Memory` or `D_Economy` tables.
- Changes to the Swarm P2P transport layer.
