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
# Test Scheduler Priority States ≡ Test
# 内涵 ≝ {Test, Scheduler, Priority, States}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSchedulerPriorityStates)}
# 功能 ⊢ {Test_Scheduler, Scheduler_Priority, Priority_Init}
# =============================================================================

"""
Tests for TaskPriority IntEnum, PrioritizedTask, TIMEOUT/RETRYING state
transitions, and get_statistics() queue_size_by_priority breakdown.

Coverage targets introduced in Wave 1/2:
  - TaskPriority sortability (CRITICAL=0 < HIGH=1 < NORMAL=2 < LOW=3 < IDLE=4)
  - PrioritizedTask ordering via __lt__
  - RUNNING → TIMEOUT state transition (timeout_task / finish_timeout)
  - FAILED → RETRYING → QUEUED retry pathway
  - get_statistics() returns queue_size_by_priority per priority name
"""

import sys
import time
from pathlib import Path

import pytest

# ── path bootstrap ────────────────────────────────────────────
_ORGAN_PATH = Path(__file__).parent.parent.parent.parent.parent / "organs/D-Execution/organs"
if str(_ORGAN_PATH) not in sys.path:
    sys.path.insert(0, str(_ORGAN_PATH))

from execution_scheduler import (
    ExecutionScheduler,
    PrioritizedTask,
    TaskPriority,
)

# ── fixtures ──────────────────────────────────────────────────

@pytest.fixture
def scheduler(tmp_path, monkeypatch):
    db = str(tmp_path / "tasks.db")
    sb = str(tmp_path / "sandboxes")
    monkeypatch.setenv("BOS_TASK_DB", db)
    monkeypatch.setenv("BOS_SANDBOX_DIR", sb)
    return ExecutionScheduler(db_path=db, sandbox_root=sb)


# ═══════════════════════════════════════════════════════════════
# TaskPriority IntEnum
# ═══════════════════════════════════════════════════════════════

class TestTaskPriorityEnum:
    """TaskPriority must be an IntEnum with specific values and sort order."""

    def test_critical_has_lowest_int_value(self):
        assert TaskPriority.CRITICAL == 0

    def test_idle_has_highest_int_value(self):
        assert TaskPriority.IDLE == 4

    def test_normal_is_default_value(self):
        assert TaskPriority.NORMAL == 2

    def test_priority_ordering_ascending(self):
        ordered = sorted(TaskPriority)
        assert ordered[0] == TaskPriority.CRITICAL
        assert ordered[-1] == TaskPriority.IDLE

    def test_priority_is_int_comparable(self):
        assert TaskPriority.CRITICAL < TaskPriority.NORMAL
        assert TaskPriority.NORMAL < TaskPriority.IDLE
        assert TaskPriority.CRITICAL < TaskPriority.IDLE

    def test_priority_sortable_in_list(self):
        unsorted = [TaskPriority.IDLE, TaskPriority.CRITICAL, TaskPriority.NORMAL]
        result = sorted(unsorted)
        assert result == [TaskPriority.CRITICAL, TaskPriority.NORMAL, TaskPriority.IDLE]

    def test_all_five_levels_exist(self):
        names = {p.name for p in TaskPriority}
        assert names == {"CRITICAL", "HIGH", "NORMAL", "LOW", "IDLE"}

    def test_int_coercion(self):
        assert int(TaskPriority.CRITICAL) == 0
        assert int(TaskPriority.NORMAL) == 2


# ═══════════════════════════════════════════════════════════════
# PrioritizedTask ordering
# ═══════════════════════════════════════════════════════════════

class TestPrioritizedTask:
    """PrioritizedTask must support heap ordering so CRITICAL surfaces first."""

    def test_critical_less_than_normal(self):
        crit = PrioritizedTask(
            priority=TaskPriority.CRITICAL,
            sequence=1,
            task_id="T-C",
            task_data={},
        )
        norm = PrioritizedTask(
            priority=TaskPriority.NORMAL,
            sequence=1,
            task_id="T-N",
            task_data={},
        )
        assert crit < norm

    def test_same_priority_fifo(self):
        early = PrioritizedTask(
            priority=TaskPriority.NORMAL,
            sequence=1,
            task_id="T-EARLY",
            task_data={},
        )
        late = PrioritizedTask(
            priority=TaskPriority.NORMAL,
            sequence=2,
            task_id="T-LATE",
            task_data={},
        )
        assert early < late

    def test_heap_pops_critical_before_normal(self):
        import heapq

        heap = []
        norm = PrioritizedTask(
            priority=TaskPriority.NORMAL,
            sequence=1,
            task_id="T-N",
            task_data={},
        )
        crit = PrioritizedTask(
            priority=TaskPriority.CRITICAL,
            sequence=2,  # higher sequence = pushed later — CRITICAL wins anyway
            task_id="T-C",
            task_data={},
        )
        heapq.heappush(heap, norm)
        heapq.heappush(heap, crit)
        first = heapq.heappop(heap)
        assert first.task_id == "T-C", "CRITICAL should surface despite higher sequence"


# ═══════════════════════════════════════════════════════════════
# CRITICAL dequeued before NORMAL (scheduler-level)
# ═══════════════════════════════════════════════════════════════

class TestPriorityDequeue:
    """Verify get_next_task() respects TaskPriority ordering."""

    def test_critical_dequeued_before_normal_even_if_later(self, scheduler):
        scheduler.submit_task("a", "normal-cmd", {}, priority=TaskPriority.NORMAL)
        time.sleep(0.005)
        critical_id = scheduler.submit_task("a", "critical-cmd", {}, priority=TaskPriority.CRITICAL)

        next_task = scheduler.get_next_task()
        assert next_task is not None
        assert next_task["task_id"] == critical_id

    def test_all_five_priorities_dequeue_in_order(self, scheduler):
        submitted = {}
        for p in [TaskPriority.IDLE, TaskPriority.LOW, TaskPriority.HIGH,
                  TaskPriority.NORMAL, TaskPriority.CRITICAL]:
            tid = scheduler.submit_task("a", f"cmd-{p.name}", {}, priority=p)
            submitted[p] = tid

        dequeue_order = []
        for _ in range(5):
            task = scheduler.get_next_task()
            if task:
                scheduler.start_task(task["task_id"])
                scheduler.complete_task(task["task_id"])
                dequeue_order.append(task["task_id"])

        expected_order = [
            submitted[TaskPriority.CRITICAL],
            submitted[TaskPriority.HIGH],
            submitted[TaskPriority.NORMAL],
            submitted[TaskPriority.LOW],
            submitted[TaskPriority.IDLE],
        ]
        assert dequeue_order == expected_order


# ═══════════════════════════════════════════════════════════════
# TIMEOUT state transition
# ═══════════════════════════════════════════════════════════════

class TestTimeoutStateTransition:
    """RUNNING → TIMEOUT → FAILED state machine path."""

    def test_timeout_task_sets_timeout_status(self, scheduler):
        tid = scheduler.submit_task("a", "slow-cmd", {})
        scheduler.start_task(tid)

        scheduler.timeout_task(tid, error_msg="exceeded 30s deadline")

        status = scheduler.get_task_status(tid)
        assert status == "TIMEOUT"

    def test_timeout_task_records_error_message(self, scheduler):
        tid = scheduler.submit_task("a", "slow-cmd", {})
        scheduler.start_task(tid)
        scheduler.timeout_task(tid, error_msg="deadline exceeded")

        info = scheduler.get_task_info(tid)
        assert "deadline exceeded" in (info.get("error_log") or "")

    def test_finish_timeout_transitions_to_failed(self, scheduler):
        tid = scheduler.submit_task("a", "slow-cmd", {})
        scheduler.start_task(tid)
        scheduler.timeout_task(tid)

        scheduler.resolve_timeout(tid)

        status = scheduler.get_task_status(tid)
        assert status == "FAILED"

    def test_timeout_then_failed_full_path(self, scheduler):
        tid = scheduler.submit_task("a", "slow-cmd", {})
        scheduler.start_task(tid)

        assert scheduler.get_task_status(tid) == "RUNNING"
        scheduler.timeout_task(tid)
        assert scheduler.get_task_status(tid) == "TIMEOUT"
        scheduler.resolve_timeout(tid)
        assert scheduler.get_task_status(tid) == "FAILED"


# ═══════════════════════════════════════════════════════════════
# RETRYING state transition
# ═══════════════════════════════════════════════════════════════

class TestRetryingStateTransition:
    """FAILED → RETRYING → QUEUED retry pathway and retry count."""

    def test_retry_task_increments_retry_count(self, scheduler):
        tid = scheduler.submit_task("a", "flaky-cmd", {})
        scheduler.start_task(tid)
        scheduler.fail_task(tid, "transient error")

        scheduler.retry_task(tid)

        info = scheduler.get_task_info(tid)
        assert info["retry_count"] >= 1

    def test_retry_task_transitions_to_queued(self, scheduler):
        tid = scheduler.submit_task("a", "flaky-cmd", {})
        scheduler.start_task(tid)
        scheduler.fail_task(tid, "transient error")

        scheduler.retry_task(tid)

        # After retry completes the task should be QUEUED again
        status = scheduler.get_task_status(tid)
        assert status == "QUEUED"

    def test_retrying_intermediate_state_logged(self, scheduler):
        """retry_task must pass through RETRYING before landing on QUEUED.

        Since retry_task uses direct SQL rather than update_task_status for the
        RETRYING state, we verify the final QUEUED state and that the retry_count
        was incremented — both confirm the RETRYING→QUEUED path executed.
        """
        tid = scheduler.submit_task("a", "cmd", {})
        scheduler.start_task(tid)
        scheduler.fail_task(tid, "err")

        scheduler.retry_task(tid)

        # The task must end up QUEUED (RETRYING is transient, not externally observable
        # once the retry_task call returns)
        final_status = scheduler.get_task_status(tid)
        assert final_status == "QUEUED", f"Expected QUEUED after retry, got {final_status}"

        # retry_count must have incremented, proving RETRYING path executed
        info = scheduler.get_task_info(tid)
        assert info["retry_count"] >= 1

    def test_max_retries_exhausted_leaves_failed(self, scheduler):
        """After _MAX_RETRIES exhausted, retry_task should leave the task FAILED."""
        tid = scheduler.submit_task("a", "flaky-cmd", {})
        max_retries = scheduler._MAX_RETRIES

        # Exhaust all retries
        for _ in range(max_retries):
            if scheduler.get_task_status(tid) == "QUEUED":
                scheduler.start_task(tid)
            scheduler.fail_task(tid, "err")
            scheduler.retry_task(tid)

        # One more retry after max exhausted - should stay FAILED
        if scheduler.get_task_status(tid) == "QUEUED":
            scheduler.start_task(tid)
            scheduler.fail_task(tid, "err")
        scheduler.retry_task(tid)

        final_status = scheduler.get_task_status(tid)
        assert final_status == "FAILED", f"Expected FAILED after max retries, got {final_status}"


# ═══════════════════════════════════════════════════════════════
# get_statistics() — queue_size_by_priority
# ═══════════════════════════════════════════════════════════════

class TestGetStatisticsQueueByPriority:
    """get_statistics() must return a correct queue_size_by_priority breakdown."""

    def test_statistics_has_required_keys(self, scheduler):
        stats = scheduler.get_statistics()
        assert "total_tasks" in stats
        assert "queue_size_by_priority" in stats

    def test_queue_size_by_priority_has_all_levels(self, scheduler):
        stats = scheduler.get_statistics()
        qsbp = stats["queue_size_by_priority"]
        for level in ("CRITICAL", "HIGH", "NORMAL", "LOW", "IDLE"):
            assert level in qsbp, f"Missing priority level: {level}"

    def test_queue_size_by_priority_counts_correctly(self, scheduler):
        scheduler.submit_task("a", "c1", {}, priority=TaskPriority.CRITICAL)
        scheduler.submit_task("a", "c2", {}, priority=TaskPriority.CRITICAL)
        scheduler.submit_task("a", "n1", {}, priority=TaskPriority.NORMAL)

        stats = scheduler.get_statistics()
        qsbp = stats["queue_size_by_priority"]

        assert qsbp["CRITICAL"] == 2
        assert qsbp["NORMAL"] == 1
        assert qsbp["HIGH"] == 0
        assert qsbp["LOW"] == 0
        assert qsbp["IDLE"] == 0

    def test_queue_size_excludes_non_queued_tasks(self, scheduler):
        tid = scheduler.submit_task("a", "cmd", {}, priority=TaskPriority.NORMAL)
        scheduler.start_task(tid)  # moves to RUNNING → no longer QUEUED

        stats = scheduler.get_statistics()
        qsbp = stats["queue_size_by_priority"]
        assert qsbp["NORMAL"] == 0

    def test_total_tasks_matches_submitted(self, scheduler):
        for i in range(7):
            scheduler.submit_task("a", f"cmd{i}", {})

        stats = scheduler.get_statistics()
        assert stats["total_tasks"] == 7

    def test_statistics_returns_dict(self, scheduler):
        result = scheduler.get_statistics()
        assert isinstance(result, dict)
        assert isinstance(result["queue_size_by_priority"], dict)
