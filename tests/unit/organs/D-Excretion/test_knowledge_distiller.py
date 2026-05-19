from __future__ import annotations

"""
---
Type: Test
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] TEST_COVERAGE'
Summary: Unit tests for KnowledgeDistiller — frequency analysis and SQLite pattern store
Tags:
- knowledge-distiller
- test
- excretion
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Knowledge Distiller ≡ Test
# 内涵 ≝ {Test, Knowledge, Distiller}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, TestKnowledgeDistiller)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Distiller, Distiller_Init}
# =============================================================================
import time
from pathlib import Path

import pytest

from organs.D_Excretion.organs.knowledge_distiller import KnowledgeDistiller

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "test_patterns.db"


@pytest.fixture
def kd(db_path: Path) -> KnowledgeDistiller:
    return KnowledgeDistiller(db_path=db_path)


# ---------------------------------------------------------------------------
# distill tests
# ---------------------------------------------------------------------------


def test_distill_empty_records(kd: KnowledgeDistiller) -> None:
    result = kd.distill([])
    assert result["top_patterns"] == []
    assert result["frequency_map"] == {}
    assert result["confidence"] == 0.0


def test_distill_returns_required_keys(kd: KnowledgeDistiller) -> None:
    result = kd.distill([{"a": "x"}])
    assert "top_patterns" in result
    assert "frequency_map" in result
    assert "confidence" in result


def test_distill_frequency_analysis(kd: KnowledgeDistiller) -> None:
    records = [
        {"type": "error", "level": "high"},
        {"type": "error", "level": "low"},
        {"type": "info", "level": "high"},
    ]
    result = kd.distill(records)
    freq = result["frequency_map"]
    # "error" appears twice, "high" appears twice
    assert freq.get("error", 0) == 2
    assert freq.get("high", 0) == 2


def test_distill_top_patterns_sorted_by_frequency(kd: KnowledgeDistiller) -> None:
    records = [{"x": "a"}, {"x": "a"}, {"x": "a"}, {"x": "b"}, {"x": "b"}]
    result = kd.distill(records)
    if len(result["top_patterns"]) >= 2:
        counts = [p["count"] for p in result["top_patterns"]]
        assert counts == sorted(counts, reverse=True)


def test_distill_returns_confidence_score(kd: KnowledgeDistiller) -> None:
    records = [{"k": "v"}, {"k": "v"}, {"k": "w"}]
    result = kd.distill(records)
    assert 0.0 <= result["confidence"] <= 1.0


def test_distill_single_record_confidence(kd: KnowledgeDistiller) -> None:
    # All tokens unique → confidence = 0 (no recurring)
    result = kd.distill([{"unique_key_xyz": "unique_val_xyz"}])
    assert result["confidence"] == 0.0


def test_distill_all_repeated_confidence(kd: KnowledgeDistiller) -> None:
    # Every token recurring → high confidence
    records = [{"a": "b"}, {"a": "b"}, {"a": "b"}]
    result = kd.distill(records)
    assert result["confidence"] > 0.0


# ---------------------------------------------------------------------------
# store_pattern / recall_patterns tests
# ---------------------------------------------------------------------------


def test_store_pattern_returns_string_id(kd: KnowledgeDistiller) -> None:
    pid = kd.store_pattern("test.key", {"value": 42})
    assert isinstance(pid, str) and len(pid) > 0


def test_store_and_recall_pattern(kd: KnowledgeDistiller) -> None:
    kd.store_pattern("myns.feature", {"score": 0.9, "label": "A"})
    results = kd.recall_patterns("myns.feature")
    assert len(results) == 1
    assert results[0]["data"]["score"] == 0.9


def test_recall_patterns_prefix_match(kd: KnowledgeDistiller) -> None:
    kd.store_pattern("ns.alpha", {"x": 1})
    kd.store_pattern("ns.beta", {"x": 2})
    kd.store_pattern("other.gamma", {"x": 3})
    results = kd.recall_patterns("ns.")
    keys = [r["pattern_key"] for r in results]
    assert "ns.alpha" in keys
    assert "ns.beta" in keys
    assert "other.gamma" not in keys


def test_recall_patterns_limit(kd: KnowledgeDistiller) -> None:
    for i in range(5):
        kd.store_pattern(f"bulk.item{i}", {"i": i})
    results = kd.recall_patterns("bulk.", limit=3)
    assert len(results) <= 3


def test_recall_patterns_result_structure(kd: KnowledgeDistiller) -> None:
    kd.store_pattern("struct.test", {"foo": "bar"}, metadata={"source": "unit"})
    results = kd.recall_patterns("struct.test")
    assert len(results) == 1
    r = results[0]
    for field in ("id", "pattern_key", "data", "metadata", "created_at", "updated_at"):
        assert field in r, f"Missing field: {field}"
    assert r["metadata"]["source"] == "unit"


# ---------------------------------------------------------------------------
# prune_old_patterns tests
# ---------------------------------------------------------------------------


def test_prune_old_patterns_removes_aged_records(kd: KnowledgeDistiller, db_path: Path) -> None:
    import sqlite3

    # Manually insert an old pattern
    old_ts = time.time() - (40 * 86_400)  # 40 days ago
    conn = sqlite3.connect(str(db_path))
    conn.execute(
        "INSERT OR REPLACE INTO patterns (id, pattern_key, data, metadata, created_at, updated_at)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        ("old001", "old.pattern", "{}", "{}", old_ts, old_ts),
    )
    conn.commit()
    conn.close()
    deleted = kd.prune_old_patterns(max_age_days=30)
    assert deleted >= 1
    assert kd.recall_patterns("old.pattern") == []


def test_prune_old_patterns_keeps_recent_records(kd: KnowledgeDistiller) -> None:
    kd.store_pattern("recent.keep", {"v": 1})
    deleted = kd.prune_old_patterns(max_age_days=30)
    assert deleted == 0
    results = kd.recall_patterns("recent.keep")
    assert len(results) == 1
