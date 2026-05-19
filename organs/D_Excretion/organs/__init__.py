from __future__ import annotations

"""
---
Type: Domain
Status: Active
Layer: D-Excretion
Summary: D-Excretion organs — archive management, knowledge distillation, garbage collection, lysosome
Authority: organs/D-Excretion/AGENTS.md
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



from organs.D_Excretion.organs.archiving.archive_index import (
    ArchiveIndex,
    IndexDocument,
    SearchResult,
)
from organs.D_Excretion.organs.archiving.archive_manager import ArchiveManager
from organs.D_Excretion.organs.archiving.archive_policy import ArchivePolicy
from organs.D_Excretion.organs.archiving.lesson_cache import LessonCache
from organs.D_Excretion.organs.archiving.tiered_storage import StorageTier, TieredStorage
from organs.D_Excretion.organs.distillation.distilled_knowledge_store import DistilledKnowledgeStore
from organs.D_Excretion.organs.distillation.distiller_daemon import DistillerDaemon
from organs.D_Excretion.organs.distillation.knowledge_distillation_pipeline import (
    KnowledgeDistillationPipeline,
)
from organs.D_Excretion.organs.distillation.knowledge_distiller import KnowledgeDistiller
from organs.D_Excretion.organs.gc.ai_predictive_cleanup import AIPredictiveCleanup
from organs.D_Excretion.organs.gc.garbage_collector import GarbageCollector
from organs.D_Excretion.organs.gc.gc_engine import GCEngine
from organs.D_Excretion.organs.gc.incremental_gc import GCConfig, GCPhase, GCStats, IncrementalGC
from organs.D_Excretion.organs.gc.universal_gc_scanner import UniversalGCScanner
from organs.D_Excretion.organs.lifecycle.lifecycle_engine import (
    LifecycleEngine,
    LifecycleItem,
    LifecyclePolicy,
    LifecycleState,
)
from organs.D_Excretion.organs.lifecycle.lysosome import Lysosome
from organs.D_Excretion.organs.lifecycle.lysosome_protocol import LysosomeProtocol

__all__ = [
    "AIPredictiveCleanup",
    "ArchiveIndex",
    "ArchiveManager",
    "ArchivePolicy",
    "DistilledKnowledgeStore",
    "DistillerDaemon",
    "GCConfig",
    "GCEngine",
    "GCPhase",
    "GCStats",
    "GarbageCollector",
    "IndexDocument",
    "IncrementalGC",
    "KnowledgeDistillationPipeline",
    "KnowledgeDistiller",
    "LessonCache",
    "LifecycleEngine",
    "LifecycleItem",
    "LifecyclePolicy",
    "LifecycleState",
    "Lysosome",
    "LysosomeProtocol",
    "SearchResult",
    "StorageTier",
    "TieredStorage",
    "UniversalGCScanner",
]
