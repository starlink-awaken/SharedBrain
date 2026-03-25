# Implementation Plan: Live Instance Patching (TRK-027-SYS)

## Phase 1: Foundation - Instance Registry
- [ ] Task: Implement `InstanceRegistry` in `nucleus/Z_Microkernel/infrastructure/instance_registry.py`.
    - [ ] Use `weakref` to track active objects without preventing garbage collection.
    - [ ] Add `register(instance)` and `get_instances_by_class(class_name)` methods.
- [ ] Task: Integrate `BaseMembrane` with `InstanceRegistry` to auto-register all Organs.
- [ ] Task: TDD - Verify that registry tracks and purges instances correctly.
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Foundation' (Protocol in workflow.md)

## Phase 2: Core - The Surgeon (Pointer Swap)
- [ ] Task: Implement `InstanceSurgeon` in `nucleus/Z_Microkernel/infrastructure/instance_surgeon.py`.
    - [ ] Implement `apply_patch(old_class, new_class)` logic using `__class__` assignment.
    - [ ] Implement `verify_state_compatibility(instance, new_class)` heuristic.
- [ ] Task: Implement "Shadow Instance" sanity check logic.
- [ ] Task: TDD - Verify method updates are reflected in existing objects while keeping state.
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Core' (Protocol in workflow.md)

## Phase 3: Orchestration - Safety & Shield
- [ ] Task: Bridge `InstanceSurgeon` with `SovereignShield`.
    - [ ] Check `is_executing` status before allowing a patch on a specific instance.
- [ ] Task: Update `HotLoader` (TRK-026) to trigger `InstanceSurgeon` after a successful module reload.
- [ ] Task: TDD - Verify that busy agents are "skipped" for patching until idle.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Orchestration' (Protocol in workflow.md)

## Phase 4: Observability - Heartbeat Sync
- [ ] Task: Update `bin/bos_cli/tui/app.py` to display "Live Patch Count" in the Dashboard.
- [ ] Task: Full integration test: Modify file -> HotReload -> LivePatch -> Verify Behavior.
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Observability' (Protocol in workflow.md)
