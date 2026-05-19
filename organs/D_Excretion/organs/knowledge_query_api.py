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
# Knowledge Query Api ≡ API
# 内涵 ≝ {Knowledge, Query, Api}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, KnowledgeQueryApi)}
# 功能 ⊢ {Knowledge_Query, Query_Api, Api_Init}
# =============================================================================

# ---
# domain: D-Excretion
# layer: organ
# status: active
# ---
"""
KnowledgeQueryAPI - 蒸馏知识查询 API

提供 RESTful 风格的查询接口
"""


import logging
from dataclasses import dataclass
from typing import Any

from .distilled_knowledge_store import (
    DistilledKnowledgeStore,
    DistilledPattern,
    KnowledgeQuality,
)

_log = logging.getLogger(__name__)


@dataclass
class QueryFilters:
    """查询过滤器"""
    min_importance: float = 0.0
    max_importance: float = 1.0
    quality: list[KnowledgeQuality] | None = None
    tags: list[str] | None = None
    since_seconds: float | None = None
    refed_back: bool | None = None


class KnowledgeQueryAPI:
    """蒸馏知识查询 API"""

    def __init__(self) -> None:
        self._store = DistilledKnowledgeStore()

    def query_patterns(
        self,
        filters: QueryFilters | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        """查询蒸馏模式"""
        filters = filters or QueryFilters()

        # 获取基本结果
        if filters.quality and len(filters.quality) == 1:
            patterns = self._store.get_patterns_by_quality(
                filters.quality[0],
                limit=limit + offset,
            )
        elif filters.since_seconds:
            patterns = self._store.get_recent_patterns(
                filters.since_seconds,
                limit=limit + offset,
            )
        else:
            # 默认：按重要性排序
            patterns: list[DistilledPattern] = []
            for q in [KnowledgeQuality.HIGH, KnowledgeQuality.MEDIUM, KnowledgeQuality.LOW]:
                patterns.extend(
                    self._store.get_patterns_by_quality(q, limit=limit + offset)
                )

        # 应用额外过滤
        filtered = []
        for p in patterns[offset:]:
            if p.importance < filters.min_importance:
                continue
            if p.importance > filters.max_importance:
                continue
            if filters.quality and len(filters.quality) > 1 and p.quality not in filters.quality:
                continue
            if filters.refed_back is not None and p.refed_back != filters.refed_back:
                continue
            if filters.tags and not any(t in p.tags for t in filters.tags):
                continue
            filtered.append(self._pattern_to_dict(p))
            if len(filtered) >= limit:
                break

        return filtered

    def get_pattern(self, pattern_id: str) -> dict[str, Any] | None:
        """获取单个模式详情"""
        pattern = self._store.get_pattern(pattern_id)
        if pattern:
            return self._pattern_to_dict(pattern)
        return None

    def get_stats(self) -> dict[str, Any]:
        """获取统计信息"""
        return self._store.get_stats()

    def get_refback_candidates(
        self,
        min_importance: float = 0.7,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """获取回流候选"""
        patterns = self._store.get_patterns_for_refback(min_importance, limit)
        return [self._pattern_to_dict(p) for p in patterns]

    def _pattern_to_dict(self, pattern: DistilledPattern) -> dict[str, Any]:
        """将模式转换为字典"""
        return {
            "pattern_id": pattern.pattern_id,
            "source_key": pattern.source_key,
            "source_memory_type": pattern.source_memory_type,
            "distillation_reason": pattern.distillation_reason.value,
            "importance": pattern.importance,
            "content_hash": pattern.content_hash,
            "preview": pattern.preview,
            "full_content": pattern.full_content,
            "tags": pattern.tags,
            "quality": pattern.quality.value,
            "distilled_at": pattern.distilled_at,
            "refed_back": pattern.refed_back,
            "refed_back_at": pattern.refed_back_at,
        }
