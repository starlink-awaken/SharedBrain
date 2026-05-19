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
# Test E2e Task Pipeline ≡ Test
# 内涵 ≝ {Test, E2e, Task, Pipeline}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestE2eTaskPipeline)}
# 功能 ⊢ {Test_E2e, E2e_Task, Task_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: integration-test
# status: active
# ---
"""End-to-end integration tests for the task pipeline.

Verifies the full lifecycle: submit → worker picks up → executes → result
stored → retrievable.
"""


import asyncio
import json
import logging
import uuid

import pytest

from organs.D_Execution.organs.engine.local_worker import LocalWorker, LocalWorkerConfig
from organs.D_Execution.organs.engine.task_store import TaskRecord, TaskState, TaskStore

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

FAST_POLL = 0.1
FAILURE_STATES = {
    TaskState.failed,
    TaskState.retrying,
    TaskState.dead_letter,
}


def _make_config(
    *,
    task_timeout: float = 30.0,
    max_concurrent: int = 4,
) -> LocalWorkerConfig:
    return LocalWorkerConfig(
        poll_interval=FAST_POLL,
        max_concurrent=max_concurrent,
        task_timeout=task_timeout,
        db_path=":memory:",
    )


def _new_id() -> str:
    return f"test-{uuid.uuid4().hex[:8]}"


async def _wait_for_state(
    store: TaskStore,
    task_id: str,
    target: TaskState,
    *,
    timeout: float = 10.0,
    poll: float = 0.05,
) -> TaskRecord:
    """Poll *store* until *task_id* reaches *target* state or *timeout*."""
    deadline = asyncio.get_event_loop().time() + timeout
    while asyncio.get_event_loop().time() < deadline:
        rec = store.get(task_id)
        if rec is not None and rec.state == target:
            return rec
        await asyncio.sleep(poll)
    rec = store.get(task_id)
    state_label = rec.state.value if rec else "NOT_FOUND"
    msg = (
        f"Task {task_id} did not reach {target.value} within {timeout}s (last state: {state_label})"
    )
    raise TimeoutError(msg)


async def _wait_for_failure_state(
    store: TaskStore,
    task_id: str,
    *,
    timeout: float = 10.0,
    poll: float = 0.05,
) -> TaskRecord:
    """Poll until *task_id* lands in any failure-state lifecycle bucket."""
    deadline = asyncio.get_event_loop().time() + timeout
    while asyncio.get_event_loop().time() < deadline:
        rec = store.get(task_id)
        if rec is not None and rec.state in FAILURE_STATES:
            return rec
        await asyncio.sleep(poll)
    rec = store.get(task_id)
    state_label = rec.state.value if rec else "NOT_FOUND"
    msg = (
        f"Task {task_id} did not reach a failure-state within {timeout}s "
        f"(last state: {state_label})"
    )
    raise TimeoutError(msg)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.integration
async def test_echo_task_round_trip() -> None:
    """Submit echo task → worker executes → result matches input."""
    store = TaskStore(db_path=":memory:")
    worker = LocalWorker(config=_make_config())
    worker.store = store

    tid = _new_id()
    intent = json.dumps({"type": "echo", "message": "hello-world"})
    store.save(TaskRecord(task_id=tid, intent=intent))

    await worker.start()
    try:
        rec = await _wait_for_state(store, tid, TaskState.completed)
    finally:
        await worker.stop()

    result = json.loads(rec.result)
    assert result["echo"] == "hello-world"


@pytest.mark.asyncio
@pytest.mark.integration
async def test_shell_task_executes() -> None:
    """Shell task runs `echo hello` and captures stdout."""
    store = TaskStore(db_path=":memory:")
    worker = LocalWorker(config=_make_config())
    worker.store = store

    tid = _new_id()
    intent = json.dumps({"type": "shell", "command": "echo hello"})
    store.save(TaskRecord(task_id=tid, intent=intent))

    await worker.start()
    try:
        rec = await _wait_for_state(store, tid, TaskState.completed)
    finally:
        await worker.stop()

    result = json.loads(rec.result)
    assert "hello" in result["stdout"]


@pytest.mark.asyncio
@pytest.mark.integration
async def test_python_task_executes() -> None:
    """Python task executes `print(2+2)` and stdout contains '4'."""
    store = TaskStore(db_path=":memory:")
    worker = LocalWorker(config=_make_config())
    worker.store = store

    tid = _new_id()
    intent = json.dumps({"type": "python", "code": "print(2+2)"})
    store.save(TaskRecord(task_id=tid, intent=intent))

    await worker.start()
    try:
        rec = await _wait_for_state(store, tid, TaskState.completed)
    finally:
        await worker.stop()

    result = json.loads(rec.result)
    assert "4" in result["stdout"]


@pytest.mark.asyncio
@pytest.mark.integration
async def test_python_task_timeout_transitions_to_failure_state() -> None:
    """Python task timeout lands in a failure-state with a timeout error."""
    store = TaskStore(db_path=":memory:")
    worker = LocalWorker(config=_make_config(task_timeout=5.0))
    worker.store = store

    tid = _new_id()
    intent = json.dumps(
        {"type": "python", "code": "result = sum(range(500000000))", "timeout": 0.01}
    )
    store.save(TaskRecord(task_id=tid, intent=intent))

    await worker.start()
    try:
        rec = await _wait_for_failure_state(store, tid, timeout=15.0)
    finally:
        await worker.stop()

    assert rec.state in FAILURE_STATES
    assert "timed out" in rec.error.lower()


@pytest.mark.asyncio
@pytest.mark.integration
async def test_failed_python_task_transitions_to_failed() -> None:
    """Python task exceptions land in a failure-state instead of completed."""
    store = TaskStore(db_path=":memory:")
    worker = LocalWorker(config=_make_config())
    worker.store = store

    tid = _new_id()
    intent = json.dumps({"type": "python", "code": "raise ValueError('boom')"})
    store.save(TaskRecord(task_id=tid, intent=intent))

    await worker.start()
    try:
        rec = await _wait_for_failure_state(store, tid)
    finally:
        await worker.stop()

    assert rec.error
    assert "boom" in rec.error
    assert rec.state in FAILURE_STATES
    assert rec.state != TaskState.completed


@pytest.mark.asyncio
@pytest.mark.integration
async def test_failed_task_transitions_to_failed() -> None:
    """Task with invalid command lands in a failure-state with an error."""
    store = TaskStore(db_path=":memory:")
    worker = LocalWorker(config=_make_config())
    worker.store = store

    tid = _new_id()
    intent = json.dumps({"type": "shell", "command": "false"})
    store.save(TaskRecord(task_id=tid, intent=intent))

    await worker.start()
    try:
        rec = await _wait_for_failure_state(store, tid)
    finally:
        await worker.stop()

    assert rec.error, "Expected a non-empty error message"
    assert rec.state in FAILURE_STATES
    assert rec.state != TaskState.completed


@pytest.mark.asyncio
@pytest.mark.integration
async def test_multiple_tasks_concurrent() -> None:
    """Submit 3 echo tasks and verify all complete successfully."""
    store = TaskStore(db_path=":memory:")
    worker = LocalWorker(config=_make_config(max_concurrent=4))
    worker.store = store

    tids = []
    for i in range(3):
        tid = _new_id()
        tids.append(tid)
        intent = json.dumps({"type": "echo", "message": f"msg-{i}"})
        store.save(TaskRecord(task_id=tid, intent=intent))

    await worker.start()
    try:
        results = await asyncio.gather(
            *[_wait_for_state(store, tid, TaskState.completed) for tid in tids],
        )
    finally:
        await worker.stop()

    for i, rec in enumerate(results):
        result = json.loads(rec.result)
        assert result["echo"] == f"msg-{i}"


@pytest.mark.asyncio
@pytest.mark.integration
async def test_task_timeout() -> None:
    """Task exceeding timeout lands in a failure-state."""
    store = TaskStore(db_path=":memory:")
    worker = LocalWorker(config=_make_config(task_timeout=5.0))
    worker.store = store

    tid = _new_id()
    intent = json.dumps({"type": "shell", "command": "sleep 999", "timeout": 1.0})
    store.save(TaskRecord(task_id=tid, intent=intent))

    await worker.start()
    try:
        rec = await _wait_for_failure_state(store, tid, timeout=15.0)
    finally:
        await worker.stop()

    assert rec.state in FAILURE_STATES
    assert "timed out" in rec.error.lower() or "timeout" in rec.error.lower()


@pytest.mark.asyncio
@pytest.mark.integration
async def test_crash_recovery() -> None:
    """Tasks stuck in 'running' state are returned by recover_pending()."""
    store = TaskStore(db_path=":memory:")

    tid1 = _new_id()
    tid2 = _new_id()
    store.save(TaskRecord(task_id=tid1, intent="{}", state=TaskState.running))
    store.save(TaskRecord(task_id=tid2, intent="{}", state=TaskState.pending))

    recovered = store.recover_pending()

    recovered_ids = {r.task_id for r in recovered}
    assert tid1 in recovered_ids, "Crashed (running) task should be recovered"
    assert tid2 not in recovered_ids, "Pending task should not be in recovery list"
