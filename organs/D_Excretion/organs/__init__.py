"""
---
Type: Domain
Status: Active
Layer: D-Excretion
Summary: D-Excretion organs — archive management, knowledge distillation, garbage collection, lysosome
Authority: organs/D-Excretion/AGENTS.md
---
"""

from __future__ import annotations

from organs.D_Excretion.organs.archive_index import ArchiveIndex, IndexDocument, SearchResult

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================
from organs.D_Excretion.organs.archive_manager import ArchiveManager
from organs.D_Excretion.organs.archive_policy import ArchivePolicy
from organs.D_Excretion.organs.garbage_collector import GarbageCollector
from organs.D_Excretion.organs.incremental_gc import GCConfig, GCPhase, GCStats, IncrementalGC
from organs.D_Excretion.organs.knowledge_distiller import KnowledgeDistiller
from organs.D_Excretion.organs.lifecycle_engine import (
    LifecycleEngine,
    LifecycleItem,
    LifecyclePolicy,
    LifecycleState,
)
from organs.D_Excretion.organs.lysosome_protocol import LysosomeProtocol
from organs.D_Excretion.organs.tiered_storage import StorageTier, TieredStorage

__all__ = [
    "ArchiveManager",
    "ArchivePolicy",
    "ArchiveIndex",
    "IndexDocument",
    "SearchResult",
    "GarbageCollector",
    "IncrementalGC",
    "GCConfig",
    "GCPhase",
    "GCStats",
    "KnowledgeDistiller",
    "LifecycleEngine",
    "LifecycleItem",
    "LifecyclePolicy",
    "LifecycleState",
    "LysosomeProtocol",
    "TieredStorage",
    "StorageTier",
]
