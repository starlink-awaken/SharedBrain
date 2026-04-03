"""Garbage collection subsystem."""
from __future__ import annotations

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
