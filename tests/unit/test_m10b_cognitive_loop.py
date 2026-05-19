from __future__ import annotations

"""
---
Type: Test
Layer: L4
Domain: D-Governance
Status: ACTIVE
Updated: 2026-03-10
Authority: 4
Keywords: [cognitive-loop, unit-test, governance, observe, think, act, learn]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M10b Cognitive Loop ≡ Test
# 内涵 ≝ {Test, M10b, Cognitive, Loop}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10bCognitiveLoop)}
# 功能 ⊢ {Test_M10b, M10b_Cognitive, Cognitive_Init}
# =============================================================================


# =============================================================================
# tests/unit/test_m10b_cognitive_loop.py
# Unit tests for CognitiveLoop — Phase 10B LOOP workstream
# ≥20 tests covering: enum, init, phases, history, reset, concurrency, SQLite
# =============================================================================

import threading

import pytest

from organs.D_Governance.organs.cognitive_loop import (
    CognitiveLoop,
    CognitiveLoopPhase,
    LoopIteration,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def loop(tmp_path) -> CognitiveLoop:  # type: ignore[type-arg]
    """Fresh CognitiveLoop backed by a temp SQLite database."""
    db = str(tmp_path / "test_cognitive_loop.db")
    return CognitiveLoop(db_path=db)


# ---------------------------------------------------------------------------
# CognitiveLoopPhase enum
# ---------------------------------------------------------------------------


class TestCognitiveLoopPhaseEnum:
    def test_observe_value(self) -> None:
        assert CognitiveLoopPhase.OBSERVE.value == "observe"

    def test_think_value(self) -> None:
        assert CognitiveLoopPhase.THINK.value == "think"

    def test_act_value(self) -> None:
        assert CognitiveLoopPhase.ACT.value == "act"

    def test_learn_value(self) -> None:
        assert CognitiveLoopPhase.LEARN.value == "learn"

    def test_enum_has_four_members(self) -> None:
        assert len(CognitiveLoopPhase) == 4

    def test_enum_is_str_subclass(self) -> None:
        assert isinstance(CognitiveLoopPhase.OBSERVE, str)

    def test_round_trip_from_string(self) -> None:
        assert CognitiveLoopPhase("observe") is CognitiveLoopPhase.OBSERVE
        assert CognitiveLoopPhase("learn") is CognitiveLoopPhase.LEARN


# ---------------------------------------------------------------------------
# CognitiveLoop init
# ---------------------------------------------------------------------------


class TestCognitiveLoopInit:
    def test_init_creates_db_file(self, tmp_path) -> None:  # type: ignore[type-arg]
        db = str(tmp_path / "init_test.db")
        CognitiveLoop(db_path=db)
        import os

        assert os.path.exists(db)

    def test_default_phase_is_observe(self, loop: CognitiveLoop) -> None:
        assert loop.get_current_phase() is CognitiveLoopPhase.OBSERVE

    def test_history_empty_on_fresh_instance(self, loop: CognitiveLoop) -> None:
        assert loop.get_history() == []


# ---------------------------------------------------------------------------
# run_iteration — LoopIteration shape
# ---------------------------------------------------------------------------


class TestRunIteration:
    def test_returns_loop_iteration(self, loop: CognitiveLoop) -> None:
        result = loop.run_iteration({"problem_type": "architecture"})
        assert isinstance(result, LoopIteration)

    def test_iteration_has_uuid_id(self, loop: CognitiveLoop) -> None:
        import uuid

        result = loop.run_iteration({})
        uuid.UUID(result.id)  # raises ValueError if invalid

    def test_iteration_phase_is_learn(self, loop: CognitiveLoop) -> None:
        """Last completed phase should be LEARN."""
        result = loop.run_iteration({})
        assert result.phase is CognitiveLoopPhase.LEARN

    def test_inputs_preserved_in_result(self, loop: CognitiveLoop) -> None:
        context = {"problem_type": "security", "alert_count": 3}
        result = loop.run_iteration(context)
        assert result.inputs["problem_type"] == "security"
        assert result.inputs["alert_count"] == 3

    def test_outputs_has_four_phase_keys(self, loop: CognitiveLoop) -> None:
        result = loop.run_iteration({})
        for phase_key in ("observe", "think", "act", "learn"):
            assert phase_key in result.outputs

    def test_observe_output_mirrors_context(self, loop: CognitiveLoop) -> None:
        result = loop.run_iteration({"foo": "bar"})
        assert result.outputs["observe"]["foo"] == "bar"

    def test_think_output_has_recommended_mode(self, loop: CognitiveLoop) -> None:
        result = loop.run_iteration({"problem_type": "architecture"})
        assert "recommended_mode" in result.outputs["think"]

    def test_act_output_has_action_key(self, loop: CognitiveLoop) -> None:
        result = loop.run_iteration({})
        assert "action" in result.outputs["act"]

    def test_learn_output_has_retrospective_key(self, loop: CognitiveLoop) -> None:
        result = loop.run_iteration({})
        assert "retrospective_id" in result.outputs["learn"]

    def test_duration_ms_positive(self, loop: CognitiveLoop) -> None:
        result = loop.run_iteration({})
        assert result.duration_ms is not None
        assert result.duration_ms >= 0

    def test_started_and_completed_at_set(self, loop: CognitiveLoop) -> None:
        result = loop.run_iteration({})
        assert result.started_at
        assert result.completed_at

    def test_multiple_iterations_unique_ids(self, loop: CognitiveLoop) -> None:
        ids = {loop.run_iteration({}).id for _ in range(5)}
        assert len(ids) == 5


# ---------------------------------------------------------------------------
# Phase after iteration — loop returns to OBSERVE
# ---------------------------------------------------------------------------


class TestPhaseTransitions:
    def test_returns_to_observe_after_iteration(self, loop: CognitiveLoop) -> None:
        loop.run_iteration({})
        assert loop.get_current_phase() is CognitiveLoopPhase.OBSERVE


# ---------------------------------------------------------------------------
# get_history
# ---------------------------------------------------------------------------


class TestGetHistory:
    def test_history_grows_with_iterations(self, loop: CognitiveLoop) -> None:
        for _ in range(3):
            loop.run_iteration({})
        assert len(loop.get_history()) == 3

    def test_history_limit_respected(self, loop: CognitiveLoop) -> None:
        for _ in range(5):
            loop.run_iteration({})
        assert len(loop.get_history(limit=2)) == 2

    def test_history_ordered_newest_first(self, loop: CognitiveLoop) -> None:
        ids = [loop.run_iteration({}).id for _ in range(3)]
        history = loop.get_history()
        # newest iteration has the last id created
        assert history[0].id == ids[-1]

    def test_history_default_limit_10(self, loop: CognitiveLoop) -> None:
        for _ in range(15):
            loop.run_iteration({})
        assert len(loop.get_history()) == 10


# ---------------------------------------------------------------------------
# reset
# ---------------------------------------------------------------------------


class TestReset:
    def test_reset_returns_to_observe(self, loop: CognitiveLoop) -> None:
        loop.run_iteration({})
        loop.reset()
        assert loop.get_current_phase() is CognitiveLoopPhase.OBSERVE

    def test_reset_does_not_clear_history(self, loop: CognitiveLoop) -> None:
        loop.run_iteration({})
        loop.run_iteration({})
        loop.reset()
        assert len(loop.get_history()) == 2


# ---------------------------------------------------------------------------
# Concurrent safety (threading.Lock)
# ---------------------------------------------------------------------------


class TestConcurrencySafety:
    def test_concurrent_iterations_no_error(self, tmp_path) -> None:  # type: ignore[type-arg]
        db = str(tmp_path / "concurrent.db")
        loop = CognitiveLoop(db_path=db)
        errors: list[Exception] = []

        def worker() -> None:
            try:
                loop.run_iteration({"thread": threading.current_thread().name})
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=worker) for _ in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert errors == [], f"Concurrent errors: {errors}"
        assert len(loop.get_history(limit=100)) == 6


# ---------------------------------------------------------------------------
# SQLite persistence (new instance reads previous data)
# ---------------------------------------------------------------------------


class TestSQLitePersistence:
    def test_new_instance_reads_previous_iterations(self, tmp_path) -> None:  # type: ignore[type-arg]
        db = str(tmp_path / "persist.db")

        loop1 = CognitiveLoop(db_path=db)
        it = loop1.run_iteration({"source": "first_instance"})
        first_id = it.id

        loop2 = CognitiveLoop(db_path=db)
        history = loop2.get_history()
        assert len(history) >= 1
        ids = [h.id for h in history]
        assert first_id in ids
