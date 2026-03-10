from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for Hatcher._hatch_internal_thread — Phase 3A implementation.
  Covers thread spawning, ResultBus result delivery, custom executors, cancellation,
  EU budget enforcement, and SwarmLifecycleManager.list_active_threads().
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_InternalThread ≡ Test
# 内涵 ≝ {Test, InternalThread, Hatcher, ResultBus}
# 外延 ≝ {e | e ∈ D-Execution/engine ∧ tests(e, InternalThread)}
# 功能 ⊢ {Spawn, Execute, Post_Result, Cancel}
# =============================================================================

import sys
import threading
import time
from unittest.mock import MagicMock

import pytest

# ---------------------------------------------------------------------------
# sys.path bootstrap — ensures project root is importable
# ---------------------------------------------------------------------------
sys.path.insert(0, ".")
sys.path.insert(0, "organs/D-Execution/organs")
sys.path.insert(0, "organs/D-Execution/organs/engine")

# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------
from nucleus.interfaces.swarm import TaskResult, WorkerHandle, WorkerState

try:
    from organs.D_Execution.organs.engine.hatcher import (
        _INTERNAL_THREAD_EXECUTORS,
        Hatcher,
        register_internal_executor,
    )
except ImportError:
    from hatcher import (  # type: ignore[no-redef]
        _INTERNAL_THREAD_EXECUTORS,
        Hatcher,
        register_internal_executor,
    )

try:
    from organs.D_Execution.organs.engine.result_bus import ResultBus
except ImportError:
    from result_bus import ResultBus  # type: ignore[no-redef]

try:
    from organs.D_Execution.organs.swarm_lifecycle_manager import SwarmLifecycleManager
except ImportError:
    from swarm_lifecycle_manager import SwarmLifecycleManager  # type: ignore[no-redef]


# ---------------------------------------------------------------------------
# Fixtures & helpers
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def reset_result_bus_and_executors():
    """Isolate each test: reset ResultBus singleton + clear executor registry."""
    ResultBus.reset_instance()
    _INTERNAL_THREAD_EXECUTORS.clear()
    yield
    ResultBus.reset_instance()
    _INTERNAL_THREAD_EXECUTORS.clear()


def _internal_spore(
    spore_id: str = "internal-llm-swarm",
    eu_budget: float = 100.0,
    hatch_timeout_s: float = 5.0,
) -> dict:
    """Return a minimal internal_thread spore config dict."""
    return {
        "id": spore_id,
        "handler_type": "internal_thread",
        "capabilities": ["text.generation.*", "reasoning.*"],
        "cost_class": "medium",
        "default_eu_budget": eu_budget,
        "max_instances": 5,
        "hatch_timeout_s": hatch_timeout_s,
        "env_whitelist": [],
    }


def _wait_for_result(
    result_bus: ResultBus,
    worker_id: str,
    timeout: float = 5.0,
    poll_interval: float = 0.05,
) -> TaskResult | None:
    """Poll ResultBus until a result arrives for *worker_id* or timeout expires."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        results = result_bus.drain_results(worker_id)
        if results:
            return results[0]
        time.sleep(poll_interval)
    return None


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestInternalThreadHatch:
    """Core hatch behaviour — state, pid, uniqueness, EU."""

    def test_internal_thread_hatch_returns_active_handle(self):
        """Hatching an internal_thread spore returns a WorkerHandle in ACTIVE state."""
        hatcher = Hatcher()
        spore = _internal_spore()

        handle = hatcher.hatch(spore, "summarise this", eu_budget=50.0)

        assert isinstance(handle, WorkerHandle)
        assert handle.state == WorkerState.ACTIVE
        assert handle.spore_id == "internal-llm-swarm"
        assert handle.eu_budget == 50.0
        assert handle.process is None  # no subprocess

    def test_internal_thread_hatch_pid_is_thread_ident(self):
        """The handle.pid field holds the OS thread identifier (not a subprocess PID)."""
        hatcher = Hatcher()
        spore = _internal_spore()

        handle = hatcher.hatch(spore, "hello", eu_budget=10.0)

        # Thread idents are positive integers on CPython
        assert isinstance(handle.pid, int)
        assert handle.pid > 0

    def test_internal_thread_hatch_posts_result_to_result_bus(self):
        """The spawned thread posts exactly one TaskResult to ResultBus on completion."""
        hatcher = Hatcher()
        spore = _internal_spore()
        bus = ResultBus.get_instance()

        handle = hatcher.hatch(spore, "compute something", eu_budget=20.0)
        result = _wait_for_result(bus, handle.worker_id, timeout=5.0)

        assert result is not None, "No TaskResult posted within timeout"
        assert isinstance(result, TaskResult)
        assert result.worker_id == handle.worker_id

    def test_internal_thread_hatch_default_echo_output(self):
        """When no executor is registered, output contains the task_prompt prefix."""
        hatcher = Hatcher()
        spore = _internal_spore()
        bus = ResultBus.get_instance()
        prompt = "Explain quantum entanglement"

        handle = hatcher.hatch(spore, prompt, eu_budget=10.0)
        result = _wait_for_result(bus, handle.worker_id)

        assert result is not None
        assert result.success is True
        assert prompt[:50] in result.output  # default echo includes prompt

    def test_internal_thread_hatch_unique_worker_ids(self):
        """Multiple hatch() calls for the same spore produce distinct worker_ids."""
        hatcher = Hatcher()
        spore = _internal_spore()
        bus = ResultBus.get_instance()

        handles = [hatcher.hatch(spore, f"task {i}", eu_budget=10.0) for i in range(5)]
        ids = [h.worker_id for h in handles]

        assert len(set(ids)) == 5, "Duplicate worker_ids detected"

        # Drain results to avoid leftover state
        for h in handles:
            _wait_for_result(bus, h.worker_id, timeout=5.0)

    def test_internal_thread_hatch_respects_eu_budget(self):
        """eu_consumed in the TaskResult never exceeds eu_budget."""
        hatcher = Hatcher()
        spore = _internal_spore()
        bus = ResultBus.get_instance()
        budget = 0.05  # very tight budget

        handle = hatcher.hatch(spore, "light task", eu_budget=budget)
        result = _wait_for_result(bus, handle.worker_id)

        assert result is not None
        assert result.eu_consumed <= budget


class TestCustomExecutor:
    """Executor registration and invocation."""

    def test_register_internal_executor(self):
        """register_internal_executor stores the callable in the registry."""
        my_exec = MagicMock(return_value=("output", 0.9))
        register_internal_executor("my-spore", my_exec)
        assert _INTERNAL_THREAD_EXECUTORS["my-spore"] is my_exec

    def test_internal_thread_hatch_with_custom_executor(self):
        """A registered executor is called and its output reaches ResultBus."""
        spore_id = "internal-llm-swarm"
        expected_output = "custom executor result"
        expected_quality = 0.95

        def my_executor(prompt: str, ctx) -> tuple[str, float]:
            return expected_output, expected_quality

        register_internal_executor(spore_id, my_executor)

        hatcher = Hatcher()
        spore = _internal_spore(spore_id=spore_id)
        bus = ResultBus.get_instance()

        handle = hatcher.hatch(spore, "do something", eu_budget=10.0)
        result = _wait_for_result(bus, handle.worker_id)

        assert result is not None
        assert result.success is True
        assert result.output == expected_output
        assert result.quality_score == pytest.approx(expected_quality)

    def test_internal_thread_hatch_with_soul_context(self):
        """soul_context is forwarded to the executor."""
        spore_id = "internal-llm-swarm"
        received: list[dict] = []

        def ctx_executor(prompt: str, ctx) -> tuple[str, float]:
            received.append(ctx)
            return "done", 1.0

        register_internal_executor(spore_id, ctx_executor)

        soul = {"role_id": "oracle", "persona": "wise", "capabilities": [], "constraints": []}
        hatcher = Hatcher()
        spore = _internal_spore(spore_id=spore_id)
        bus = ResultBus.get_instance()

        handle = hatcher.hatch(spore, "with soul", eu_budget=10.0, soul_context=soul)
        result = _wait_for_result(bus, handle.worker_id)

        assert result is not None
        assert result.success is True
        assert len(received) == 1
        assert received[0] == soul

    def test_internal_thread_executor_exception_posts_failed_result(self):
        """An exception in the executor produces a failed TaskResult (success=False)."""
        spore_id = "internal-llm-swarm"

        def bad_executor(prompt: str, ctx) -> tuple[str, float]:
            raise RuntimeError("executor exploded")

        register_internal_executor(spore_id, bad_executor)

        hatcher = Hatcher()
        spore = _internal_spore(spore_id=spore_id)
        bus = ResultBus.get_instance()

        handle = hatcher.hatch(spore, "risky task", eu_budget=10.0)
        result = _wait_for_result(bus, handle.worker_id)

        assert result is not None
        assert result.success is False
        assert "executor exploded" in result.error
        assert result.eu_consumed == 0.0


class TestTermination:
    """Cancellation and termination of internal-thread workers."""

    def test_terminate_internal_thread_sets_cancel_event(self):
        """Calling terminate() on a thread worker sets the associated cancel Event."""
        hatcher = Hatcher()
        spore = _internal_spore()

        # Use a slow executor so the thread is still alive when we terminate.
        # We use an Event-based wait instead of time.sleep(30) so that:
        #  1. The test teardown can unblock the thread immediately (no 30 s leak).
        #  2. Hatcher._terminate_thread()'s 5 s join can time out, but the thread
        #     exits as soon as unblock_sleep is set at the end of the test.
        start_gate = threading.Event()
        unblock_sleep = threading.Event()  # unblocked in test teardown

        def slow_executor(prompt: str, ctx) -> tuple[str, float]:
            start_gate.set()
            # Wait until the test signals us (or 30 s safety net).
            unblock_sleep.wait(timeout=30)
            return "done", 0.5

        register_internal_executor("internal-llm-swarm", slow_executor)

        handle = hatcher.hatch(spore, "slow task", eu_budget=10.0)
        start_gate.wait(timeout=8.0)  # ensure thread started

        # Grab the cancel event before calling terminate
        cancel_event = hatcher._cancel_events.get(handle.worker_id)
        assert cancel_event is not None, "Cancel event not found in Hatcher"
        assert not cancel_event.is_set(), "Cancel event already set before terminate"

        try:
            hatcher.terminate(handle.worker_id, reason="test_cancel")

            assert cancel_event.is_set(), "Cancel event was not set after terminate()"
            assert handle.worker_id not in hatcher._threads
        finally:
            # Unblock the executor thread so it exits cleanly.  Without this
            # the daemon thread would sleep for up to 30 s after the test,
            # consuming a thread slot and potentially starving other resources
            # (e.g. watchdog Observer threads) in the same pytest process.
            unblock_sleep.set()

    def test_terminate_unknown_thread_raises_key_error(self):
        """Terminating a non-existent worker_id raises KeyError."""
        hatcher = Hatcher()
        with pytest.raises(KeyError):
            hatcher.terminate("ghost_worker_id_xyz")


class TestSwarmLifecycleManagerIntegration:
    """Integration tests via SwarmLifecycleManager."""

    def _make_manager(self, hatcher: Hatcher) -> SwarmLifecycleManager:
        """Build a SwarmLifecycleManager with a pre-built Hatcher."""
        # Use SporeRegistry that can load the real yaml
        try:
            from organs.D_Execution.organs.engine.spore_registry import SporeRegistry
        except ImportError:
            pass  # type: ignore[no-redef]
        return SwarmLifecycleManager(hatcher=hatcher)

    def test_swarm_manager_hatch_internal_thread_spore(self):
        """SwarmLifecycleManager.spawn() works with internal_thread spore config."""
        hatcher = Hatcher()
        bus = ResultBus.get_instance()

        # Build a manager but directly call _do_hatch with spore_config to bypass
        # SporeRegistry dependency on yaml file in test environment
        manager = SwarmLifecycleManager(hatcher=hatcher, spore_registry=MagicMock())

        spore = _internal_spore(spore_id="internal-llm-swarm")
        handle = manager._do_hatch(spore, "internal thread task", eu_budget=50.0)

        assert handle.state == WorkerState.ACTIVE
        assert handle.process is None

        # Wait for the auto-posted result
        result = _wait_for_result(bus, handle.worker_id)
        assert result is not None

    def test_list_active_threads_returns_thread_workers(self):
        """list_active_threads() includes only internal-thread WorkerHandles."""
        hatcher = Hatcher()
        bus = ResultBus.get_instance()
        manager = SwarmLifecycleManager(hatcher=hatcher, spore_registry=MagicMock())

        # Use a blocking executor so the thread stays alive during our check
        block = threading.Event()
        released = threading.Event()

        def blocking_executor(prompt: str, ctx) -> tuple[str, float]:
            released.set()
            block.wait(timeout=10)
            return "unblocked", 0.7

        register_internal_executor("internal-llm-swarm", blocking_executor)

        spore = _internal_spore(spore_id="internal-llm-swarm")
        handle = manager._do_hatch(spore, "blocking task", eu_budget=50.0)

        # Wait for thread to start
        released.wait(timeout=8.0)

        active_threads = manager.list_active_threads()
        assert any(h.worker_id == handle.worker_id for h in active_threads), (
            f"Expected '{handle.worker_id}' in list_active_threads(), "
            f"got: {[h.worker_id for h in active_threads]}"
        )

        # Cleanup: unblock and wait for result
        block.set()
        _wait_for_result(bus, handle.worker_id, timeout=5.0)
