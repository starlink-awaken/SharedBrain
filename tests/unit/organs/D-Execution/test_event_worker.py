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
# Test Event Worker ≡ Test
# 内涵 ≝ {Test, Event, Worker}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestEventWorker)}
# 功能 ⊢ {Test_Event, Event_Worker, Worker_Init}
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

# -- fixtures ---------------------------------------------------------------


@pytest.fixture()
def store() -> TaskStore:
    s = TaskStore(db_path=":memory:")
    yield s
    s.close()


@pytest.fixture()
def worker(store: TaskStore) -> LocalWorker:
    cfg = LocalWorkerConfig(
        poll_interval=5.0,  # long fallback so we can verify instant wake
        max_concurrent=4,
        task_timeout=5.0,
    )
    w = LocalWorker(config=cfg)
    w.store = store
    return w


def _submit(store: TaskStore, task_id: str, task_type: str, **payload: object) -> None:
    """Helper: create a PENDING task with a JSON-encoded intent."""
    payload["type"] = task_type
    store.save(TaskRecord(task_id=task_id, intent=json.dumps(payload)))


# -- tests ------------------------------------------------------------------


@pytest.mark.asyncio
async def test_instant_wake(worker: LocalWorker, store: TaskStore) -> None:
    """Worker picks up a submitted task within 0.1s, not waiting for the full poll interval."""
    await worker.start()
    try:
        t0 = time.monotonic()
        _submit(store, "iw-1", "echo", message="instant")

        # Wait for the task to complete (should be near-instant)
        for _ in range(50):
            rec = store.get("iw-1")
            if rec and rec.state == TaskState.completed:
                break
            await asyncio.sleep(0.02)

        elapsed = time.monotonic() - t0
        rec = store.get("iw-1")
        assert rec is not None
        assert rec.state == TaskState.completed
        assert elapsed < 1.0, f"Expected <1s, got {elapsed:.2f}s"
        assert json.loads(rec.result)["echo"] == "instant"
    finally:
        await worker.stop()


@pytest.mark.asyncio
async def test_fallback_polling(worker: LocalWorker, store: TaskStore) -> None:
    """Even without an event signal, the worker eventually picks up tasks via timeout fallback."""
    cfg = LocalWorkerConfig(
        poll_interval=0.2,  # short fallback for this test
        max_concurrent=4,
        task_timeout=5.0,
    )
    w = LocalWorker(config=cfg)
    w.store = store

    # Pre-insert task before starting worker (no event will fire during wait)
    store.save(
        TaskRecord(task_id="fb-1", intent=json.dumps({"type": "echo", "message": "fallback"}))
    )
    # Clear any event that was set by save()
    if store._task_event is not None:
        store._task_event.clear()

    await w.start()
    try:
        for _ in range(30):
            rec = store.get("fb-1")
            if rec and rec.state == TaskState.completed:
                break
            await asyncio.sleep(0.1)

        rec = store.get("fb-1")
        assert rec is not None
        assert rec.state == TaskState.completed
    finally:
        await w.stop()


@pytest.mark.asyncio
async def test_multiple_submits(worker: LocalWorker, store: TaskStore) -> None:
    """Rapid-fire 5 tasks are all processed promptly."""
    await worker.start()
    try:
        t0 = time.monotonic()
        for i in range(5):
            _submit(store, f"ms-{i}", "echo", message=f"msg-{i}")

        # Wait for all 5 to complete
        for _ in range(100):
            done = sum(
                1
                for i in range(5)
                if (r := store.get(f"ms-{i}")) and r.state == TaskState.completed
            )
            if done == 5:
                break
            await asyncio.sleep(0.02)

        elapsed = time.monotonic() - t0
        for i in range(5):
            rec = store.get(f"ms-{i}")
            assert rec is not None, f"ms-{i} missing"
            assert rec.state == TaskState.completed, f"ms-{i} state={rec.state}"

        assert elapsed < 2.0, f"Expected <2s for 5 tasks, got {elapsed:.2f}s"
    finally:
        await worker.stop()


@pytest.mark.asyncio
async def test_graceful_shutdown(store: TaskStore) -> None:
    """stop() during wait_for_task doesn't hang."""
    cfg = LocalWorkerConfig(
        poll_interval=30.0,  # very long so we're sure it's waiting
        max_concurrent=4,
        task_timeout=5.0,
    )
    w = LocalWorker(config=cfg)
    w.store = store

    await w.start()
    # Give the loop time to enter wait_for_task
    await asyncio.sleep(0.05)

    t0 = time.monotonic()
    await w.stop()
    elapsed = time.monotonic() - t0

    assert not w._running
    assert elapsed < 2.0, f"stop() took too long: {elapsed:.2f}s"
