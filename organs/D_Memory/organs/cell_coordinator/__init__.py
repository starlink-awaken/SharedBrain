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
from __future__ import annotations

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
