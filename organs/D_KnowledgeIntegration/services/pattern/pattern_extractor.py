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
# Pattern Extractor ≡ Module
# 内涵 ≝ {Pattern, Extractor}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PatternExtractor)}
# 功能 ⊢ {Pattern_Extractor, Init_Pattern, Validate_Extractor}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
模式提取器 - PatternExtractor实现

从FactGraph中提取进化模式。
"""


import logging
import uuid
from collections.abc import Awaitable
from datetime import datetime
from typing import TYPE_CHECKING, Any

from organs.D_KnowledgeIntegration.core.interfaces import EvolutionPattern, IPatternExtractor

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

logger = logging.getLogger(__name__)


class PatternExtractor(IPatternExtractor):
    """模式提取器实现

    从FactGraph中提取知识模式，支持:
    - 频繁模式挖掘
    - 时序模式分析
    - 因果关系推断
    """

    def __init__(
        self, fact_graph: FactGraph, min_confidence: float = 0.7, min_frequency: int = 3
    ) -> None:
        """
        初始化模式提取器

        Args:
            fact_graph: FactGraph实例
            min_confidence: 最小置信度阈值
            min_frequency: 最小出现频率
        """
        self.fact_graph = fact_graph
        self.min_confidence = min_confidence
        self.min_frequency = min_frequency
        self._stats = {"total_extractions": 0, "patterns_found": 0, "last_extraction": None}

    async def extract_patterns(
        self, domain: str | None = None, time_window: tuple[float, float] | None = None
    ) -> list[EvolutionPattern]:
        """
        提取进化模式

        Args:
            domain: 领域过滤 (可选)
            time_window: 时间窗口 (start_ts, end_ts) (可选)

        Returns:
            提取的模式列表
        """
        logger.info(f"Starting pattern extraction for domain={domain}, time_window={time_window}")

        patterns = []

        try:
            # 构建查询条件
            query_filters = {}
            if domain:
                query_filters["domain"] = domain
            if time_window:
                query_filters["start_ts"] = time_window[0]
                query_filters["end_ts"] = time_window[1]

            # 获取三元组数据进行模式分析
            # 注意：这里使用简化实现，实际需要更复杂的算法
            triples = await self._fetch_triples(query_filters)

            if not triples:
                logger.warning("No triples found for pattern extraction")
                return patterns

            # 提取频繁模式 (简化实现)
            freq_patterns = self._mine_frequent_patterns(triples)
            for fp in freq_patterns:
                pattern = EvolutionPattern(
                    pattern_id=str(uuid.uuid4()),
                    pattern_type="FREQUENT",
                    facts=fp["triples"],
                    confidence=fp["confidence"],
                    frequency=fp["frequency"],
                    source_context={"domain": domain, "algorithm": "frequent_itemsets"},
                    extracted_at=datetime.now().timestamp(),
                    validated=False,
                )
                patterns.append(pattern)

            # 提取关联模式
            assoc_patterns = self._mine_association_rules(triples)
            for ap in assoc_patterns:
                pattern = EvolutionPattern(
                    pattern_id=str(uuid.uuid4()),
                    pattern_type="CORRELATION",
                    facts=ap["triples"],
                    confidence=ap["confidence"],
                    frequency=ap["support"],
                    source_context={"domain": domain, "algorithm": "association_rules"},
                    extracted_at=datetime.now().timestamp(),
                    validated=False,
                )
                patterns.append(pattern)

            # 更新统计
            self._stats["total_extractions"] += 1
            self._stats["patterns_found"] += len(patterns)
            self._stats["last_extraction"] = datetime.now().isoformat()

            logger.info(f"Extracted {len(patterns)} patterns")

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            logger.error(f"Pattern extraction failed: {e}")
            raise

        return patterns

    def validate_pattern(
        self, pattern: EvolutionPattern, test_data: list[tuple[str, str, str]]
    ) -> bool:
        """
        验证模式有效性

        Args:
            pattern: 待验证的模式
            test_data: 测试数据

        Returns:
            是否有效
        """
        if not test_data:
            return False

        # 简化实现：检查模式中的事实是否在测试数据中出现
        match_count = 0
        for fact in pattern.facts:
            if fact in test_data:
                match_count += 1

        # 计算验证置信度
        if not pattern.facts:
            return False

        validation_confidence = match_count / len(pattern.facts)
        is_valid = validation_confidence >= self.min_confidence

        logger.info(
            f"Pattern {pattern.pattern_id} validation: {validation_confidence:.2f} (valid={is_valid})"
        )
        return is_valid

    async def _fetch_triples(self, filters: dict[str, Any]) -> list[tuple[str, str, str]]:
        """获取三元组数据"""
        # 简化实现：直接查询FactGraph
        # 注意：实际实现需要更复杂的查询逻辑
        try:
            # 使用federated_query获取数据
            query_filters = dict(filters)
            query_filters.setdefault("_local_only", True)
            results = self.fact_graph.federated_query(query_filters)
            if isinstance(results, Awaitable):
                results = await results
            if isinstance(results, dict):
                results = results.get("results", [])
            triples = []
            for r in results:
                if "sub" in r and "pred" in r and "obj" in r:
                    triples.append((r["sub"], r["pred"], r["obj"]))
            return triples
        except (OSError, ValueError, KeyError, RuntimeError) as e:
            logger.warning(f"Failed to fetch triples: {e}")
            return []

    def _mine_frequent_patterns(self, triples: list[tuple[str, str, str]]) -> list[dict[str, Any]]:
        """挖掘频繁模式 - 简化实现"""
        # 统计predicate出现频率
        pred_counts: dict[str, int] = {}
        for _s, p, _o in triples:
            pred_counts[p] = pred_counts.get(p, 0) + 1

        # 过滤低频predicate
        frequent_preds = {p: c for p, c in pred_counts.items() if c >= self.min_frequency}

        patterns = []
        for pred, count in frequent_preds.items():
            # 获取相关的三元组
            related_triples = [(s, p, o) for s, p, o in triples if p == pred]
            if len(related_triples) >= self.min_frequency:
                confidence = min(count / len(triples), 1.0)
                if confidence >= self.min_confidence:
                    patterns.append(
                        {
                            "triples": related_triples[:10],  # 限制数量
                            "confidence": confidence,
                            "frequency": count,
                        }
                    )

        return patterns

    def _mine_association_rules(self, triples: list[tuple[str, str, str]]) -> list[dict[str, Any]]:
        """挖掘关联规则 - 简化实现"""
        # 简化实现：查找共同主体的三元组
        subject_groups: dict[str, list[tuple[str, str, str]]] = {}

        for s, p, o in triples:
            if s not in subject_groups:
                subject_groups[s] = []
            subject_groups[s].append((s, p, o))

        patterns = []
        for _subject, group in subject_groups.items():
            if len(group) >= self.min_frequency:
                # 计算置信度
                support = len(group) / len(triples) if triples else 0
                confidence = min(support * 2, 1.0)  # 简单计算

                if confidence >= self.min_confidence:
                    patterns.append(
                        {"triples": group[:10], "confidence": confidence, "support": len(group)}
                    )

        return patterns

    def get_stats(self) -> dict[str, Any]:
        """获取统计信息"""
        return self._stats.copy()
