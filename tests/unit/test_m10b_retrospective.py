from __future__ import annotations

"""
---
Type: Test
Layer: L4
Domain: D-Governance
Status: ACTIVE
Updated: 2026-03-10
Authority: 4
Keywords: [retrospective, unit-test, governance, lessons, sqlite]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M10b Retrospective ≡ Test
# 内涵 ≝ {Test, M10b, Retrospective}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10bRetrospective)}
# 功能 ⊢ {Test_M10b, M10b_Retrospective, Retrospective_Init}
# =============================================================================


# =============================================================================
# tests/unit/test_m10b_retrospective.py
# Unit tests for RetrospectiveEngine — Phase 10B LOOP workstream
# ≥15 tests covering: entry creation, record, list_recent, search, summary, SQLite
# =============================================================================

import pytest

from organs.D_Governance.organs.retrospective import (
    RetrospectiveEngine,
    RetrospectiveEntry,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def engine(tmp_path) -> RetrospectiveEngine:  # type: ignore[type-arg]
    """Fresh RetrospectiveEngine backed by a temp SQLite database."""
    db = str(tmp_path / "test_retrospective.db")
    return RetrospectiveEngine(db_path=db)


# ---------------------------------------------------------------------------
# RetrospectiveEntry dataclass
# ---------------------------------------------------------------------------


class TestRetrospectiveEntryDataclass:
    def test_entry_has_required_fields(self) -> None:
        entry = RetrospectiveEntry(
            id="test-id",
            iteration_id="iter-1",
            what_worked=["fast CI"],
            what_failed=["slow tests"],
            lessons=["parallelize"],
            recommendations=["use caching"],
            created_at="2026-01-01T00:00:00+00:00",
        )
        assert entry.id == "test-id"
        assert entry.iteration_id == "iter-1"
        assert entry.what_worked == ["fast CI"]
        assert entry.what_failed == ["slow tests"]
        assert entry.lessons == ["parallelize"]
        assert entry.recommendations == ["use caching"]


# ---------------------------------------------------------------------------
# RetrospectiveEngine init
# ---------------------------------------------------------------------------


class TestRetrospectiveEngineInit:
    def test_init_creates_db_file(self, tmp_path) -> None:  # type: ignore[type-arg]
        import os

        db = str(tmp_path / "init_retro.db")
        RetrospectiveEngine(db_path=db)
        assert os.path.exists(db)

    def test_empty_list_on_fresh_instance(self, engine: RetrospectiveEngine) -> None:
        assert engine.list_recent() == []


# ---------------------------------------------------------------------------
# record()
# ---------------------------------------------------------------------------


class TestRecord:
    def test_record_returns_entry(self, engine: RetrospectiveEngine) -> None:
        entry = engine.record(
            iteration_id="iter-001",
            what_worked=["automated tests"],
            what_failed=[],
            lessons=["TDD pays off"],
            recommendations=["continue TDD"],
        )
        assert isinstance(entry, RetrospectiveEntry)

    def test_record_assigns_uuid(self, engine: RetrospectiveEngine) -> None:
        import uuid

        entry = engine.record("iter-002", ["works"], [], ["lesson"], ["rec"])
        uuid.UUID(entry.id)  # raises if invalid

    def test_record_preserves_iteration_id(self, engine: RetrospectiveEngine) -> None:
        entry = engine.record("my-iter-xyz", ["ok"], [], [], [])
        assert entry.iteration_id == "my-iter-xyz"

    def test_record_preserves_all_lists(self, engine: RetrospectiveEngine) -> None:
        entry = engine.record(
            iteration_id="x",
            what_worked=["a", "b"],
            what_failed=["c"],
            lessons=["d", "e"],
            recommendations=["f"],
        )
        assert entry.what_worked == ["a", "b"]
        assert entry.what_failed == ["c"]
        assert entry.lessons == ["d", "e"]
        assert entry.recommendations == ["f"]

    def test_record_sets_created_at(self, engine: RetrospectiveEngine) -> None:
        entry = engine.record("x", [], [], [], [])
        assert entry.created_at


# ---------------------------------------------------------------------------
# get()
# ---------------------------------------------------------------------------


class TestGet:
    def test_get_returns_entry_by_id(self, engine: RetrospectiveEngine) -> None:
        created = engine.record("iter", ["w"], ["f"], ["l"], ["r"])
        fetched = engine.get(created.id)
        assert fetched is not None
        assert fetched.id == created.id

    def test_get_returns_none_for_missing_id(self, engine: RetrospectiveEngine) -> None:
        assert engine.get("nonexistent-id-xyz") is None

    def test_get_round_trips_all_fields(self, engine: RetrospectiveEngine) -> None:
        created = engine.record(
            "iter-rt",
            ["worked_a"],
            ["failed_b"],
            ["lesson_c"],
            ["rec_d"],
        )
        fetched = engine.get(created.id)
        assert fetched is not None
        assert fetched.what_worked == ["worked_a"]
        assert fetched.what_failed == ["failed_b"]
        assert fetched.lessons == ["lesson_c"]
        assert fetched.recommendations == ["rec_d"]


# ---------------------------------------------------------------------------
# list_recent()
# ---------------------------------------------------------------------------


class TestListRecent:
    def test_list_recent_returns_entries(self, engine: RetrospectiveEngine) -> None:
        for i in range(3):
            engine.record(f"iter-{i}", [], [], [], [])
        assert len(engine.list_recent()) == 3

    def test_list_recent_limit_respected(self, engine: RetrospectiveEngine) -> None:
        for i in range(5):
            engine.record(f"iter-{i}", [], [], [], [])
        assert len(engine.list_recent(limit=2)) == 2

    def test_list_recent_newest_first(self, engine: RetrospectiveEngine) -> None:
        ids = [engine.record(f"iter-{i}", [], [], [], []).id for i in range(3)]
        recent = engine.list_recent()
        assert recent[0].id == ids[-1]


# ---------------------------------------------------------------------------
# search()
# ---------------------------------------------------------------------------


class TestSearch:
    def test_search_finds_by_lesson(self, engine: RetrospectiveEngine) -> None:
        engine.record("iter-1", [], [], ["use caching"], [])
        engine.record("iter-2", [], [], ["test everything"], [])
        results = engine.search("caching")
        assert len(results) == 1
        assert results[0].lessons == ["use caching"]

    def test_search_finds_by_recommendation(self, engine: RetrospectiveEngine) -> None:
        engine.record("iter-1", [], [], [], ["refactor the pipeline"])
        results = engine.search("pipeline")
        assert len(results) == 1

    def test_search_finds_by_what_worked(self, engine: RetrospectiveEngine) -> None:
        engine.record("iter-1", ["fast deploys"], [], [], [])
        results = engine.search("deploys")
        assert len(results) == 1

    def test_search_returns_empty_for_no_match(self, engine: RetrospectiveEngine) -> None:
        engine.record("iter-1", [], [], ["unrelated lesson"], [])
        results = engine.search("xyzzy_no_match")
        assert results == []

    def test_search_empty_query_returns_empty(self, engine: RetrospectiveEngine) -> None:
        engine.record("iter-1", [], [], ["something"], [])
        assert engine.search("") == []

    def test_search_case_insensitive(self, engine: RetrospectiveEngine) -> None:
        engine.record("iter-1", [], [], ["TDD is great"], [])
        results = engine.search("tdd")
        assert len(results) >= 1


# ---------------------------------------------------------------------------
# generate_summary()
# ---------------------------------------------------------------------------


class TestGenerateSummary:
    def test_summary_returns_dict(self, engine: RetrospectiveEngine) -> None:
        result = engine.generate_summary()
        assert isinstance(result, dict)

    def test_summary_has_total_key(self, engine: RetrospectiveEngine) -> None:
        engine.record("x", [], [], [], [])
        result = engine.generate_summary()
        assert "total" in result

    def test_summary_has_lessons_key(self, engine: RetrospectiveEngine) -> None:
        result = engine.generate_summary()
        assert "lessons" in result

    def test_summary_has_recommendations_key(self, engine: RetrospectiveEngine) -> None:
        result = engine.generate_summary()
        assert "recommendations" in result

    def test_summary_total_matches_limit(self, engine: RetrospectiveEngine) -> None:
        for i in range(4):
            engine.record(f"iter-{i}", [], [], [f"lesson{i}"], [])
        result = engine.generate_summary(limit=3)
        assert result["total"] == 3

    def test_summary_aggregates_lessons(self, engine: RetrospectiveEngine) -> None:
        engine.record("iter-1", [], [], ["lesson_alpha"], [])
        engine.record("iter-2", [], [], ["lesson_beta"], [])
        result = engine.generate_summary(limit=5)
        lessons = result["lessons"]
        assert "lesson_alpha" in lessons
        assert "lesson_beta" in lessons

    def test_summary_deduplicates_lessons(self, engine: RetrospectiveEngine) -> None:
        for _ in range(3):
            engine.record("iter", [], [], ["same lesson"], [])
        result = engine.generate_summary(limit=10)
        assert result["lessons"].count("same lesson") == 1

    def test_summary_empty_when_no_entries(self, engine: RetrospectiveEngine) -> None:
        result = engine.generate_summary()
        assert result["total"] == 0
        assert result["lessons"] == []


# ---------------------------------------------------------------------------
# SQLite persistence round-trip
# ---------------------------------------------------------------------------


class TestSQLitePersistence:
    def test_new_instance_reads_previous_data(self, tmp_path) -> None:  # type: ignore[type-arg]
        db = str(tmp_path / "persist_retro.db")

        engine1 = RetrospectiveEngine(db_path=db)
        created = engine1.record("iter-persist", ["x"], ["y"], ["z"], ["w"])

        engine2 = RetrospectiveEngine(db_path=db)
        fetched = engine2.get(created.id)
        assert fetched is not None
        assert fetched.lessons == ["z"]
        assert fetched.iteration_id == "iter-persist"
