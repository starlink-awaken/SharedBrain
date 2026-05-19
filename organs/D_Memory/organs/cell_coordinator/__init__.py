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

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---
"""
认知细胞协调器子包

将原 cell_coordinator.py 分解为:
- models: CacheLevel, CognitiveCell, QueryResult, CacheVersion, Lesson
- lesson_cache: LessonCache
- coordinator: CognitiveCellCoordinator, get_cell_coordinator
"""

from .coordinator import CognitiveCellCoordinator, get_cell_coordinator
from .lesson_cache import LessonCache
from .models import CacheLevel, CacheVersion, CognitiveCell, Lesson, QueryResult

__all__ = [
    "CognitiveCell",
    "LessonCache",
    "CognitiveCellCoordinator",
    "CacheLevel",
    "QueryResult",
    "CacheVersion",
    "Lesson",
    "get_cell_coordinator",
]
