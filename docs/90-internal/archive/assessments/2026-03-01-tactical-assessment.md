---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 32-tactical-assessment.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

# Tactical Architecture Assessment: SharedBrain B-OS

## 1. Implementation Details
The tactical level reveals the "nuts and bolts" of the B-OS. While functional, several components require industrial-grade hardening.

### 1.1 Routing & Bus
- **Hardcoded Path Injection**: `Bootloader` and `URIRouter` rely on `sys.path.insert`. This can lead to module name collisions and makes the system sensitive to the execution environment.
- **Aggressive Cache Invalidation**: `URIRouter.register` calls `self._route_cache.clear()`. In a dynamic system where workers register/unregister frequently, this effectively disables the benefit of the cache.

### 1.2 Metabolism & Memory
- **SQLite Version Lock-in**: The use of `unixepoch` ties the system to modern SQLite versions. This should be abstracted or guarded with a version check.
- **Volatile Role State**: The `InMemoryRoleRuntimeStateStorage` is the current bottleneck for system resilience.

## 2. Tactical Defects
- **FL-T1: String-based URI Routing**: The manual parsing of `bos://` strings in `ExecutionCoordinator` is prone to errors. Recommend using a dedicated `BOS_URI` parser object.
- **FL-T2: Metabolic Fragility**: Insufficient EU can trigger unhandled exceptions in depth-first execution chains, leading to orphaned tasks.
- **FL-T3: Metadata Drift**: Some "organs" have metadata that claims a different path than their physical location (likely due to the directory duplication issue).

## 3. Recommendations
- **Refactor URIRouter**: Implement selective cache invalidation based on the domain being registered.
- **Robust URI Parser**: Introduce a `BOSUri` class to handle parsing, validation, and normalization of system addresses.
- **Domain Consolidation**: Physically delete the duplicate `D_` directories and update all imports to use the hyphenated `D-` convention.
- **EU Graceful Degradation**: Implement a "Low Energy" mode that throttles non-essential tasks instead of throwing immediate errors.
