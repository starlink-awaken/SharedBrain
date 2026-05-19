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
# Test Worker Hatch Finalizer ≡ Test
# 内涵 ≝ {Test, Worker, Hatch, Finalizer}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestWorkerHatchFinalizer)}
# 功能 ⊢ {Test_Worker, Worker_Hatch, Hatch_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from threading import RLock
from unittest.mock import MagicMock

from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState
from organs.D_Execution.organs.engine.worker_hatch_finalizer import (
    WorkerHatchFinalizer,
)


def _make_handle(
    worker_id: str = "worker_hatch_001",
    *,
    pid: int = 4242,
    state: WorkerState = WorkerState.ACTIVE,
) -> WorkerHandle:
    return WorkerHandle(
        worker_id=worker_id,
        spore_id="test-spore",
        pid=pid,
        state=state,
        eu_budget=250.0,
        eu_consumed=0.0,
        capabilities=["test.capability.*"],
        process=None,
    )


def test_finalize_hatch_registers_real_handle_and_emits_spawn_side_effects() -> None:
    placeholder = _make_handle("placeholder", pid=-1, state=WorkerState.HATCHING)
    handle = _make_handle()
    workers = {placeholder.worker_id: placeholder}
    thread_worker_ids: set[str] = set()
    lock = RLock()
    logger = MagicMock()
    calls: list[tuple] = []

    result = WorkerHatchFinalizer().finalize_hatch(
        placeholder_id=placeholder.worker_id,
        handle=handle,
        spore_id="test-spore",
        handler_type="internal_thread",
        workers=workers,
        thread_worker_ids=thread_worker_ids,
        lock=lock,
        persist_worker=lambda worker: calls.append(("persist_worker", worker.worker_id)),
        ensure_watchdog=lambda: calls.append(("ensure_watchdog",)),
        watch_worker=lambda worker: calls.append(("watch_worker", worker.worker_id)),
        emit_lifecycle_event=lambda event_type, payload: calls.append(
            ("emit_lifecycle_event", event_type, payload)
        ),
        store_agent_metadata=lambda worker_id, spore_id, pid: calls.append(
            ("store_agent_metadata", worker_id, spore_id, pid)
        ),
        logger=logger,
    )

    assert result is handle
    assert placeholder.worker_id not in workers
    assert workers[handle.worker_id] is handle
    assert thread_worker_ids == {handle.worker_id}
    assert calls == [
        ("persist_worker", handle.worker_id),
        ("ensure_watchdog",),
        ("watch_worker", handle.worker_id),
        (
            "emit_lifecycle_event",
            "worker.spawned",
            {"worker_id": handle.worker_id, "spore_id": "test-spore", "pid": handle.pid},
        ),
        ("store_agent_metadata", handle.worker_id, "test-spore", handle.pid),
    ]
    logger.info.assert_called_once()


def test_finalize_hatch_swallows_persistence_and_watch_errors() -> None:
    placeholder = _make_handle("placeholder", pid=-1, state=WorkerState.HATCHING)
    handle = _make_handle("worker_hatch_002", pid=5151)
    workers = {placeholder.worker_id: placeholder}
    lock = RLock()
    logger = MagicMock()
    calls: list[tuple] = []

    result = WorkerHatchFinalizer().finalize_hatch(
        placeholder_id=placeholder.worker_id,
        handle=handle,
        spore_id="test-spore",
        handler_type="cli_subprocess",
        workers=workers,
        thread_worker_ids=set(),
        lock=lock,
        persist_worker=lambda worker: (_ for _ in ()).throw(OSError("disk full")),
        ensure_watchdog=lambda: calls.append(("ensure_watchdog",)),
        watch_worker=lambda worker: (_ for _ in ()).throw(ValueError("bad watchdog")),
        emit_lifecycle_event=lambda event_type, payload: calls.append(
            ("emit_lifecycle_event", event_type, payload)
        ),
        store_agent_metadata=lambda worker_id, spore_id, pid: calls.append(
            ("store_agent_metadata", worker_id, spore_id, pid)
        ),
        logger=logger,
    )

    assert result is handle
    assert workers[handle.worker_id] is handle
    assert calls == [
        ("ensure_watchdog",),
        (
            "emit_lifecycle_event",
            "worker.spawned",
            {"worker_id": handle.worker_id, "spore_id": "test-spore", "pid": handle.pid},
        ),
        ("store_agent_metadata", handle.worker_id, "test-spore", handle.pid),
    ]
    logger.debug.assert_called_once_with("[SwarmLifecycleManager] State store save_worker failed")
    logger.warning.assert_called_once()
