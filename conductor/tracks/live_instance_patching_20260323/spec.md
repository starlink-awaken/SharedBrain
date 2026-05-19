---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Live Instance Patching (Deep-Flow)

## Overview
Extend the `HotLoader` (TRK-026) to support live patching of already-instantiated Python objects. This allows long-lived Organs, Workers, and Kernel Services to adopt new code logic without losing their internal state or requiring a system restart.

## Functional Requirements
- **Universal Instance Tracking**: Implement a registry to track active instances of critical classes across the system.
- **Atomic Pointer Swapping**: Update the `__class__` pointer of live instances to point to the newly reloaded class definition.
- **Idle-State Enforcement**:
    - Patching MUST only occur when the target instance is not currently executing a task.
    - Integration with `SovereignShield` to detect "Agent Iteration" states.
- **State Preservation**: Ensure the `__dict__` of the old instance is preserved and remains compatible with the new class structure.
- **Shadow Validation**:
    - Before global patching, instantiate a "Shadow Instance" of the new class.
    - Run a suite of "Cell Sanity Tests" on the shadow instance to ensure it doesn't crash.

## Non-Functional Requirements
- **Transparency**: Log every instance successfully patched and broadcast via `EventBus`.
- **Latency**: The pointer swap operation must be <1ms per instance.
- **Safety**: If a shadow validation fails, the patch is aborted, and the system remains on the previous logic.

## Acceptance Criteria
- [ ] Modifying an Organ method while an instance is alive is immediately reflected in that instance's next call.
- [ ] Instances maintain their internal state (e.g., `_stats`, `_cache`) after a patch.
- [ ] Agents iterating on a task are not interrupted by patches until they reach an idle state.
- [ ] Dashboard shows "Live Patched" status for specific instances.

## Out of Scope
- Automatic handling of `__init__` logic changes (initialization logic only runs once).
- Migrating objects between different physical nodes.
