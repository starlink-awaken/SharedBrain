---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 20260303-migration-plan.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

# SharedBrain B-OS Migration Plan: From Path Hacks to Namespaces

## Phase 1: Preparation (Current)
1. Rename `bos` CLI script to `bos_cli` (Done).
2. Create `bos/` namespace directory structure (Done).
3. Implement `bos.nucleus.microkernel.base_membrane` with dual-mode support (Done).

## Phase 2: Nucleus Migration
1. Move `nucleus/Z-Spore` to `bos/nucleus/spore`.
2. Move `nucleus/Z-Core` to `bos/nucleus/core`.
3. Move `nucleus/Z-Microkernel` to `bos/nucleus/microkernel`.
4. Update all internal imports in `bos/nucleus` to use absolute `bos.nucleus` paths.

## Phase 3: Organ Migration
1. Move `organs/D-<Domain>` to `bos/organs/<domain>`.
2. Update Organ controllers to inherit from the new `BaseMembrane`.
3. Implement `HolographicRegistry` to scan `bos.organs` and map `bos://` URIs.

## Phase 4: Cleanup
1. Remove all `sys.path.insert(0, BOS_ROOT)` from codebase.
2. Remove `LegacyLoader` and fallback logic in `BaseMembrane`.
3. Update `pyproject.toml` to include `bos` as a package.

## Phase 5: Verification
1. Run `pytest` on all migrated components.
2. Verify `bos://` routing via `bos_cli status`.
