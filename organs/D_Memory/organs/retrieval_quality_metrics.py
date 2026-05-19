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
# Retrieval Quality Metrics ≡ Module
# 内涵 ≝ {Retrieval, Quality, Metrics}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RetrievalQualityMetrics)}
# 功能 ⊢ {Retrieval_Quality, Quality_Metrics, Metrics_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---

import logging
import time
from dataclasses import dataclass, field

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "RetrievalQualityMetrics requires BaseMembrane; refusing to degrade silently "
        "to an in-module stub."
    ) from exc


_log = logging.getLogger(__name__)

__all__ = ["RetrievalResult", "RetrievalQualityMetrics"]


@dataclass
class RetrievalResult:
    query_id: str
    query: str
    results: list[str]
    relevant: list[str]
    latency_ms: float
    timestamp: float = field(default_factory=time.time)


class RetrievalQualityMetrics(BaseMembrane):
    """Precision / recall / MRR tracker for memory retrieval quality."""

    def __init__(self) -> None:
        super().__init__()
        self._results: dict[str, RetrievalResult] = {}

    def record_retrieval(self, result: RetrievalResult) -> None:
        self._results[result.query_id] = result

    # -- Per-query metrics ---------------------------------------------------

    def precision(self, query_id: str) -> float:
        r = self._results.get(query_id)
        if r is None or not r.results:
            return 0.0
        relevant_set = set(r.relevant)
        hits = sum(1 for doc in r.results if doc in relevant_set)
        return hits / len(r.results)

    def recall(self, query_id: str) -> float:
        r = self._results.get(query_id)
        if r is None or not r.relevant:
            return 0.0
        result_set = set(r.results)
        hits = sum(1 for doc in r.relevant if doc in result_set)
        return hits / len(r.relevant)

    def f1_score(self, query_id: str) -> float:
        p = self.precision(query_id)
        r = self.recall(query_id)
        if p + r == 0:
            return 0.0
        return 2 * p * r / (p + r)

    def mean_reciprocal_rank(self, query_id: str) -> float:
        rr = self._results.get(query_id)
        if rr is None:
            return 0.0
        relevant_set = set(rr.relevant)
        for rank, doc in enumerate(rr.results, start=1):
            if doc in relevant_set:
                return 1.0 / rank
        return 0.0

    # -- Aggregate metrics ---------------------------------------------------

    def get_avg_precision(self) -> float:
        if not self._results:
            return 0.0
        return sum(self.precision(qid) for qid in self._results) / len(self._results)

    def get_avg_latency(self) -> float:
        if not self._results:
            return 0.0
        return sum(r.latency_ms for r in self._results.values()) / len(self._results)

    def get_quality_report(self) -> dict:
        if not self._results:
            return {
                "total_queries": 0,
                "avg_precision": 0.0,
                "avg_recall": 0.0,
                "avg_f1": 0.0,
                "avg_mrr": 0.0,
                "avg_latency_ms": 0.0,
            }
        n = len(self._results)
        qids = list(self._results)
        return {
            "total_queries": n,
            "avg_precision": sum(self.precision(q) for q in qids) / n,
            "avg_recall": sum(self.recall(q) for q in qids) / n,
            "avg_f1": sum(self.f1_score(q) for q in qids) / n,
            "avg_mrr": sum(self.mean_reciprocal_rank(q) for q in qids) / n,
            "avg_latency_ms": sum(r.latency_ms for r in self._results.values()) / n,
        }

    def get_worst_queries(self, n: int = 5) -> list[str]:
        scored = [(qid, self.f1_score(qid)) for qid in self._results]
        scored.sort(key=lambda x: x[1])
        return [qid for qid, _ in scored[:n]]
