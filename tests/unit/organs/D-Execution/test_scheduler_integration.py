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
# Test Scheduler Integration ≡ Test
# 内涵 ≝ {Test, Scheduler, Integration}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSchedulerIntegration)}
# 功能 ⊢ {Test_Scheduler, Scheduler_Integration, Integration_Init}
# =============================================================================

"""
Integration tests for ExecutionScheduler — end-to-end lifecycle.

Tests in this module verify complete workflows rather than isolated units:
  1. Multi-priority scheduling: 5 tasks → CRITICAL always surfaces first
  2. Full state lifecycle: PENDING(submit) → RUNNING → COMPLETED
  3. Retry lifecycle: RUNNING → TIMEOUT → (FAILED) → RETRYING → RUNNING → FAILED (max retries)
  4. Concurrent mixed-priority correctness under parallel submission
"""

import sys
import threading
import time
from pathlib import Path

import pytest

# ── path bootstrap ────────────────────────────────────────────
_ORGAN_PATH = Path(__file__).parent.parent.parent.parent.parent / "organs/D-Execution/organs"
if str(_ORGAN_PATH) not in sys.path:
    sys.path.insert(0, str(_ORGAN_PATH))

from execution_scheduler import ExecutionScheduler, TaskPriority

# ── fixture ───────────────────────────────────────────────────

@pytest.fixture
def scheduler(tmp_path, monkeypatch):
    db = str(tmp_path / "integration.db")
    sb = str(tmp_path / "sandboxes")
    monkeypatch.setenv("BOS_TASK_DB", db)
    monkeypatch.setenv("BOS_SANDBOX_DIR", sb)
    return ExecutionScheduler(db_path=db, sandbox_root=sb)


# ═══════════════════════════════════════════════════════════════
# 1. Multi-priority end-to-end: CRITICAL runs first
# ═══════════════════════════════════════════════════════════════

class TestMultiPriorityScheduling:
    """Submit 5 tasks across all priority levels → dequeue in strict priority order."""

    def test_five_tasks_dequeue_in_priority_order(self, scheduler):
        # Submit in *reverse* order to stress priority logic
        task_map: dict[str, str] = {}
        for priority in [TaskPriority.IDLE, TaskPriority.LOW, TaskPriority.NORMAL,
                         TaskPriority.HIGH, TaskPriority.CRITICAL]:
            tid = scheduler.submit_task("worker", f"task-{priority.name}", {}, priority=priority)
            task_map[priority.name] = tid

        dequeued_names = []
        while True:
            task = scheduler.get_next_task()
            if task is None:
                break
            scheduler.start_task(task["task_id"])
            # Identify by looking up which priority this task_id belongs to
            for pname, tid in task_map.items():
                if tid == task["task_id"]:
                    dequeued_names.append(pname)
                    break
            scheduler.complete_task(task["task_id"])

        assert dequeued_names == ["CRITICAL", "HIGH", "NORMAL", "LOW", "IDLE"], (
            f"Unexpected dequeue order: {dequeued_names}"
        )

    def test_critical_task_inserted_last_still_runs_first(self, scheduler):
        [
            scheduler.submit_task("w", f"n{i}", {}, priority=TaskPriority.NORMAL)
            for i in range(3)
        ]
        time.sleep(0.01)
        critical_id = scheduler.submit_task("w", "critical", {}, priority=TaskPriority.CRITICAL)

        first = scheduler.get_next_task()
        assert first is not None
        assert first["task_id"] == critical_id, "CRITICAL inserted last must still dequeue first"

    def test_idle_tasks_only_run_after_all_others(self, scheduler):
        idle_id = scheduler.submit_task("w", "idle", {}, priority=TaskPriority.IDLE)
        normal_id = scheduler.submit_task("w", "normal", {}, priority=TaskPriority.NORMAL)

        first = scheduler.get_next_task()
        assert first["task_id"] == normal_id

        # complete first, then idle should be available
        scheduler.start_task(first["task_id"])
        scheduler.complete_task(first["task_id"])

        second = scheduler.get_next_task()
        assert second is not None
        assert second["task_id"] == idle_id


# ═══════════════════════════════════════════════════════════════
# 2. Full lifecycle: QUEUED → RUNNING → COMPLETED
# ═══════════════════════════════════════════════════════════════

class TestFullLifecycle:
    """Verify PENDING→RUNNING→COMPLETED state transitions and timestamps."""

    def test_submit_starts_as_queued(self, scheduler):
        tid = scheduler.submit_task("agent", "cmd", {})
        assert scheduler.get_task_status(tid) == "QUEUED"

    def test_start_transitions_to_running(self, scheduler):
        tid = scheduler.submit_task("agent", "cmd", {})
        scheduler.start_task(tid)
        assert scheduler.get_task_status(tid) == "RUNNING"

    def test_complete_transitions_to_completed(self, scheduler):
        tid = scheduler.submit_task("agent", "cmd", {})
        scheduler.start_task(tid)
        scheduler.complete_task(tid)
        assert scheduler.get_task_status(tid) == "COMPLETED"

    def test_started_at_set_on_start(self, scheduler):
        tid = scheduler.submit_task("agent", "cmd", {})
        scheduler.start_task(tid)
        info = scheduler.get_task_info(tid)
        assert info.get("started_at") is not None

    def test_finished_at_set_on_complete(self, scheduler):
        tid = scheduler.submit_task("agent", "cmd", {})
        scheduler.start_task(tid)
        scheduler.complete_task(tid)
        info = scheduler.get_task_info(tid)
        assert info.get("finished_at") is not None

    def test_full_batch_lifecycle(self, scheduler):
        """Submit 5 tasks, run all to completion, verify all are COMPLETED."""
        ids = [scheduler.submit_task("w", f"cmd{i}", {}) for i in range(5)]

        for tid in ids:
            scheduler.start_task(tid)
            scheduler.complete_task(tid)

        completed = scheduler.get_tasks_by_status("COMPLETED")
        assert len(completed) == 5

    def test_statistics_reflect_completed_tasks(self, scheduler):
        ids = [scheduler.submit_task("w", f"cmd{i}", {}) for i in range(3)]
        for tid in ids:
            scheduler.start_task(tid)
            scheduler.complete_task(tid)

        stats = scheduler.get_statistics()
        assert stats["total_tasks"] == 3


# ═══════════════════════════════════════════════════════════════
# 3. Retry lifecycle: RUNNING → TIMEOUT → FAILED → RETRYING → RUNNING → FAILED
# ═══════════════════════════════════════════════════════════════

class TestRetryLifecycle:
    """Verify complete retry path including TIMEOUT and RETRYING states."""

    def test_timeout_then_retry_cycle(self, scheduler):
        tid = scheduler.submit_task("w", "flaky", {})

        # First attempt: RUNNING → TIMEOUT → FAILED
        scheduler.start_task(tid)
        assert scheduler.get_task_status(tid) == "RUNNING"

        scheduler.timeout_task(tid, error_msg="took too long")
        assert scheduler.get_task_status(tid) == "TIMEOUT"

        scheduler.resolve_timeout(tid)
        assert scheduler.get_task_status(tid) == "FAILED"

        # Retry: FAILED → RETRYING → QUEUED
        scheduler.retry_task(tid)
        assert scheduler.get_task_status(tid) == "QUEUED"

        # Second attempt: RUNNING → FAILED (no more retries in this test)
        scheduler.start_task(tid)
        assert scheduler.get_task_status(tid) == "RUNNING"
        scheduler.fail_task(tid, "permanent error")
        assert scheduler.get_task_status(tid) == "FAILED"

    def test_retry_count_increments_each_retry(self, scheduler):
        tid = scheduler.submit_task("w", "flaky", {})
        scheduler.start_task(tid)
        scheduler.fail_task(tid, "err")

        scheduler.retry_task(tid)

        info = scheduler.get_task_info(tid)
        assert info["retry_count"] >= 1

    def test_failed_task_not_in_queue(self, scheduler):
        tid = scheduler.submit_task("w", "bad", {})
        scheduler.start_task(tid)
        scheduler.fail_task(tid, "err")

        next_task = scheduler.get_next_task()
        # No other tasks were submitted; queue should be empty
        assert next_task is None

    def test_retried_task_reappears_in_queue(self, scheduler):
        tid = scheduler.submit_task("w", "flaky", {})
        scheduler.start_task(tid)
        scheduler.fail_task(tid, "transient")

        scheduler.retry_task(tid)

        # Now the task should be dequeue-able again
        next_task = scheduler.get_next_task()
        assert next_task is not None
        assert next_task["task_id"] == tid


# ═══════════════════════════════════════════════════════════════
# 4. Concurrent mixed-priority correctness
# ═══════════════════════════════════════════════════════════════

class TestConcurrentMixedPriority:
    """Submit tasks from multiple threads; CRITICAL tasks must surface first."""

    def test_concurrent_submit_then_drain_in_priority_order(self, scheduler):
        barrier = threading.Barrier(3)
        submitted: dict[str, str] = {}
        lock = threading.Lock()

        def submit_batch(priority: TaskPriority, count: int):
            barrier.wait()
            for i in range(count):
                tid = scheduler.submit_task("w", f"{priority.name}-{i}", {}, priority=priority)
                with lock:
                    submitted[tid] = priority.name

        threads = [
            threading.Thread(target=submit_batch, args=(TaskPriority.IDLE, 3)),
            threading.Thread(target=submit_batch, args=(TaskPriority.NORMAL, 3)),
            threading.Thread(target=submit_batch, args=(TaskPriority.CRITICAL, 3)),
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(submitted) == 9

        # Drain queue and collect priorities in dequeue order
        dequeue_priorities = []
        while True:
            task = scheduler.get_next_task()
            if task is None:
                break
            tid = task["task_id"]
            dequeue_priorities.append(submitted[tid])
            scheduler.start_task(tid)
            scheduler.complete_task(tid)

        # First 3 must all be CRITICAL
        assert dequeue_priorities[:3] == ["CRITICAL"] * 3, (
            f"Expected CRITICAL first, got: {dequeue_priorities[:3]}"
        )
        # Last 3 must all be IDLE
        assert dequeue_priorities[-3:] == ["IDLE"] * 3, (
            f"Expected IDLE last, got: {dequeue_priorities[-3:]}"
        )
