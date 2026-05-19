---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Root Cleanup & Doc Realignment

## Overview
This track aims to finalize the physical and logical reorganization of the B-OS project root and documentation directory. It enforces the "Microkernel Fractal" architecture by ensuring the project root remains pure, documentation is strictly categorized, and technical debt like absolute symlinks or non-standard naming is eliminated.

## Functional Requirements
1. **Physical Relocation**:
   - Move `bos_daemon` from root to `nucleus/Z-Microkernel/infrastructure/bos_daemon/`.
   - Archive root-level backups (e.g., `.tar` files) to `data/archive/`.
   - Remove redundant root-level scripts like `role_cache.py` and `bos_cli`.
2. **Naming & Import Alignment**:
   - Ensure all moved modules use relative imports internally.
   - Align documentation filenames to the `NN-category-name.md` convention.
3. **Symlink Portability**:
   - Audit all architecture-critical symlinks (`D_*`, `Z_*`) and convert them to relative paths if they are currently absolute.
4. **CI Enforcement**:
   - Implement a pre-commit hook or CI check that fails if any new `.py` or `.yaml` files (excluding config/meta files) are added to the project root.

## Non-Functional Requirements
- **Architecture Integrity**: Maintain the single-direction dependency flow (`organs -> microkernel -> core -> spore`).
- **Navigation Continuity**: All `AGENTS.md` and `README.md` files must be updated to reflect the new physical layout.

## Acceptance Criteria
- [ ] Project root contains NO Python source files or service directories (except `bin/`, `nucleus/`, `organs/`).
- [ ] All `bos://` URI calls remain functional (verified via `bos status`).
- [ ] Automated check added to `bin/metadata_audit.py` or similar to block root-level additions.
- [ ] Documentation index (`docs/README.md`) correctly maps all 9 sections.
- [ ] Full test suite passes with 100% green status (respecting current xfails).

## Out of Scope
- Implementing new domain features (e.g., M2.1 structural merger).
- Re-architecting the core `Z-Core` axioms.
