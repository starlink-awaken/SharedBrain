from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Constraint: "[!!] TEST_DIFF_ANALYZER"
Summary: 'Unit tests for DiffAnalyzer genome comparison and trajectory tracking.'
Tags:
- test
- diff
- evolution
- genesis
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Diff Analyzer ≡ Test
# 内涵 ≝ {Test, Diff, Analyzer}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestDiffAnalyzer)}
# 功能 ⊢ {Test_Diff, Diff_Analyzer, Analyzer_Init}
# =============================================================================



import threading

import pytest

from organs.D_Genesis.organs.diff_analyzer import (
    DiffAnalyzer,
    EvolutionTrajectory,
)

# ---------------------------------------------------------------------------
# Version management
# ---------------------------------------------------------------------------


class TestVersionManagement:
    def test_register_version(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1})
        assert da.get_version("v1") == {"a": 1}

    def test_get_version(self):
        da = DiffAnalyzer()
        assert da.get_version("missing") is None
        da.register_version("v1", {"x": 10})
        assert da.get_version("v1") == {"x": 10}

    def test_list_versions(self):
        da = DiffAnalyzer()
        da.register_version("v1", {})
        da.register_version("v2", {})
        da.register_version("v3", {})
        assert da.list_versions() == ["v1", "v2", "v3"]

    def test_register_preserves_order(self):
        da = DiffAnalyzer()
        da.register_version("b", {})
        da.register_version("a", {})
        assert da.list_versions() == ["b", "a"]


# ---------------------------------------------------------------------------
# Diff operations
# ---------------------------------------------------------------------------


class TestDiffOperations:
    def test_diff_addition(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1})
        da.register_version("v2", {"a": 1, "b": 2})
        d = da.diff("v1", "v2")
        assert d.added == ["b"]
        assert d.removed == []
        assert d.modified == []

    def test_diff_removal(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1, "b": 2})
        da.register_version("v2", {"a": 1})
        d = da.diff("v1", "v2")
        assert d.added == []
        assert d.removed == ["b"]
        assert d.modified == []

    def test_diff_modification(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1, "b": 2})
        da.register_version("v2", {"a": 1, "b": 99})
        d = da.diff("v1", "v2")
        assert d.added == []
        assert d.removed == []
        assert len(d.modified) == 1
        assert d.modified[0] == {"key": "b", "old": 2, "new": 99}

    def test_diff_nested_dicts(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"cfg": {"x": 1}})
        da.register_version("v2", {"cfg": {"x": 2}})
        d = da.diff("v1", "v2")
        assert len(d.modified) == 1
        assert d.modified[0]["key"] == "cfg"
        assert d.modified[0]["old"] == {"x": 1}
        assert d.modified[0]["new"] == {"x": 2}

    def test_diff_identical(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1, "b": 2})
        da.register_version("v2", {"a": 1, "b": 2})
        d = da.diff("v1", "v2")
        assert d.added == []
        assert d.removed == []
        assert d.modified == []
        assert d.total_changes == 0

    def test_diff_dicts_no_versions(self):
        da = DiffAnalyzer()
        d = da.diff_dicts({"a": 1}, {"a": 2, "b": 3}, label_a="old", label_b="new")
        assert d.version_a == "old"
        assert d.version_b == "new"
        assert d.added == ["b"]
        assert len(d.modified) == 1

    def test_diff_unknown_version_raises(self):
        da = DiffAnalyzer()
        da.register_version("v1", {})
        with pytest.raises(KeyError, match="Version not found"):
            da.diff("v1", "v_missing")


# ---------------------------------------------------------------------------
# Trajectory
# ---------------------------------------------------------------------------


class TestTrajectory:
    def test_trajectory_multiple_versions(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1})
        da.register_version("v2", {"a": 1, "b": 2})
        da.register_version("v3", {"a": 1, "b": 2, "c": 3})
        traj = da.get_trajectory()
        assert isinstance(traj, EvolutionTrajectory)
        assert traj.lineage == ["v1", "v2", "v3"]
        assert len(traj.diffs) == 2
        assert traj.total_additions == 2
        assert traj.total_removals == 0

    def test_evolution_rate(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1})
        da.register_version("v2", {"a": 1, "b": 2})  # +1
        da.register_version("v3", {"a": 1, "b": 2, "c": 3})  # +1
        rate = da.get_evolution_rate()
        assert rate == 1.0  # 2 changes over 2 transitions

    def test_empty_trajectory(self):
        da = DiffAnalyzer()
        traj = da.get_trajectory()
        assert traj.evolution_rate == 0.0
        assert traj.diffs == []


# ---------------------------------------------------------------------------
# Trend detection
# ---------------------------------------------------------------------------


class TestTrends:
    def test_detect_trends_accelerating(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1})
        da.register_version("v2", {"a": 1, "b": 2})  # 1 change
        da.register_version("v3", {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5})  # 3 changes
        result = da.detect_trends()
        assert result["trend"] == "accelerating"

    def test_detect_trends_stable(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1})
        da.register_version("v2", {"a": 2})  # 1 mod
        da.register_version("v3", {"a": 3})  # 1 mod
        result = da.detect_trends()
        assert result["trend"] == "stable"

    def test_detect_trends_insufficient_data(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1})
        result = da.detect_trends()
        assert result["trend"] == "insufficient_data"


# ---------------------------------------------------------------------------
# Analysis — stable / volatile genes
# ---------------------------------------------------------------------------


class TestGeneAnalysis:
    def test_find_stable_genes(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"stable": 1, "volatile": 10})
        da.register_version("v2", {"stable": 1, "volatile": 20})
        da.register_version("v3", {"stable": 1, "volatile": 30})
        assert "stable" in da.find_stable_genes()
        assert "volatile" not in da.find_stable_genes()

    def test_find_volatile_genes(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1, "b": 10})
        da.register_version("v2", {"a": 2, "b": 20})
        da.register_version("v3", {"a": 3, "b": 30})
        volatile = da.find_volatile_genes()
        assert "a" in volatile
        assert "b" in volatile

    def test_stable_genes_empty_when_no_diffs(self):
        da = DiffAnalyzer()
        assert da.find_stable_genes() == []


# ---------------------------------------------------------------------------
# Summarize
# ---------------------------------------------------------------------------


class TestSummarize:
    def test_summarize(self):
        da = DiffAnalyzer()
        da.register_version("v1", {"a": 1})
        da.register_version("v2", {"a": 2, "b": 3})
        s = da.summarize()
        assert s["version_count"] == 2
        assert s["total_diffs"] == 1
        assert s["total_additions"] == 1
        assert s["total_modifications"] == 1
        assert isinstance(s["stable_genes"], list)
        assert isinstance(s["volatile_genes"], list)


# ---------------------------------------------------------------------------
# Thread safety
# ---------------------------------------------------------------------------


class TestThreadSafety:
    def test_thread_safety(self):
        da = DiffAnalyzer()
        errors: list[Exception] = []

        def writer(idx: int) -> None:
            try:
                for i in range(30):
                    da.register_version(f"w{idx}_v{i}", {"a": i, "b": idx})
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        def reader() -> None:
            try:
                for _ in range(30):
                    _ = da.list_versions()
                    _ = da.get_trajectory()
                    _ = da.summarize()
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=writer, args=(i,)) for i in range(4)]
        threads += [threading.Thread(target=reader) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=15)
        assert not errors, f"Thread errors: {errors}"
