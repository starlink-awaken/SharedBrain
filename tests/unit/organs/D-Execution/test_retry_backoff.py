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
# Test Retry Backoff ≡ Test
# 内涵 ≝ {Test, Retry, Backoff}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestRetryBackoff)}
# 功能 ⊢ {Test_Retry, Retry_Backoff, Backoff_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import asyncio
import json
import time

import pytest

from organs.D_Execution.organs.engine.local_worker import (
    LocalWorker,
    LocalWorkerConfig,
)
from organs.D_Execution.organs.engine.task_store import (
    TaskRecord,
    TaskState,
    TaskStore,
)


@pytest.fixture()
def store():
    s = TaskStore(db_path=":memory:")
    yield s
    s.close()


@pytest.fixture()
def worker(store):
    cfg = LocalWorkerConfig(
        poll_interval=0.1,
        max_concurrent=4,
        task_timeout=5.0,
    )
    w = LocalWorker(config=cfg)
    w.store = store
    return w


# ═════════════════════════════════════════════════════════════════════════════
# TaskStore retry scheduling
# ═════════════════════════════════════════════════════════════════════════════


class TestFirstRetryDelay:
    """test_first_retry_delay: 1s delay on first retry."""

    def test_first_retry_delay(self, store: TaskStore) -> None:
        store.save(TaskRecord(task_id="r-1", intent="job", state=TaskState.failed))

        before = time.time()
        result = store.schedule_retry("r-1")
        after = time.time()

        assert result is True
        rec = store.get("r-1")
        assert rec is not None
        assert rec.state == TaskState.retrying
        assert rec.retry_count == 1
        assert rec.next_retry_at is not None
        # delay = retry_delay * backoff_factor^0 = 1.0 * 1 = 1.0
        assert before + 1.0 <= rec.next_retry_at <= after + 1.0


class TestExponentialBackoff:
    """test_exponential_backoff: delays are 1s, 2s, 4s for factor=2."""

    def test_exponential_backoff(self, store: TaskStore) -> None:
        store.save(
            TaskRecord(
                task_id="exp-1",
                intent="job",
                state=TaskState.failed,
                max_retries=5,
                retry_delay=1.0,
                backoff_factor=2.0,
            )
        )

        expected_delays = [1.0, 2.0, 4.0]
        for i, expected_delay in enumerate(expected_delays):
            # Reset to failed so schedule_retry can run
            rec = store.get("exp-1")
            assert rec is not None
            rec.state = TaskState.failed
            store.save(rec)

            before = time.time()
            store.schedule_retry("exp-1")
            after = time.time()

            rec = store.get("exp-1")
            assert rec is not None
            assert rec.retry_count == i + 1
            assert rec.next_retry_at is not None
            assert before + expected_delay <= rec.next_retry_at <= after + expected_delay


class TestMaxRetriesExceeded:
    """test_max_retries_exceeded: after 3 retries → dead_letter status."""

    def test_max_retries_exceeded(self, store: TaskStore) -> None:
        store.save(
            TaskRecord(
                task_id="dl-1",
                intent="job",
                state=TaskState.failed,
                max_retries=3,
                retry_count=3,
            )
        )

        result = store.schedule_retry("dl-1")

        assert result is False
        rec = store.get("dl-1")
        assert rec is not None
        assert rec.state == TaskState.dead_letter

    def test_exhaustion_via_successive_retries(self, store: TaskStore) -> None:
        store.save(
            TaskRecord(
                task_id="dl-2",
                intent="job",
                state=TaskState.failed,
                max_retries=2,
            )
        )

        # First retry succeeds
        assert store.schedule_retry("dl-2") is True
        rec = store.get("dl-2")
        assert rec is not None
        assert rec.state == TaskState.retrying

        # Reset to failed, second retry succeeds
        rec.state = TaskState.failed
        store.save(rec)
        assert store.schedule_retry("dl-2") is True

        # Reset to failed, third attempt → dead letter
        rec = store.get("dl-2")
        assert rec is not None
        rec.state = TaskState.failed
        store.save(rec)
        assert store.schedule_retry("dl-2") is False
        rec = store.get("dl-2")
        assert rec is not None
        assert rec.state == TaskState.dead_letter


class TestSuccessfulRetry:
    """test_successful_retry: task fails once then succeeds on retry."""

    @pytest.mark.asyncio
    async def test_successful_retry(self, worker: LocalWorker, store: TaskStore) -> None:
        call_count = 0

        async def flaky_execute(task_id, intent, payload):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise RuntimeError("transient failure")
            return {"ok": True}

        worker._execute_task = flaky_execute  # type: ignore[assignment]

        store.save(
            TaskRecord(
                task_id="retry-ok",
                intent=json.dumps({"type": "echo", "message": "hi"}),
                max_retries=3,
                retry_delay=0.0,
            )
        )

        # First poll: picks up pending, fails, schedules retry
        await worker._poll_and_execute()
        if worker._tasks:
            await asyncio.gather(*worker._tasks, return_exceptions=True)

        rec = store.get("retry-ok")
        assert rec is not None
        assert rec.state == TaskState.retrying

        # Monkey-patch next_retry_at to now so it's immediately retryable
        rec.next_retry_at = time.time() - 1
        store.save(rec)

        # Second poll: picks up retryable, succeeds
        await worker._poll_and_execute()
        if worker._tasks:
            await asyncio.gather(*worker._tasks, return_exceptions=True)

        rec = store.get("retry-ok")
        assert rec is not None
        assert rec.state == TaskState.completed
        assert call_count == 2


class TestCustomRetryConfig:
    """test_custom_retry_config: max_retries=5, delay=0.5, factor=3."""

    def test_custom_retry_config(self, store: TaskStore) -> None:
        store.save(
            TaskRecord(
                task_id="custom-1",
                intent="job",
                state=TaskState.failed,
                max_retries=5,
                retry_delay=0.5,
                backoff_factor=3.0,
            )
        )

        # retry 0: delay = 0.5 * 3^0 = 0.5
        before = time.time()
        store.schedule_retry("custom-1")
        after = time.time()
        rec = store.get("custom-1")
        assert rec is not None
        assert rec.retry_count == 1
        assert rec.next_retry_at is not None
        assert before + 0.5 <= rec.next_retry_at <= after + 0.5

        # retry 1: delay = 0.5 * 3^1 = 1.5
        rec.state = TaskState.failed
        store.save(rec)
        before = time.time()
        store.schedule_retry("custom-1")
        after = time.time()
        rec = store.get("custom-1")
        assert rec is not None
        assert rec.retry_count == 2
        assert rec.next_retry_at is not None
        assert before + 1.5 <= rec.next_retry_at <= after + 1.5

        # retry 2: delay = 0.5 * 3^2 = 4.5
        rec.state = TaskState.failed
        store.save(rec)
        before = time.time()
        store.schedule_retry("custom-1")
        after = time.time()
        rec = store.get("custom-1")
        assert rec is not None
        assert rec.retry_count == 3
        assert rec.next_retry_at is not None
        assert before + 4.5 <= rec.next_retry_at <= after + 4.5


class TestRetryableTasksTiming:
    """test_retryable_tasks_timing: only returns tasks past their next_retry_at."""

    def test_retryable_tasks_timing(self, store: TaskStore) -> None:
        now = time.time()

        # Task ready to retry (next_retry_at in the past)
        store.save(
            TaskRecord(
                task_id="ready",
                intent="job",
                state=TaskState.retrying,
                next_retry_at=now - 10.0,
            )
        )

        # Task not ready (next_retry_at in the future)
        store.save(
            TaskRecord(
                task_id="not-ready",
                intent="job",
                state=TaskState.retrying,
                next_retry_at=now + 3600.0,
            )
        )

        # Task retrying but no next_retry_at set
        store.save(
            TaskRecord(
                task_id="no-time",
                intent="job",
                state=TaskState.retrying,
                next_retry_at=None,
            )
        )

        # Task in different state with past next_retry_at
        store.save(
            TaskRecord(
                task_id="wrong-state",
                intent="job",
                state=TaskState.failed,
                next_retry_at=now - 10.0,
            )
        )

        retryable = store.get_retryable_tasks()
        ids = [r.task_id for r in retryable]
        assert ids == ["ready"]
