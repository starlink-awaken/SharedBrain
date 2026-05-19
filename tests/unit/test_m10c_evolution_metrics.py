from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Feature: M10C-3 EvolutionMetrics
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M10c Evolution Metrics ≡ Test
# 内涵 ≝ {Test, M10c, Evolution, Metrics}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10cEvolutionMetrics)}
# 功能 ⊢ {Test_M10c, M10c_Evolution, Evolution_Init}
# =============================================================================



from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]

from organs.D_Governance.organs.evolution_metrics import EvolutionMetrics, EvolutionSnapshot

# ---------------------------------------------------------------------------
# EvolutionSnapshot dataclass
# ---------------------------------------------------------------------------


class TestEvolutionSnapshotDataclass:
    def test_snapshot_has_id(self):
        s = EvolutionSnapshot(
            id="s1",
            snapshot_at="2026-01-01T00:00:00+00:00",
            archetype_count=3,
            knowledge_entries=10,
            gate_reviews_passed=4,
            gate_reviews_total=5,
            success_rate=0.8,
            cognitive_loop_iterations=2,
            adr_count=7,
            freshness_avg=0.9,
        )
        assert s.id == "s1"

    def test_snapshot_has_archetype_count(self):
        s = EvolutionSnapshot(
            id="s2",
            snapshot_at="2026-01-01T00:00:00+00:00",
            archetype_count=6,
            knowledge_entries=0,
            gate_reviews_passed=0,
            gate_reviews_total=0,
            success_rate=0.0,
            cognitive_loop_iterations=0,
            adr_count=0,
            freshness_avg=0.0,
        )
        assert s.archetype_count == 6

    def test_snapshot_success_rate_field(self):
        s = EvolutionSnapshot(
            id="s3",
            snapshot_at="2026-01-01T00:00:00+00:00",
            archetype_count=2,
            knowledge_entries=5,
            gate_reviews_passed=3,
            gate_reviews_total=4,
            success_rate=0.75,
            cognitive_loop_iterations=1,
            adr_count=2,
            freshness_avg=0.5,
        )
        assert s.success_rate == pytest.approx(0.75)

    def test_to_dict_returns_dict(self):
        s = EvolutionSnapshot(
            id="s4",
            snapshot_at="2026-01-01T00:00:00+00:00",
            archetype_count=1,
            knowledge_entries=1,
            gate_reviews_passed=1,
            gate_reviews_total=1,
            success_rate=1.0,
            cognitive_loop_iterations=1,
            adr_count=1,
            freshness_avg=1.0,
        )
        d = s.to_dict()
        assert isinstance(d, dict)
        assert d["id"] == "s4"
        assert d["success_rate"] == pytest.approx(1.0)

    def test_to_dict_has_all_fields(self):
        s = EvolutionSnapshot(
            id="s5",
            snapshot_at="now",
            archetype_count=0,
            knowledge_entries=0,
            gate_reviews_passed=0,
            gate_reviews_total=0,
            success_rate=0.0,
            cognitive_loop_iterations=0,
            adr_count=0,
            freshness_avg=0.0,
        )
        d = s.to_dict()
        expected_keys = {
            "id",
            "snapshot_at",
            "archetype_count",
            "knowledge_entries",
            "gate_reviews_passed",
            "gate_reviews_total",
            "success_rate",
            "cognitive_loop_iterations",
            "adr_count",
            "freshness_avg",
        }
        assert expected_keys.issubset(d.keys())


# ---------------------------------------------------------------------------
# EvolutionMetrics core
# ---------------------------------------------------------------------------


@pytest.fixture()
def em(tmp_path):
    """EvolutionMetrics with a temp DB path."""
    db = str(tmp_path / "evolution.db")
    return EvolutionMetrics(db_path=db)


class TestEvolutionMetricsTakeSnapshot:
    def test_take_snapshot_returns_evolution_snapshot(self, em):
        snap = em.take_snapshot()
        assert isinstance(snap, EvolutionSnapshot)

    def test_snapshot_has_uuid_id(self, em):
        snap = em.take_snapshot()
        assert len(snap.id) > 0

    def test_snapshot_has_timestamp(self, em):
        snap = em.take_snapshot()
        assert snap.snapshot_at != ""

    def test_archetype_count_is_int(self, em):
        snap = em.take_snapshot()
        assert isinstance(snap.archetype_count, int)
        assert snap.archetype_count >= 0

    def test_knowledge_entries_is_int(self, em):
        snap = em.take_snapshot()
        assert isinstance(snap.knowledge_entries, int)

    def test_gate_reviews_total_is_int(self, em):
        snap = em.take_snapshot()
        assert isinstance(snap.gate_reviews_total, int)

    def test_success_rate_in_range(self, em):
        snap = em.take_snapshot()
        assert 0.0 <= snap.success_rate <= 1.0

    def test_cognitive_loop_iterations_is_int(self, em):
        snap = em.take_snapshot()
        assert isinstance(snap.cognitive_loop_iterations, int)

    def test_adr_count_is_int(self, em):
        snap = em.take_snapshot()
        assert isinstance(snap.adr_count, int)

    def test_freshness_avg_is_float(self, em):
        snap = em.take_snapshot()
        assert isinstance(snap.freshness_avg, float)


# ---------------------------------------------------------------------------
# get_snapshots
# ---------------------------------------------------------------------------


class TestGetSnapshots:
    def test_get_snapshots_returns_list(self, em):
        em.take_snapshot()
        result = em.get_snapshots()
        assert isinstance(result, list)

    def test_get_snapshots_respects_limit(self, em):
        for _ in range(5):
            em.take_snapshot()
        result = em.get_snapshots(limit=3)
        assert len(result) == 3

    def test_get_snapshots_newest_first(self, em):
        em.take_snapshot()
        em.take_snapshot()
        result = em.get_snapshots(limit=2)
        # Newest should be first
        assert result[0].snapshot_at >= result[1].snapshot_at

    def test_get_snapshots_empty_returns_list(self, em):
        result = em.get_snapshots()
        assert isinstance(result, list)


# ---------------------------------------------------------------------------
# get_latest
# ---------------------------------------------------------------------------


class TestGetLatest:
    def test_get_latest_none_when_empty(self, em):
        assert em.get_latest() is None

    def test_get_latest_returns_snapshot_after_take(self, em):
        em.take_snapshot()
        latest = em.get_latest()
        assert latest is not None
        assert isinstance(latest, EvolutionSnapshot)

    def test_get_latest_is_most_recent(self, em):
        em.take_snapshot()
        s2 = em.take_snapshot()
        latest = em.get_latest()
        assert latest is not None
        assert latest.id == s2.id


# ---------------------------------------------------------------------------
# compute_growth_rate
# ---------------------------------------------------------------------------


class TestComputeGrowthRate:
    def test_returns_dict(self, em):
        result = em.compute_growth_rate()
        assert isinstance(result, dict)

    def test_has_three_keys(self, em):
        result = em.compute_growth_rate()
        assert "knowledge_growth" in result
        assert "adr_growth" in result
        assert "success_trend" in result

    def test_zero_when_fewer_than_two_snapshots(self, em):
        em.take_snapshot()
        result = em.compute_growth_rate()
        assert result["knowledge_growth"] == 0.0
        assert result["adr_growth"] == 0.0
        assert result["success_trend"] == 0.0

    def test_computes_delta_for_two_snapshots(self, em):
        em.take_snapshot()
        em.take_snapshot()
        result = em.compute_growth_rate()
        # Delta should be numeric
        assert isinstance(result["knowledge_growth"], float)
        assert isinstance(result["adr_growth"], float)


# ---------------------------------------------------------------------------
# SQLite persistence round-trip
# ---------------------------------------------------------------------------


class TestSQLitePersistence:
    def test_snapshot_persists_across_instances(self, tmp_path):
        db = str(tmp_path / "evo.db")
        em1 = EvolutionMetrics(db_path=db)
        snap = em1.take_snapshot()

        em2 = EvolutionMetrics(db_path=db)
        latest = em2.get_latest()
        assert latest is not None
        assert latest.id == snap.id

    def test_multiple_snapshots_persist(self, tmp_path):
        db = str(tmp_path / "evo2.db")
        em1 = EvolutionMetrics(db_path=db)
        for _ in range(3):
            em1.take_snapshot()

        em2 = EvolutionMetrics(db_path=db)
        snapshots = em2.get_snapshots(limit=10)
        assert len(snapshots) == 3


# ---------------------------------------------------------------------------
# summary()
# ---------------------------------------------------------------------------


class TestSummary:
    def test_summary_returns_dict(self, em):
        result = em.summary()
        assert isinstance(result, dict)

    def test_summary_has_available_key(self, em):
        result = em.summary()
        assert "available" in result

    def test_summary_false_when_no_snapshots(self, em):
        result = em.summary()
        assert result["available"] is False

    def test_summary_true_after_snapshot(self, em):
        em.take_snapshot()
        result = em.summary()
        assert result["available"] is True

    def test_summary_has_archetypes(self, em):
        em.take_snapshot()
        result = em.summary()
        assert "archetypes" in result

    def test_summary_has_adrs(self, em):
        em.take_snapshot()
        result = em.summary()
        assert "adrs" in result

    def test_summary_has_success_rate_pct(self, em):
        em.take_snapshot()
        result = em.summary()
        assert "success_rate_pct" in result

    def test_summary_has_knowledge_growth(self, em):
        em.take_snapshot()
        result = em.summary()
        assert "knowledge_growth" in result


# ---------------------------------------------------------------------------
# Graceful degradation: works even when subsystems offline
# ---------------------------------------------------------------------------


class TestGracefulDegradation:
    def test_collect_archetype_count_fallback(self, em):
        """_collect_archetype_count never raises."""
        count = em._collect_archetype_count()
        assert isinstance(count, int)

    def test_collect_knowledge_entries_fallback(self, em):
        count = em._collect_knowledge_entries()
        assert isinstance(count, int)

    def test_collect_gate_reviews_fallback(self, em):
        passed, total = em._collect_gate_reviews()
        assert isinstance(passed, int)
        assert isinstance(total, int)

    def test_collect_cognitive_loop_fallback(self, em):
        iters = em._collect_cognitive_loop_iterations()
        assert isinstance(iters, int)

    def test_collect_adr_count_fallback(self, em):
        count = em._collect_adr_count()
        assert isinstance(count, int)

    def test_collect_freshness_avg_fallback(self, em):
        avg = em._collect_freshness_avg()
        assert isinstance(avg, float)


# ---------------------------------------------------------------------------
# D_Governance __init__ exports
# ---------------------------------------------------------------------------


class TestInitExports:
    def test_evolution_metrics_exported(self):
        from organs.D_Governance.organs import EvolutionMetrics as EM  # noqa: PLC0415

        assert EM is not None

    def test_evolution_snapshot_exported(self):
        from organs.D_Governance.organs import EvolutionSnapshot as ES  # noqa: PLC0415

        assert ES is not None
