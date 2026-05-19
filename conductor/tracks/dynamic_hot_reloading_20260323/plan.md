---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Dynamic Hot-Reloading (TRK-026-SYS)

## Phase 1: Foundation - Atomic Hot-Loader [checkpoint: dad9a48]
- [x] Task: Create `HotLoader` (78da7b1) utility in `nucleus/Z_Microkernel/infrastructure/hot_loader.py`.
    - [ ] Implement `validate_source(code)` using `ast.parse` to guard against syntax errors.
    - [ ] Implement `safe_reload(module_path)` using `importlib` and `sys.modules` manipulation.
    - [ ] Implement state snapshotting/rollback for failed reloads.
- [x] Task: TDD - Core unit tests (78da7b1) for the hot-loading mechanism.
    - [ ] Verify that invalid code does not crash the process.
    - [ ] Verify that updated class definitions are reflected in new instances.
- [x] Task: Conductor - User Manual Verification .Phase 1 (dad9a48): Foundation' (Protocol in workflow.md)

## Phase 2: Orchestration - Hybrid Triggers [checkpoint: 2360a8d]
- [ ] Task: Register `bos://sys/hot-reload` handler in the Microkernel.
- [x] Task: Implement `FSWatcher` (aee1623) service to monitor `nucleus/Z-Spore/archetypes/cells/`.
    - [ ] Ensure debouncing to prevent multiple reloads during rapid file writes.
- [x] Task: TDD - Integration tests (aee1623) for URI and Watcher triggers.
- [x] Task: Conductor - User Manual Verification .Phase 2 (2360a8d): Orchestration' (Protocol in workflow.md)

## Phase 3: Loop Closure - Evolution Sync
- [x] Task: Bridge `SporeDistiller` (2b51c2d) (TRK-025) with `HotLoader`.
    - [ ] Automatically reload new archetypes upon "Reverse Transcription" completion.
- [ ] Task: Implement "Live Instance Patching" for long-lived organ instances.
- [x] Task: Full integration test (2b51c2d): Fact -> Distill -> Commit -> Auto-Reload.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Loop Closure' (Protocol in workflow.md)

## Phase 4: Observability - Neuro-Viz Dash
- [x] Task: Update the Event Bus (a19ec72) to broadcast reload status events.
- [x] Task: Add "Generation/Version" tracking (a19ec72) to the TUI Dashboard.
- [x] Task: Conductor - User Manual Verification .Phase 4: Observability' (Protocol in workflow.md)
