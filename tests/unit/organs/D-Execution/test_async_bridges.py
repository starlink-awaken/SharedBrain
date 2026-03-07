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
# Test Async Bridges ≡ Test
# 内涵 ≝ {Test, Async, Bridges}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestAsyncBridges)}
# 功能 ⊢ {Test_Async, Async_Bridges, Bridges_Init}
# =============================================================================

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Async/sync bridge integration tests for D-Execution engine
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/organ-contract-v1.md
---

Tests for the async/sync bridge patterns in D-Execution:
- ExecutionScheduler is intentionally SYNC (callable from any context)
- ExecutionCoordinator exposes async methods (call, agent_call_tool, etc.)
- Bridges allow sync scheduler methods to be awaited via run_in_executor
"""
import asyncio
import threading

import pytest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_scheduler(tmp_path):
    """Return a fresh ExecutionScheduler backed by a temp DB."""
    import sys
    sys.path.insert(0, "organs/D-Execution/organs")
    sys.path.insert(0, "nucleus/Z-Microkernel/organs")
    from execution_scheduler import ExecutionScheduler
    db = str(tmp_path / "tasks.db")
    sandbox = str(tmp_path / "sandboxes")
    return ExecutionScheduler(db_path=db, sandbox_root=sandbox)


# ---------------------------------------------------------------------------
# Test class
# ---------------------------------------------------------------------------

class TestAsyncBridges:
    """Tests for async/sync bridge wrappers in D-Execution."""

    # ------------------------------------------------------------------
    # 1. Sync-first contract: scheduler methods are synchronous
    # ------------------------------------------------------------------
    def test_scheduler_submit_is_synchronous(self, tmp_path):
        """ExecutionScheduler.submit_task must return a task_id without event loop."""
        sched = _make_scheduler(tmp_path)
        task_id = sched.submit_task("agent-1", "echo hello", {"k": "v"})
        assert isinstance(task_id, str)
        assert task_id.startswith("TASK-")

    # ------------------------------------------------------------------
    # 2. Sync task runs safely from a background thread
    # ------------------------------------------------------------------
    def test_sync_task_runs_in_thread(self, tmp_path):
        """Synchronous submit_task must be safe to call from a background thread."""
        sched = _make_scheduler(tmp_path)
        results = []
        errors = []

        def worker():
            try:
                tid = sched.submit_task("agent-thread", "ls", {})
                results.append(tid)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        t = threading.Thread(target=worker)
        t.start()
        t.join(timeout=5)

        assert not errors, f"Thread raised: {errors}"
        assert len(results) == 1
        assert results[0].startswith("TASK-")

    # ------------------------------------------------------------------
    # 3. Async wrapper via run_in_executor bridges sync→async
    # ------------------------------------------------------------------
    @pytest.mark.asyncio
    async def test_async_wrapper_run_in_executor(self, tmp_path):
        """Sync scheduler method can be awaited via loop.run_in_executor."""
        sched = _make_scheduler(tmp_path)
        loop = asyncio.get_event_loop()

        task_id = await loop.run_in_executor(
            None,
            sched.submit_task,
            "agent-async",
            "ping",
            {"mode": "async_bridge"},
        )

        assert task_id.startswith("TASK-")

    # ------------------------------------------------------------------
    # 4. ExecutionCoordinator.call is a coroutine
    # ------------------------------------------------------------------
    def test_coordinator_call_is_coroutine(self):
        """ExecutionCoordinator.call must be an async method (coroutine function)."""
        import sys
        sys.path.insert(0, "organs/D-Execution/organs")
        sys.path.insert(0, "nucleus/Z-Microkernel/organs")
        from execution_coordinator import ExecutionCoordinator

        coord = ExecutionCoordinator.__new__(ExecutionCoordinator)
        assert asyncio.iscoroutinefunction(coord.call), (
            "ExecutionCoordinator.call must be declared with 'async def'"
        )

    # ------------------------------------------------------------------
    # 5. Async tasks can be scheduled concurrently without blocking
    # ------------------------------------------------------------------
    @pytest.mark.asyncio
    async def test_concurrent_async_tasks_scheduled(self, tmp_path):
        """Multiple async bridge calls should complete concurrently."""
        sched = _make_scheduler(tmp_path)
        loop = asyncio.get_event_loop()

        async def submit_one(agent_id: str):
            return await loop.run_in_executor(
                None, sched.submit_task, agent_id, "work", {}
            )

        task_ids = await asyncio.gather(
            submit_one("agent-a"),
            submit_one("agent-b"),
            submit_one("agent-c"),
        )

        assert len(task_ids) == 3
        assert len(set(task_ids)) == 3, "All task IDs must be unique"

    # ------------------------------------------------------------------
    # 6. Metrics incremented when tasks complete via bridge path
    # ------------------------------------------------------------------
    def test_metrics_increment_via_sync_path(self, tmp_path):
        """tasks_queued and tasks_completed counters must track sync lifecycle."""
        sched = _make_scheduler(tmp_path)

        task_id = sched.submit_task("agent-x", "compute", {})
        assert sched._metrics["tasks_queued"] == 1

        sched.start_task(task_id)
        sched.complete_task(task_id)
        assert sched._metrics["tasks_completed"] == 1
        assert sched._metrics["tasks_failed"] == 0

    # ------------------------------------------------------------------
    # 7. health_check exposes metrics dict (throughput visibility)
    # ------------------------------------------------------------------
    def test_health_check_exposes_metrics(self, tmp_path):
        """health_check() must include a 'metrics' key with throughput counters."""
        sched = _make_scheduler(tmp_path)
        hc = sched.health_check()

        assert "metrics" in hc, "health_check must expose 'metrics'"
        metrics = hc["metrics"]
        for key in ("tasks_queued", "tasks_completed", "tasks_failed", "avg_latency_ms"):
            assert key in metrics, f"metrics must contain '{key}'"

    # ------------------------------------------------------------------
    # 8. Threat-level response pauses new task acceptance at level >= 3
    # ------------------------------------------------------------------
    def test_threat_level_pauses_coordinator(self):
        """check_threat_level(3+) must set pause_new_tasks=True."""
        import sys
        sys.path.insert(0, "organs/D-Execution/organs")
        sys.path.insert(0, "nucleus/Z-Microkernel/organs")
        from execution_coordinator import ExecutionCoordinator

        coord = ExecutionCoordinator.__new__(ExecutionCoordinator)
        # Wire minimal state so check_threat_level doesn't depend on full init
        coord.execution_log = []

        # Below threshold — no pause
        safe = coord.check_threat_level(2)
        assert safe["pause_new_tasks"] is False
        assert safe["action"] == "none"

        # At threshold — pause
        warn = coord.check_threat_level(3)
        assert warn["pause_new_tasks"] is True
        assert warn["action"] == "pause_new_tasks"

        # Above threshold — still pause
        crit = coord.check_threat_level(5)
        assert crit["pause_new_tasks"] is True
