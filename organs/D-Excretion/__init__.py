"""
---
Type: Domain
Status: Active
Layer: D-Excretion
Summary: Waste elimination domain — archive management, knowledge distillation, garbage collection, lysosome protocol
Authority: organs/D-Excretion/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================
from organs.D_Excretion.organs.archive_manager import ArchiveManager
from organs.D_Excretion.organs.garbage_collector import GarbageCollector
from organs.D_Excretion.organs.knowledge_distiller import KnowledgeDistiller
from organs.D_Excretion.organs.lysosome_protocol import LysosomeProtocol

__all__ = [
    "ArchiveManager",
    "GarbageCollector",
    "KnowledgeDistiller",
    "LysosomeProtocol",
]
