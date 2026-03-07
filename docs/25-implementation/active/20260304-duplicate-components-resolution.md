---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 20260304-duplicate-components-resolution.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

# Duplicate Components Resolution

## Issue
The system currently has duplicate rule components:
- `nucleus/Z-Spore/dna/` (28 files) - claimed as SSOT
- `nucleus/Z-Core/L0-Genome/` (28 files) - claimed as readonly replica

According to Phase 1-3 verification, Z-Spore/dna should be the single source of truth (SSOT), and Z-Core/L0-Genome should be readonly.

## Resolution Plan
1. Create .readonly markers in L0-Genome
2. Update documentation to clarify the relationship
3. Verify sync process is working
