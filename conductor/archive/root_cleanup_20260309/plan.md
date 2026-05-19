---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Root Cleanup & Doc Realignment

## Phase 1: Physical Relocation & Cleanup
- [ ] Task: Relocate `bos_daemon` to `nucleus/Z-Microkernel/infrastructure/bos_daemon/`
    - [ ] Update `bin/bos_daemon/main.py` and `bin/bos_daemon/swarm_standby.py` shims
    - [ ] Update `sys.path` in `tests/conftest.py`
- [ ] Task: Archive root-level assets
    - [ ] Move any `.tar` or backup files to `data/archive/`
    - [ ] Remove `bos_cli` (redundant shim) and root `role_cache.py`
- [ ] Task: Symlink Audit & Portability
    - [ ] Convert absolute symlinks in `organs/` and `nucleus/` to relative paths
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Physical Relocation' (Protocol in workflow.md)

## Phase 2: Import & Naming Alignment
- [ ] Task: Convert `D_Memory` internal imports to relative imports
- [ ] Task: Align documentation filenames in `docs/` to `NN-name.md` format
- [ ] Task: Update all `AGENTS.md` and `README.md` navigation files
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Import & Naming Alignment' (Protocol in workflow.md)

## Phase 3: CI Enforcement & Hardening
- [ ] Task: Update `bin/metadata_audit.py` to block root-level Python modules
- [ ] Task: Run full test suite to ensure zero regression
- [ ] Task: Conductor - User Manual Verification 'Phase 3: CI Enforcement' (Protocol in workflow.md)
