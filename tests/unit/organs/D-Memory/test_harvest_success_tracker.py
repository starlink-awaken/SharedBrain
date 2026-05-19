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
# Test Harvest Success Tracker ≡ Test
# 内涵 ≝ {Test, Harvest, Success, Tracker}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestHarvestSuccessTracker)}
# 功能 ⊢ {Test_Harvest, Harvest_Success, Success_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# ---

import pytest

from organs.D_Memory.organs.harvest_success_tracker import (
    HarvestAttempt,
    HarvestSuccessTracker,
)


def _attempt(
    aid: str = "a1",
    source: str = "web",
    success: bool = True,
    items: int = 10,
    ts: float = 1.0,
    dur: float = 100.0,
    error: str | None = None,
) -> HarvestAttempt:
    return HarvestAttempt(
        attempt_id=aid,
        source=source,
        target="memory",
        success=success,
        items_harvested=items,
        error=error,
        timestamp=ts,
        duration_ms=dur,
    )


@pytest.fixture()
def tracker() -> HarvestSuccessTracker:
    t = HarvestSuccessTracker()
    t.record_attempt(_attempt("a1", "web", True, 10, 1.0, 100))
    t.record_attempt(_attempt("a2", "web", False, 0, 2.0, 200, error="timeout"))
    t.record_attempt(_attempt("a5", "web", False, 0, 2.5, 150, error="refused"))
    t.record_attempt(_attempt("a3", "api", True, 20, 3.0, 50))
    t.record_attempt(_attempt("a4", "api", True, 15, 4.0, 60))
    return t


class TestSuccessRate:
    def test_overall(self, tracker: HarvestSuccessTracker) -> None:
        assert abs(tracker.get_success_rate() - 3 / 5) < 1e-9

    def test_by_source(self, tracker: HarvestSuccessTracker) -> None:
        assert abs(tracker.get_success_rate("api") - 1.0) < 1e-9
        assert abs(tracker.get_success_rate("web") - 1 / 3) < 1e-9

    def test_empty(self) -> None:
        assert HarvestSuccessTracker().get_success_rate() == 0.0


class TestTotalHarvested:
    def test_overall(self, tracker: HarvestSuccessTracker) -> None:
        assert tracker.get_total_harvested() == 45  # 10+0+0+20+15

    def test_by_source(self, tracker: HarvestSuccessTracker) -> None:
        assert tracker.get_total_harvested("api") == 35


class TestFailingSources:
    def test_web_failing(self, tracker: HarvestSuccessTracker) -> None:
        assert "web" in tracker.get_failing_sources()

    def test_api_not_failing(self, tracker: HarvestSuccessTracker) -> None:
        assert "api" not in tracker.get_failing_sources()


class TestAvgDuration:
    def test_overall(self, tracker: HarvestSuccessTracker) -> None:
        avg = tracker.get_avg_duration()
        assert abs(avg - (100 + 200 + 150 + 50 + 60) / 5) < 1e-9

    def test_by_source(self, tracker: HarvestSuccessTracker) -> None:
        assert abs(tracker.get_avg_duration("api") - 55.0) < 1e-9
        assert abs(tracker.get_avg_duration("web") - 150.0) < 1e-9


class TestRecentAttempts:
    def test_returns_most_recent(self, tracker: HarvestSuccessTracker) -> None:
        recent = tracker.get_recent_attempts(2)
        assert len(recent) == 2
        assert recent[0].attempt_id == "a4"  # ts=4.0 is latest


class TestSourceStats:
    def test_keys_present(self, tracker: HarvestSuccessTracker) -> None:
        stats = tracker.get_source_stats()
        assert "web" in stats
        assert "api" in stats
        assert stats["web"]["total_attempts"] == 3
        assert stats["api"]["total_attempts"] == 2
        assert stats["api"]["success_rate"] == 1.0


class TestTrend:
    def test_improving(self) -> None:
        t = HarvestSuccessTracker()
        for i in range(10):
            t.record_attempt(_attempt(f"a{i}", "src", success=(i >= 5), ts=float(i)))
        assert t.get_trend("src") == "improving"

    def test_degrading(self) -> None:
        t = HarvestSuccessTracker()
        for i in range(10):
            t.record_attempt(_attempt(f"a{i}", "src", success=(i < 5), ts=float(i)))
        assert t.get_trend("src") == "degrading"

    def test_stable(self) -> None:
        t = HarvestSuccessTracker()
        for i in range(10):
            t.record_attempt(_attempt(f"a{i}", "src", success=True, ts=float(i)))
        assert t.get_trend("src") == "stable"

    def test_single_attempt(self) -> None:
        t = HarvestSuccessTracker()
        t.record_attempt(_attempt("a1", "src"))
        assert t.get_trend("src") == "stable"
