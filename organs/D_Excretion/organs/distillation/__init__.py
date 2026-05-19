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

"""Distillation subsystem."""

from .distilled_knowledge_store import DistilledKnowledgeStore
from .distiller_daemon import DistillerDaemon
from .knowledge_distillation_pipeline import KnowledgeDistillationPipeline
from .knowledge_distiller import KnowledgeDistiller

__all__ = [
    "DistilledKnowledgeStore",
    "DistillerDaemon",
    "KnowledgeDistillationPipeline",
    "KnowledgeDistiller",
]
