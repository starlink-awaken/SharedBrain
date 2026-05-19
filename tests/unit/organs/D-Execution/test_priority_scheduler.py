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
# Test Priority Scheduler ≡ Test
# 内涵 ≝ {Test, Priority, Scheduler}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestPriorityScheduler)}
# 功能 ⊢ {Test_Priority, Priority_Scheduler, Scheduler_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import asyncio
import json
import threading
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

# ── fixtures ──────────────────────────────────────────────────────────────────


@pytest.fixture()
def store():
    s = TaskStore(db_path=":memory:")
    yield s
    s.close()


@pytest.fixture()
def worker(store):
    cfg = LocalWorkerConfig(poll_interval=0.05, max_concurrent=1, task_timeout=5.0)
    w = LocalWorker(config=cfg)
    w.store = store
    return w


# ── helpers ───────────────────────────────────────────────────────────────────


def _submit(
    store: TaskStore,
    task_id: str,
    *,
    priority: int = 5,
    deadline: float | None = None,
) -> None:
    payload = json.dumps({"type": "echo", "message": task_id})
    store.save(
        TaskRecord(
            task_id=task_id,
            intent=payload,
            priority=priority,
            deadline=deadline,
        )
    )


async def _drain(worker: LocalWorker) -> None:
    if worker._tasks:
        await asyncio.gather(*worker._tasks, return_exceptions=True)


# ── tests ─────────────────────────────────────────────────────────────────────


class TestPriorityOrdering:
    """Tasks with lower priority number are claimed first."""

    def test_priority_ordering(self, store: TaskStore) -> None:
        _submit(store, "low", priority=10)
        _submit(store, "high", priority=1)
        _submit(store, "mid", priority=5)

        first = store.claim_next_priority("w1")
        second = store.claim_next_priority("w1")
        third = store.claim_next_priority("w1")

        assert first is not None and first.task_id == "high"
        assert second is not None and second.task_id == "mid"
        assert third is not None and third.task_id == "low"

    def test_priority_ordering_returns_none_when_empty(self, store: TaskStore) -> None:
        assert store.claim_next_priority("w1") is None


class TestDeadlineOrdering:
    """Same priority — earlier deadline wins; NULL deadlines sort last."""

    def test_deadline_ordering(self, store: TaskStore) -> None:
        now = time.time()
        _submit(store, "later", priority=5, deadline=now + 600)
        _submit(store, "sooner", priority=5, deadline=now + 60)
        _submit(store, "no-dl", priority=5, deadline=None)

        first = store.claim_next_priority("w1")
        second = store.claim_next_priority("w1")
        third = store.claim_next_priority("w1")

        assert first is not None and first.task_id == "sooner"
        assert second is not None and second.task_id == "later"
        assert third is not None and third.task_id == "no-dl"


class TestDefaultPriority:
    """Tasks without explicit priority default to 5."""

    def test_default_priority(self, store: TaskStore) -> None:
        store.save(TaskRecord(task_id="default", intent="x"))
        rec = store.get("default")
        assert rec is not None
        assert rec.priority == 5


class TestClaimAtomicity:
    """Concurrent claims must not double-assign the same task."""

    def test_claim_atomicity(self) -> None:
        store = TaskStore(db_path=":memory:")
        _submit(store, "only-one", priority=1)

        results: list[TaskRecord | None] = [None, None]

        def claimer(idx: int) -> None:
            results[idx] = store.claim_next_priority(f"w{idx}")

        t1 = threading.Thread(target=claimer, args=(0,))
        t2 = threading.Thread(target=claimer, args=(1,))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        claimed = [r for r in results if r is not None]
        assert len(claimed) == 1
        assert claimed[0].task_id == "only-one"

        store.close()

    def test_claim_atomicity_avoids_thread_sqlite_errors(self) -> None:
        exceptions: list[Exception] = []
        failed_attempts: list[tuple[int, list[TaskRecord | None]]] = []

        for attempt in range(20):
            store = TaskStore(db_path=":memory:")
            _submit(store, f"only-one-{attempt}", priority=1)

            results: list[TaskRecord | None] = [None, None]
            start_barrier = threading.Barrier(2)

            def claimer(
                idx: int,
                store: TaskStore = store,
                results: list[TaskRecord | None] = results,
                start_barrier: threading.Barrier = start_barrier,
                attempt: int = attempt,
            ) -> None:
                try:
                    start_barrier.wait()
                    results[idx] = store.claim_next_priority(f"w{attempt}-{idx}")
                except (RuntimeError, threading.BrokenBarrierError) as exc:  # pragma: no cover
                    exceptions.append(exc)

            t1 = threading.Thread(target=claimer, args=(0,))
            t2 = threading.Thread(target=claimer, args=(1,))
            t1.start()
            t2.start()
            t1.join()
            t2.join()

            claimed = [r for r in results if r is not None]
            if len(claimed) != 1:
                failed_attempts.append((attempt, results.copy()))
            store.close()

        assert not exceptions
        assert not failed_attempts

    def test_claim_atomicity_does_not_raise_thread_errors(self) -> None:
        store = TaskStore(db_path=":memory:")
        _submit(store, "only-one", priority=1)

        results: list[TaskRecord | None] = [None, None]
        errors: list[Exception] = []

        def claimer(idx: int) -> None:
            try:
                results[idx] = store.claim_next_priority(f"w{idx}")
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=claimer, args=(idx,)) for idx in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        claimed = [r for r in results if r is not None]
        assert errors == []
        assert len(claimed) == 1
        assert claimed[0].task_id == "only-one"

        store.close()


class TestPriorityRangeValidation:
    """Reject priority values outside 1-10."""

    def test_priority_too_low(self) -> None:
        with pytest.raises(ValueError, match="priority must be 1-10"):
            TaskRecord(task_id="bad", intent="x", priority=0)

    def test_priority_too_high(self) -> None:
        with pytest.raises(ValueError, match="priority must be 1-10"):
            TaskRecord(task_id="bad", intent="x", priority=11)

    def test_priority_boundaries_valid(self) -> None:
        TaskRecord(task_id="p1", intent="x", priority=1)
        TaskRecord(task_id="p10", intent="x", priority=10)


class TestLocalWorkerPriorityIntegration:
    """LocalWorker picks up highest-priority task first."""

    @pytest.mark.asyncio
    async def test_worker_executes_by_priority(self, worker: LocalWorker, store: TaskStore) -> None:
        _submit(store, "low-p", priority=8)
        _submit(store, "high-p", priority=2)

        await worker._poll_and_execute()
        await _drain(worker)

        high = store.get("high-p")
        low = store.get("low-p")
        assert high is not None and high.state == TaskState.completed
        assert low is not None and low.state == TaskState.pending
