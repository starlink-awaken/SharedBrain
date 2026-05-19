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
# Test Burndown Engine ≡ Test
# 内涵 ≝ {Test, Burndown, Engine}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestBurndownEngine)}
# 功能 ⊢ {Test_Burndown, Burndown_Engine, Engine_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import time

import pytest

from organs.D_Execution.organs.engine.burndown_engine import (
    BurndownEngine,
    SprintData,
    WorkItem,
)


@pytest.fixture
def eng() -> BurndownEngine:
    return BurndownEngine()


def _now() -> float:
    return time.time()


class TestCreateSprint:
    def test_create(self, eng: BurndownEngine) -> None:
        s = eng.create_sprint("s1", 20.0, 100.0, 200.0)
        assert isinstance(s, SprintData)
        assert s.sprint_id == "s1"
        assert s.total_points == 20.0

    def test_missing_sprint_raises(self, eng: BurndownEngine) -> None:
        with pytest.raises(KeyError):
            eng.get_remaining_points("nope")


class TestItems:
    def test_add_and_complete(self, eng: BurndownEngine) -> None:
        eng.create_sprint("s1", 10.0, 100.0, 200.0)
        eng.add_item("s1", WorkItem(item_id="i1", points=3.0))
        eng.complete_item("s1", "i1")
        assert eng.get_remaining_points("s1") == 7.0

    def test_complete_missing_raises(self, eng: BurndownEngine) -> None:
        eng.create_sprint("s1", 10.0, 100.0, 200.0)
        with pytest.raises(KeyError):
            eng.complete_item("s1", "ghost")


class TestRemainingPoints:
    def test_no_completions(self, eng: BurndownEngine) -> None:
        eng.create_sprint("s1", 15.0, 0.0, 100.0)
        assert eng.get_remaining_points("s1") == 15.0

    def test_partial_completions(self, eng: BurndownEngine) -> None:
        eng.create_sprint("s1", 20.0, 0.0, 100.0)
        eng.add_item("s1", WorkItem("a", 5.0))
        eng.add_item("s1", WorkItem("b", 3.0))
        eng.complete_item("s1", "a")
        assert eng.get_remaining_points("s1") == 15.0


class TestVelocity:
    def test_zero_when_nothing_done(self, eng: BurndownEngine) -> None:
        eng.create_sprint("s1", 10.0, _now(), _now() + 1000)
        assert eng.get_velocity("s1") == 0.0

    def test_positive_velocity(self, eng: BurndownEngine) -> None:
        base = _now() - 100
        eng.create_sprint("s1", 10.0, base, base + 1000)
        item = WorkItem("a", 5.0, completed=True, completed_at=base + 50)
        eng.add_item("s1", item)
        v = eng.get_velocity("s1")
        assert v > 0


class TestIdealBurndown:
    def test_ideal_points_count(self, eng: BurndownEngine) -> None:
        eng.create_sprint("s1", 10.0, 0.0, 100.0)
        pts = eng.get_ideal_burndown("s1", points=5)
        assert len(pts) == 6
        assert pts[0] == (0.0, 10.0)
        assert pts[-1] == pytest.approx((100.0, 0.0))

    def test_ideal_decreasing(self, eng: BurndownEngine) -> None:
        eng.create_sprint("s1", 20.0, 0.0, 100.0)
        pts = eng.get_ideal_burndown("s1")
        for i in range(1, len(pts)):
            assert pts[i][1] <= pts[i - 1][1]


class TestActualBurndown:
    def test_actual_starts_at_total(self, eng: BurndownEngine) -> None:
        eng.create_sprint("s1", 10.0, 0.0, 100.0)
        pts = eng.get_actual_burndown("s1")
        assert pts[0] == (0.0, 10.0)

    def test_actual_reflects_completions(self, eng: BurndownEngine) -> None:
        eng.create_sprint("s1", 10.0, 0.0, 100.0)
        eng.add_item("s1", WorkItem("a", 4.0, completed=True, completed_at=30.0))
        eng.add_item("s1", WorkItem("b", 3.0, completed=True, completed_at=60.0))
        pts = eng.get_actual_burndown("s1")
        assert len(pts) == 3
        assert pts[-1][1] == 3.0


class TestOnTrack:
    def test_on_track_true(self, eng: BurndownEngine) -> None:
        now = _now()
        eng.create_sprint("s1", 10.0, now - 50, now + 950)
        eng.add_item("s1", WorkItem("a", 5.0, completed=True, completed_at=now - 10))
        assert eng.is_on_track("s1") is True

    def test_on_track_false(self, eng: BurndownEngine) -> None:
        now = _now()
        eng.create_sprint("s1", 100.0, now - 900, now + 100)
        assert eng.is_on_track("s1") is False


class TestPredictCompletion:
    def test_none_when_no_velocity(self, eng: BurndownEngine) -> None:
        eng.create_sprint("s1", 10.0, _now(), _now() + 1000)
        assert eng.predict_completion("s1") is None

    def test_returns_future_time(self, eng: BurndownEngine) -> None:
        base = _now() - 100
        eng.create_sprint("s1", 10.0, base, base + 1000)
        eng.add_item("s1", WorkItem("a", 5.0, completed=True, completed_at=base + 50))
        result = eng.predict_completion("s1")
        assert result is not None
        assert result > _now()
