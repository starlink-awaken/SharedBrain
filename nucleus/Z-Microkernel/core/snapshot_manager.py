"""
---
Type: Core Component
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] IMPORT_SHIM"
Summary: 'Consolidation shim — delegates to engine/snapshot_manager.py (canonical implementation)'
Tags:
- snapshot
- persistence
- storage
- shim
---
"""
# 📸 SnapshotManager — Import shim (Task 2 consolidation)
# The canonical implementation lives in nucleus/Z-Microkernel/engine/snapshot_manager.py.
# This module re-exports everything from there and provides a backward-compatible
# `SnapshotManager` alias so existing `from .snapshot_manager import SnapshotManager`
# call-sites continue to work without modification.

from nucleus.Z_Microkernel.engine.snapshot_manager import (  # noqa: F401
    OptimizedSnapshotManager,
    SnapshotInfo,
    StorageBackend,
    get_snapshot_manager,
)

# Backward-compatibility alias: code that imported `SnapshotManager` from this module
# (e.g. nucleus/Z-Microkernel/core/__init__.py) will transparently get
# OptimizedSnapshotManager, which is the superset implementation.
SnapshotManager = OptimizedSnapshotManager

__all__ = [
    "StorageBackend",
    "SnapshotInfo",
    "OptimizedSnapshotManager",
    "SnapshotManager",
    "get_snapshot_manager",
]
