---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Live Instance Patching (TRK-027-SYS)

## Phase 1: Foundation - Instance Registry [checkpoint: d35d555]
- [x] Task: Implement `InstanceRegistry` (24999fd) in `nucleus/Z_Microkernel/infrastructure/instance_registry.py`.
    - [ ] Use `weakref` to track active objects without preventing garbage collection.
    - [ ] Add `register(instance)` and `get_instances_by_class(class_name)` methods.
- [x] Task: Integrate `BaseMembrane` (24999fd) with `InstanceRegistry` to auto-register all Organs.
- [x] Task: TDD - Verify that registry (24999fd) tracks and purges instances correctly.
- [x] Task: Conductor - User Manual Verification .Phase 1 (d35d555): Foundation' (Protocol in workflow.md)

## Phase 2: Core - The Surgeon [checkpoint: 503be2c] (Pointer Swap)
- [x] Task: Implement `InstanceSurgeon` (795544a) in `nucleus/Z_Microkernel/infrastructure/instance_surgeon.py`.
    - [ ] Implement `apply_patch(old_class, new_class)` logic using `__class__` assignment.
    - [ ] Implement `verify_state_compatibility(instance, new_class)` heuristic.
- [x] Task: Implement .Shadow Instance. (795544a) sanity check logic.
- [x] Task: TDD - Verify method updates (795544a) are reflected in existing objects while keeping state.
- [x] Task: Conductor - User Manual Verification .Phase 2 (503be2c): Core' (Protocol in workflow.md)

## Phase 3: Orchestration - Safety & Shield [checkpoint: 1bb365f]
- [x] Task: Bridge `InstanceSurgeon` (71d78c2) with `SovereignShield`.
    - [ ] Check `is_executing` status before allowing a patch on a specific instance.
- [x] Task: Update `HotLoader` (71d78c2) (TRK-026) to trigger `InstanceSurgeon` after a successful module reload.
- [x] Task: TDD - Verify that busy (71d78c2) agents are "skipped" for patching until idle.
- [x] Task: Conductor - User Manual Verification .Phase 3 (1bb365f): Orchestration' (Protocol in workflow.md)

## Phase 4: Observability - Heartbeat Sync
- [x] Task: Update `bin/bos_cli/tui/app.py` (71d78c2) to display "Live Patch Count" in the Dashboard.
- [x] Task: Full integration test (71d78c2): Modify file -> HotReload -> LivePatch -> Verify Behavior.
- [x] Task: Conductor - User Manual Verification .Phase 4: Observability' (Protocol in workflow.md)
