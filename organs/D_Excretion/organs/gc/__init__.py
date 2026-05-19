from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""Garbage collection subsystem."""

from .ai_predictive_cleanup import AIPredictiveCleanup
from .garbage_collector import GarbageCollector
from .gc_engine import GCEngine
from .incremental_gc import GCConfig, GCPhase, GCStats, IncrementalGC
from .universal_gc_scanner import UniversalGCScanner

__all__ = [
    "AIPredictiveCleanup",
    "GarbageCollector",
    "GCEngine",
    "IncrementalGC",
    "GCConfig",
    "GCPhase",
    "GCStats",
    "UniversalGCScanner",
]
