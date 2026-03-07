---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 40-ssot-governance-strategy.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

# SSOT Governance Strategy: Z-Spore vs Z-Core

## 1. Current State Assessment
The system currently uses a physical duplication strategy managed by `bin/devtools/sync_ssot.py`.
- **Risk**: Genetic drift occurs between manual sync intervals.
- **Overhead**: 28+ files are physically stored twice, increasing entropy.

## 2. Proposed Solutions

### 2.1 Implementation: Relative Symlinking (Aesthetic Choice)
Transform `nucleus/Z-Core/L0-Genome` into a directory of symlinks.
- **Action**:
  1. Remove all `.md` files in `L0-Genome`.
  2. For each file in `Z-Spore/dna/`, create a link: `ln -s ../../Z-Spore/dna/file.md file.md`.
  3. Keep the `.readonly` marker as a logical hint.
- **Benefit**: Zero-latency truth propagation.

### 2.2 Enforcement: Pre-Commit Integration (Rigorous Choice)
Integrate SSOT check into the git lifecycle.
- **Action**:
  1. Add `python bin/devtools/sync_ssot.py --check` to `.pre-commit-config.yaml`.
  2. Update `sync_ssot.py` to handle symlink validation if 2.1 is implemented.

## 3. Decision
We will proceed with **Symlinking** as the primary architectural direction to ensure physical SSOT.
