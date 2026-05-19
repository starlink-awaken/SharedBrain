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
# Test Harvest Scheduler ≡ Test
# 内涵 ≝ {Test, Harvest, Scheduler}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHarvestScheduler)}
# 功能 ⊢ {Test_Harvest, Harvest_Scheduler, Scheduler_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""Tests for HarvestScheduler."""

import threading
import time

import pytest

from organs.D_Harvest.organs.harvest_scheduler import (
    HarvestResult,
    HarvestScheduler,
)


@pytest.fixture()
def scheduler() -> HarvestScheduler:
    return HarvestScheduler()


# ── Scheduling ──────────────────────────────────────────────────


class TestScheduling:
    def test_schedule_once(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("file", "/data/notes.md", schedule="once")
        assert job.schedule == "once"
        assert job.status == "scheduled"
        assert job.next_run is not None
        assert job.interval_seconds is None

    def test_schedule_interval(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("directory", "/data/", schedule="interval", interval=120.0)
        assert job.schedule == "interval"
        assert job.interval_seconds == 120.0
        assert job.next_run is not None

    def test_schedule_interval_default(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("directory", "/data/", schedule="interval")
        assert job.interval_seconds == HarvestScheduler.DEFAULT_INTERVAL

    def test_schedule_event(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("api", "commit-hook", schedule="event")
        assert job.schedule == "event"
        assert job.event_trigger == "commit-hook"
        assert job.next_run is None


# ── Lifecycle ───────────────────────────────────────────────────


class TestLifecycle:
    def test_cancel_job(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("file", "/a.txt")
        assert scheduler.cancel(job.job_id) is True
        assert scheduler.get_job(job.job_id).status == "completed"

    def test_cancel_nonexistent(self, scheduler: HarvestScheduler) -> None:
        assert scheduler.cancel("no-such-id") is False

    def test_pause_resume_job(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("file", "/b.txt")
        assert scheduler.pause(job.job_id) is True
        assert scheduler.get_job(job.job_id).status == "paused"

        assert scheduler.resume(job.job_id) is True
        assert scheduler.get_job(job.job_id).status == "scheduled"

    def test_pause_non_scheduled(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("file", "/c.txt")
        scheduler.cancel(job.job_id)
        assert scheduler.pause(job.job_id) is False

    def test_resume_non_paused(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("file", "/d.txt")
        assert scheduler.resume(job.job_id) is False


# ── is_due ──────────────────────────────────────────────────────


class TestIsDue:
    def test_is_due_once_never_run(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("file", "/x.txt", schedule="once")
        assert scheduler.is_due(job) is True

    def test_is_due_once_already_run(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("file", "/x.txt", schedule="once")
        job.last_run = time.time()
        assert scheduler.is_due(job) is False

    def test_is_due_interval_elapsed(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("directory", "/data/", schedule="interval", interval=1.0)
        job.last_run = time.time() - 2.0
        job.next_run = job.last_run + 1.0  # already in the past
        assert scheduler.is_due(job) is True

    def test_is_due_not_yet(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("directory", "/data/", schedule="interval", interval=9999.0)
        job.last_run = time.time()
        job.next_run = time.time() + 9999.0
        assert scheduler.is_due(job) is False

    def test_is_due_event_always_false(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("api", "hook", schedule="event")
        assert scheduler.is_due(job) is False

    def test_is_due_paused(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("file", "/p.txt")
        scheduler.pause(job.job_id)
        assert scheduler.is_due(job) is False


# ── Tick / Execution ────────────────────────────────────────────


class TestExecution:
    def test_tick_executes_due_jobs(self, scheduler: HarvestScheduler) -> None:
        scheduler.schedule("file", "/one.txt")
        scheduler.schedule("file", "/two.txt")
        results = scheduler.tick()
        assert len(results) == 2
        assert all(isinstance(r, HarvestResult) for r in results)

    def test_tick_respects_max_concurrent(self, scheduler: HarvestScheduler) -> None:
        for i in range(6):
            scheduler.schedule("file", f"/f{i}.txt")
        results = scheduler.tick()
        assert len(results) <= HarvestScheduler.MAX_CONCURRENT

    def test_tick_priority_ordering(self, scheduler: HarvestScheduler) -> None:
        low = scheduler.schedule("file", "/low.txt", priority=9)
        high = scheduler.schedule("file", "/high.txt", priority=1)
        _mid = scheduler.schedule("file", "/mid.txt", priority=5)

        due = scheduler.get_due_jobs()
        assert due[0].job_id == high.job_id
        assert due[-1].job_id == low.job_id

    def test_execute_job_produces_result(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("file", "/exec.txt")
        result = scheduler.execute_job(job)
        assert result.job_id == job.job_id
        assert result.facts_extracted >= 0
        assert result.duration >= 0
        assert isinstance(result.quality_score, float)

    def test_job_run_count_increments(self, scheduler: HarvestScheduler) -> None:
        job = scheduler.schedule("file", "/count.txt", schedule="interval", interval=0.0)
        assert job.run_count == 0
        scheduler.execute_job(job)
        assert job.run_count == 1
        scheduler.execute_job(job)
        assert job.run_count == 2


# ── Event triggers ──────────────────────────────────────────────


class TestEvents:
    def test_trigger_event_runs_matching(self, scheduler: HarvestScheduler) -> None:
        scheduler.schedule("api", "deploy", schedule="event")
        scheduler.schedule("api", "deploy", schedule="event")
        scheduler.schedule("api", "other", schedule="event")

        results = scheduler.trigger_event("deploy")
        assert len(results) == 2

    def test_trigger_event_no_match(self, scheduler: HarvestScheduler) -> None:
        scheduler.schedule("api", "deploy", schedule="event")
        results = scheduler.trigger_event("nonexistent")
        assert results == []


# ── Deduplication ───────────────────────────────────────────────


class TestDeduplication:
    def test_register_known_fact(self, scheduler: HarvestScheduler) -> None:
        assert scheduler.register_known_fact("abc123") is True
        assert scheduler.register_known_fact("abc123") is False

    def test_is_duplicate(self, scheduler: HarvestScheduler) -> None:
        assert scheduler.is_duplicate("new-hash") is False
        scheduler.register_known_fact("new-hash")
        assert scheduler.is_duplicate("new-hash") is True


# ── Query methods ───────────────────────────────────────────────


class TestQuery:
    def test_get_due_jobs(self, scheduler: HarvestScheduler) -> None:
        scheduler.schedule("file", "/a.txt")
        event_job = scheduler.schedule("api", "hook", schedule="event")
        due = scheduler.get_due_jobs()
        assert all(j.job_id != event_job.job_id for j in due)
        assert len(due) >= 1

    def test_list_jobs_filter(self, scheduler: HarvestScheduler) -> None:
        scheduler.schedule("file", "/a.txt")
        j2 = scheduler.schedule("file", "/b.txt")
        scheduler.pause(j2.job_id)

        assert len(scheduler.list_jobs()) == 2
        assert len(scheduler.list_jobs(status="scheduled")) == 1
        assert len(scheduler.list_jobs(status="paused")) == 1

    def test_get_results(self, scheduler: HarvestScheduler) -> None:
        j1 = scheduler.schedule("file", "/r1.txt")
        j2 = scheduler.schedule("file", "/r2.txt")
        scheduler.execute_job(j1)
        scheduler.execute_job(j2)

        all_results = scheduler.get_results()
        assert len(all_results) == 2

        filtered = scheduler.get_results(job_id=j1.job_id)
        assert len(filtered) == 1
        assert filtered[0].job_id == j1.job_id

    def test_get_stats(self, scheduler: HarvestScheduler) -> None:
        scheduler.schedule("file", "/s1.txt")
        scheduler.schedule("file", "/s2.txt")
        scheduler.tick()

        stats = scheduler.get_stats()
        assert stats["total_jobs"] == 2
        assert stats["total_runs"] >= 2
        assert stats["total_facts_extracted"] >= 0
        assert "average_quality" in stats
        assert "known_facts" in stats
        assert isinstance(stats["jobs_by_status"], dict)


# ── Thread safety ───────────────────────────────────────────────


class TestThreadSafety:
    def test_thread_safety(self, scheduler: HarvestScheduler) -> None:
        errors: list[str] = []

        def worker(idx: int) -> None:
            try:
                job = scheduler.schedule("file", f"/thread-{idx}.txt")
                scheduler.execute_job(job)
                scheduler.register_known_fact(f"thread-fact-{idx}")
                scheduler.get_stats()
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)

        assert errors == [], f"Thread safety errors: {errors}"
        assert len(scheduler.list_jobs()) == 10
