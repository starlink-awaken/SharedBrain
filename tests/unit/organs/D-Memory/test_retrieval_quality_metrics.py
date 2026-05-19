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
# Test Retrieval Quality Metrics ≡ Test
# 内涵 ≝ {Test, Retrieval, Quality, Metrics}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestRetrievalQualityMetrics)}
# 功能 ⊢ {Test_Retrieval, Retrieval_Quality, Quality_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# ---

import pytest

from organs.D_Memory.organs.retrieval_quality_metrics import (
    RetrievalQualityMetrics,
    RetrievalResult,
)


def _make_result(
    query_id: str = "q1",
    results: list[str] | None = None,
    relevant: list[str] | None = None,
    latency_ms: float = 10.0,
) -> RetrievalResult:
    return RetrievalResult(
        query_id=query_id,
        query="test query",
        results=results or [],
        relevant=relevant or [],
        latency_ms=latency_ms,
    )


@pytest.fixture()
def metrics() -> RetrievalQualityMetrics:
    m = RetrievalQualityMetrics()
    m.record_retrieval(
        _make_result("q1", results=["d1", "d2", "d3"], relevant=["d1", "d3", "d5"])
    )
    return m


class TestPrecision:
    def test_partial_match(self, metrics: RetrievalQualityMetrics) -> None:
        assert abs(metrics.precision("q1") - 2 / 3) < 1e-9

    def test_perfect_precision(self) -> None:
        m = RetrievalQualityMetrics()
        m.record_retrieval(_make_result("q1", results=["d1"], relevant=["d1"]))
        assert metrics_precision(m, "q1") == 1.0

    def test_zero_precision(self) -> None:
        m = RetrievalQualityMetrics()
        m.record_retrieval(_make_result("q1", results=["d9"], relevant=["d1"]))
        assert m.precision("q1") == 0.0

    def test_missing_query(self, metrics: RetrievalQualityMetrics) -> None:
        assert metrics.precision("nope") == 0.0


def metrics_precision(m: RetrievalQualityMetrics, qid: str) -> float:
    return m.precision(qid)


class TestRecall:
    def test_partial_recall(self, metrics: RetrievalQualityMetrics) -> None:
        assert abs(metrics.recall("q1") - 2 / 3) < 1e-9

    def test_no_relevant(self) -> None:
        m = RetrievalQualityMetrics()
        m.record_retrieval(_make_result("q1", results=["d1"], relevant=[]))
        assert m.recall("q1") == 0.0


class TestF1:
    def test_f1_value(self, metrics: RetrievalQualityMetrics) -> None:
        p = metrics.precision("q1")
        r = metrics.recall("q1")
        expected = 2 * p * r / (p + r)
        assert abs(metrics.f1_score("q1") - expected) < 1e-9

    def test_f1_zero(self) -> None:
        m = RetrievalQualityMetrics()
        m.record_retrieval(_make_result("q1", results=[], relevant=[]))
        assert m.f1_score("q1") == 0.0


class TestMRR:
    def test_first_relevant_at_rank1(self) -> None:
        m = RetrievalQualityMetrics()
        m.record_retrieval(_make_result("q1", results=["d1", "d2"], relevant=["d1"]))
        assert m.mean_reciprocal_rank("q1") == 1.0

    def test_first_relevant_at_rank2(self) -> None:
        m = RetrievalQualityMetrics()
        m.record_retrieval(_make_result("q1", results=["d2", "d1"], relevant=["d1"]))
        assert m.mean_reciprocal_rank("q1") == 0.5

    def test_no_relevant_in_results(self) -> None:
        m = RetrievalQualityMetrics()
        m.record_retrieval(_make_result("q1", results=["d9"], relevant=["d1"]))
        assert m.mean_reciprocal_rank("q1") == 0.0


class TestAggregates:
    def test_avg_precision(self) -> None:
        m = RetrievalQualityMetrics()
        m.record_retrieval(_make_result("q1", results=["d1"], relevant=["d1"], latency_ms=10))
        m.record_retrieval(_make_result("q2", results=["d9"], relevant=["d1"], latency_ms=20))
        assert abs(m.get_avg_precision() - 0.5) < 1e-9

    def test_avg_latency(self) -> None:
        m = RetrievalQualityMetrics()
        m.record_retrieval(_make_result("q1", latency_ms=10))
        m.record_retrieval(_make_result("q2", latency_ms=30))
        assert abs(m.get_avg_latency() - 20.0) < 1e-9


class TestQualityReport:
    def test_report_keys(self, metrics: RetrievalQualityMetrics) -> None:
        report = metrics.get_quality_report()
        assert "total_queries" in report
        assert "avg_precision" in report
        assert "avg_f1" in report

    def test_empty_report(self) -> None:
        m = RetrievalQualityMetrics()
        assert m.get_quality_report()["total_queries"] == 0


class TestWorstQueries:
    def test_worst_sorted(self) -> None:
        m = RetrievalQualityMetrics()
        m.record_retrieval(_make_result("good", results=["d1"], relevant=["d1"]))
        m.record_retrieval(_make_result("bad", results=["d9"], relevant=["d1"]))
        worst = m.get_worst_queries(n=1)
        assert worst == ["bad"]
