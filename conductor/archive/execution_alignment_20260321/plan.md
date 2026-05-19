---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Execution Engine Data Alignment (TRK-026-ALIGN)

## Phase 1: Database Schema ## Phase 1: Database Schema & Migration (Foundation) Migration (Foundation) [checkpoint: b44da56]
### Task 1.1: Expand TaskStore Schema
- [x] Task: Update `organs/D_Execution/organs/engine/task_store.py` to support `parent_id` and extended metadata. (b44da56)
    - [ ] Write unit tests for schema parity (parent_id, estimated_eu, role_id).
    - [ ] Implement schema migration in `TaskStore.__init__`.

### Task 1.2: Implement Migration Utility
- [x] Task: Create a one-time migration script to move data from `visions`/`tasks` to `task_records`. (b44da56)
    - [ ] Write tests for the migration logic ensuring data integrity.
    - [ ] Implement the migration function in `D_Execution` utilities.

### Task 1.3: Verification
- [x] Task: Conductor - User Manual Verification 'Phase 1: Database Schema - [ ] Task: Conductor - User Manual Verification 'Phase 1: Database Schema & Migration' (Protocol in workflow.md) Migration' (Protocol in workflow.md) (b44da56)

## Phase 2: AgentOrchestrator Core Refactor (Alignment) [checkpoint: 9237702]
### Task 2.1: Refactor Orchestrator Task Submission
- [x] Task: Replace raw SQL writes in `AgentOrchestrator` with `TaskStore` calls. (caa164e)
    - [ ] Write unit tests for `receive_vision` and sub-task creation using `TaskStore`.
    - [x] Implementation logic cleanup in `organs/D_Execution/organs/agent_orchestrator.py`. (caa164e)

### Task 2.2: Verification
- [x] Task: Conductor - User Manual Verification 'Phase 2: AgentOrchestrator Core Refactor' (Protocol in workflow.md) (9237702)

## Phase 3: ExecutionCoordinator ## Phase 3: ExecutionCoordinator & CLI Visibility (Full Loop) CLI Visibility (Full Loop) [checkpoint: e350ec5]
### Task 3.1: Update Coordinator Logic
- [x] Task: Refactor `ExecutionCoordinator` to query status and lists from `TaskStore`. (e350ec5)
    - [ ] Write tests for the new query paths.
    - [ ] Implementation in `organs/D_Execution/organs/execution_coordinator.py`.

### Task 3.2: CLI Hybrid View Implementation
- [ ] Task: Update `bin/bos_cli/task_cmd.py` to support a merged view of old and new records.
    - [ ] Write integration tests for `bos task list` output.
    - [ ] Implement merging logic in the CLI layer.

### Task 3.3: Verification
- [x] Task: Conductor - User Manual Verification 'Phase 3: ExecutionCoordinator - [ ] Task: Conductor - User Manual Verification 'Phase 3: ExecutionCoordinator & CLI Visibility' (Protocol in workflow.md) CLI Visibility' (Protocol in workflow.md) (e350ec5)

## Phase 4: Cleanup & Hard Cutover (Closure)
### Task 4.1: Final Cleanup
- [~] Task: Remove all legacy raw SQL strings and drop `visions`/`tasks` tables.
    - [ ] Verify system stability without legacy tables.
    - [ ] Delete dead code in `AgentOrchestrator` and `ExecutionCoordinator`.

### Task 4.2: Documentation Sync
- [ ] Task: Update `TECHNICAL_DEBT.md` and `AGENTS.md` navigators.
    - [ ] Implementation notes and final debt clearance.

### Task 4.3: Verification
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Cleanup & Hard Cutover' (Protocol in workflow.md)
