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
# Test Task Pipeline ≡ Test
# 内涵 ≝ {Test, Task, Pipeline}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTaskPipeline)}
# 功能 ⊢ {Test_Task, Task_Pipeline, Pipeline_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: integration-test
# status: active
# ---

import asyncio
import json

import pytest

from organs.D_Execution.organs.engine.local_worker import LocalWorker, LocalWorkerConfig
from organs.D_Execution.organs.engine.task_store import TaskRecord, TaskState, TaskStore


def _make_env(
    poll: float = 0.1,
    max_concurrent: int = 4,
    timeout: float = 120.0,
) -> tuple[TaskStore, LocalWorker]:
    """Create a shared in-memory TaskStore + LocalWorker pair."""
    store = TaskStore(db_path=":memory:")
    worker = LocalWorker(
        LocalWorkerConfig(
            poll_interval=poll,
            max_concurrent=max_concurrent,
            task_timeout=timeout,
        ),
    )
    worker.store = store
    return store, worker


async def _wait_for_state(
    store: TaskStore,
    task_id: str,
    target: TaskState,
    *,
    max_wait: float = 5.0,
    step: float = 0.05,
) -> TaskRecord | None:
    """Poll the store until *task_id* reaches *target* or timeout."""
    elapsed = 0.0
    while elapsed < max_wait:
        rec = store.get(task_id)
        if rec and rec.state == target:
            return rec
        await asyncio.sleep(step)
        elapsed += step
    return store.get(task_id)


# ── Test 1: full echo lifecycle ──────────────────────────────────────────────


@pytest.mark.asyncio
async def test_task_submit_execute_complete() -> None:
    """Submit an echo task → LocalWorker picks it up → completes → result stored."""
    store, worker = _make_env()

    store.save(
        TaskRecord(
            task_id="test-echo-1",
            intent=json.dumps({"type": "echo", "message": "hello world"}),
        ),
    )

    await worker.start()
    try:
        final = await _wait_for_state(store, "test-echo-1", TaskState.completed)
    finally:
        await worker.stop()

    assert final is not None
    assert final.state == TaskState.completed
    result_data = json.loads(final.result)
    assert result_data["echo"] == "hello world"


# ── Test 2: shell task pipeline ──────────────────────────────────────────────


@pytest.mark.asyncio
async def test_shell_task_pipeline() -> None:
    """Submit a shell task → executes → captures stdout."""
    store, worker = _make_env()

    store.save(
        TaskRecord(
            task_id="test-shell-1",
            intent=json.dumps({"type": "shell", "command": "echo hello"}),
        ),
    )

    await worker.start()
    try:
        final = await _wait_for_state(store, "test-shell-1", TaskState.completed)
    finally:
        await worker.stop()

    assert final is not None
    assert final.state == TaskState.completed
    result_data = json.loads(final.result)
    assert result_data["stdout"] == "hello"
    assert result_data["returncode"] == 0


# ── Test 3: failed task pipeline ─────────────────────────────────────────────


@pytest.mark.asyncio
async def test_failed_task_pipeline() -> None:
    """Submit a failing shell task → retries exhaust → dead_letter with error."""
    store, worker = _make_env()

    store.save(
        TaskRecord(
            task_id="test-fail-1",
            intent=json.dumps({"type": "shell", "command": "false"}),
            retry_delay=0.1,
        ),
    )

    await worker.start()
    try:
        final = await _wait_for_state(
            store, "test-fail-1", TaskState.dead_letter, max_wait=10.0,
        )
    finally:
        await worker.stop()

    assert final is not None
    assert final.state == TaskState.dead_letter
    assert final.retry_count >= final.max_retries
    assert final.error  # non-empty error message
    assert "failed" in final.error.lower() or "rc=" in final.error.lower()


# ── Test 4: multiple concurrent tasks ────────────────────────────────────────


@pytest.mark.asyncio
async def test_concurrent_task_pipeline() -> None:
    """Submit 5 echo tasks → all complete concurrently."""
    store, worker = _make_env(max_concurrent=5)

    for i in range(5):
        store.save(
            TaskRecord(
                task_id=f"test-conc-{i}",
                intent=json.dumps({"type": "echo", "message": f"msg-{i}"}),
            ),
        )

    await worker.start()
    try:
        for i in range(5):
            final = await _wait_for_state(
                store,
                f"test-conc-{i}",
                TaskState.completed,
                max_wait=10.0,
            )
            assert final is not None, f"task test-conc-{i} did not complete"
            assert final.state == TaskState.completed
            result_data = json.loads(final.result)
            assert result_data["echo"] == f"msg-{i}"
    finally:
        await worker.stop()


# ── Test 5: task timeout ─────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_task_timeout_pipeline() -> None:
    """Submit a slow task with short timeout → retries exhaust → dead_letter."""
    store, worker = _make_env()

    store.save(
        TaskRecord(
            task_id="test-timeout-1",
            intent=json.dumps(
                {
                    "type": "shell",
                    "command": "sleep 30",
                    "timeout": 0.5,
                }
            ),
            retry_delay=0.1,
        ),
    )

    await worker.start()
    try:
        final = await _wait_for_state(
            store,
            "test-timeout-1",
            TaskState.dead_letter,
            max_wait=15.0,
        )
    finally:
        await worker.stop()

    assert final is not None
    assert final.state == TaskState.dead_letter
    assert final.retry_count >= final.max_retries
    assert "timed out" in final.error.lower()
