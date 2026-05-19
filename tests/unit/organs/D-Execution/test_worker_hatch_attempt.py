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
# Test Worker Hatch Attempt ≡ Test
# 内涵 ≝ {Test, Worker, Hatch, Attempt}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestWorkerHatchAttempt)}
# 功能 ⊢ {Test_Worker, Worker_Hatch, Hatch_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from threading import RLock
from unittest.mock import MagicMock

import pytest

from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState
from organs.D_Execution.organs.engine.worker_hatch_attempt import WorkerHatchAttempt


def _make_handle(worker_id: str = "worker_hatch_attempt_001") -> WorkerHandle:
    return WorkerHandle(
        worker_id=worker_id,
        spore_id="test-spore",
        pid=6363,
        state=WorkerState.ACTIVE,
        eu_budget=300.0,
        eu_consumed=0.0,
        capabilities=["test.capability.*"],
        process=None,
    )


def test_run_hatch_registers_placeholder_before_delegating_to_hatcher() -> None:
    workers: dict[str, WorkerHandle] = {}
    lock = RLock()
    logger = MagicMock()
    calls: list[tuple] = []
    handle = _make_handle()

    def _hatch_worker(
        spore_config: dict[str, object],
        task_prompt: str,
        eu_budget: float,
        soul_context: dict[str, object] | None,
    ) -> WorkerHandle:
        placeholder = workers["worker_test-spore_placeholder"]
        assert placeholder.state == WorkerState.HATCHING
        assert placeholder.pid == -1
        assert placeholder.spore_id == "test-spore"
        assert task_prompt == "do work"
        assert eu_budget == 123.0
        assert soul_context == {"control_plane": "test"}
        calls.append(("hatch_worker", spore_config["id"], task_prompt, eu_budget))
        return handle

    result = WorkerHatchAttempt().run_hatch(
        placeholder_id="worker_test-spore_placeholder",
        spore_id="test-spore",
        spore_config={"id": "test-spore"},
        task_prompt="do work",
        eu_budget=123.0,
        soul_context={"control_plane": "test"},
        workers=workers,
        lock=lock,
        ensure_result_collector=lambda: calls.append(("ensure_result_collector",)),
        ensure_watchdog=lambda: calls.append(("ensure_watchdog",)),
        hatch_worker=_hatch_worker,
        logger=logger,
    )

    assert result is handle
    assert "worker_test-spore_placeholder" in workers
    assert workers["worker_test-spore_placeholder"].state == WorkerState.HATCHING
    assert calls == [
        ("ensure_result_collector",),
        ("ensure_watchdog",),
        ("hatch_worker", "test-spore", "do work", 123.0),
    ]
    logger.error.assert_not_called()


def test_run_hatch_cleans_up_placeholder_when_hatcher_raises() -> None:
    workers: dict[str, WorkerHandle] = {}
    lock = RLock()
    logger = MagicMock()

    with pytest.raises(ValueError, match="boom"):
        WorkerHatchAttempt().run_hatch(
            placeholder_id="worker_test-spore_placeholder",
            spore_id="test-spore",
            spore_config={"id": "test-spore"},
            task_prompt="do work",
            eu_budget=123.0,
            soul_context=None,
            workers=workers,
            lock=lock,
            ensure_result_collector=lambda: None,
            ensure_watchdog=lambda: None,
            hatch_worker=lambda *args, **kwargs: (_ for _ in ()).throw(ValueError("boom")),
            logger=logger,
        )

    assert workers == {}
    logger.error.assert_called_once()
