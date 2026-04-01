from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for WorkerPool auto-scaling — config, submit/result, metrics,
  scale-up/down predicates, concurrency, shutdown, and error resilience.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Tags:
- worker-pool
- autoscaling
- asyncio
- AGENT-02
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_WorkerPool ≡ Test
# 内涵 ≝ {Config, Submit, Result, Scale, Shutdown}
# 外延 ≝ {t | t ∈ D-Execution/engine ∧ tests(t, WorkerPool)}
# 功能 ⊢ {VerifyConfig, VerifySubmit, VerifyScale, VerifyShutdown}
# =============================================================================

import asyncio
import importlib.util
import sys
import types
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

_PROJECT_ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])


# ---------------------------------------------------------------------------
# Stub both BaseMembrane import paths before importing target
# ---------------------------------------------------------------------------
def _ensure_stub_membrane() -> None:
    """Insert a minimal BaseMembrane stub if the real package is unavailable."""
    pkg_chain = [
        "nucleus",
        "nucleus.Z_Microkernel",
        "nucleus.Z_Microkernel.gateways",
        "nucleus.Z_Microkernel.gateways.base_membrane",
        "nucleus.Z_Microkernel.organs",
        "nucleus.Z_Microkernel.organs.base_membrane",
    ]
    package_names = {
        "nucleus",
        "nucleus.Z_Microkernel",
        "nucleus.Z_Microkernel.gateways",
        "nucleus.Z_Microkernel.organs",
    }
    for pkg in pkg_chain:
        if pkg not in sys.modules:
            mod = types.ModuleType(pkg)
            if pkg in package_names:
                mod.__path__ = []  # type: ignore[attr-defined]
            sys.modules[pkg] = mod
    legacy_bm_mod = sys.modules["nucleus.Z_Microkernel.gateways.base_membrane"]
    canonical_bm_mod = sys.modules["nucleus.Z_Microkernel.organs.base_membrane"]
    base_membrane_cls = getattr(canonical_bm_mod, "BaseMembrane", None)
    if base_membrane_cls is None:
        base_membrane_cls = getattr(legacy_bm_mod, "BaseMembrane", None)
    if base_membrane_cls is None:

        class BaseMembrane:  # noqa: D101
            def __init__(self, metadata_path: str = "unknown") -> None:
                self.metadata_path = metadata_path

        base_membrane_cls = BaseMembrane

    legacy_bm_mod.BaseMembrane = base_membrane_cls
    canonical_bm_mod.BaseMembrane = base_membrane_cls
    sys.modules["nucleus.Z_Microkernel.gateways"].BaseMembrane = base_membrane_cls
    sys.modules["nucleus.Z_Microkernel.organs"].BaseMembrane = base_membrane_cls


_ensure_stub_membrane()

from organs.D_Execution.organs.engine.worker_pool import WorkerPool, WorkerPoolConfig  # noqa: E402

# ===========================================================================
# Helpers
# ===========================================================================


def make_pool(
    min_size: int = 1,
    max_size: int = 5,
    scale_up_threshold: int = 3,
    scale_down_delay: float = 30.0,
    worker_timeout: float = 10.0,
) -> WorkerPool:
    cfg = WorkerPoolConfig(
        min_size=min_size,
        max_size=max_size,
        scale_up_threshold=scale_up_threshold,
        scale_down_delay=scale_down_delay,
        worker_timeout=worker_timeout,
    )
    return WorkerPool(cfg)


# ===========================================================================
# 1. WorkerPoolConfig — defaults and custom values
# ===========================================================================


class TestWorkerPoolConfig:
    def test_default_values(self) -> None:
        cfg = WorkerPoolConfig()
        assert cfg.min_size == 2
        assert cfg.max_size == 10
        assert cfg.scale_up_threshold == 3
        assert cfg.scale_down_delay == 30.0
        assert cfg.worker_timeout == 120.0

    def test_custom_values(self) -> None:
        cfg = WorkerPoolConfig(
            min_size=4,
            max_size=20,
            scale_up_threshold=5,
            scale_down_delay=60.0,
            worker_timeout=30.0,
        )
        assert cfg.min_size == 4
        assert cfg.max_size == 20
        assert cfg.scale_up_threshold == 5
        assert cfg.scale_down_delay == 60.0
        assert cfg.worker_timeout == 30.0


# ===========================================================================
# 2. WorkerPool initialisation
# ===========================================================================


class TestWorkerPoolInit:
    @pytest.mark.asyncio
    async def test_starts_min_size_workers(self) -> None:
        pool = make_pool(min_size=2)
        await pool.start()
        try:
            metrics = pool.get_metrics()
            assert metrics["active_workers"] == 2
        finally:
            await pool.shutdown(timeout=5.0)

    @pytest.mark.asyncio
    async def test_queue_depth_zero_on_start(self) -> None:
        pool = make_pool(min_size=1)
        await pool.start()
        try:
            assert pool.get_metrics()["queue_depth"] == 0
        finally:
            await pool.shutdown(timeout=5.0)


# ===========================================================================
# 3. submit() — returns a string task_id
# ===========================================================================


class TestSubmit:
    @pytest.mark.asyncio
    async def test_submit_returns_string(self) -> None:
        pool = make_pool()
        await pool.start()
        try:
            task_id = await pool.submit({"op": "noop"})
            assert isinstance(task_id, str)
            assert len(task_id) > 0
        finally:
            await pool.shutdown(timeout=5.0)

    @pytest.mark.asyncio
    async def test_task_ids_are_unique(self) -> None:
        pool = make_pool(min_size=2)
        await pool.start()
        try:
            ids = [await pool.submit({"i": i}) for i in range(20)]
            assert len(set(ids)) == 20, "task_ids must be globally unique"
        finally:
            await pool.shutdown(timeout=5.0)


# ===========================================================================
# 4. get_result() — returns within timeout
# ===========================================================================


class TestGetResult:
    @pytest.mark.asyncio
    async def test_result_returned_in_time(self) -> None:
        pool = make_pool(min_size=1)
        await pool.start()
        try:
            task_id = await pool.submit({"echo": "hello"})
            result = await pool.get_result(task_id, timeout=5.0)
            assert result["status"] == "done"
        finally:
            await pool.shutdown(timeout=5.0)

    @pytest.mark.asyncio
    async def test_result_contains_task_payload(self) -> None:
        pool = make_pool(min_size=1)
        await pool.start()
        try:
            payload = {"key": "value", "num": 42}
            task_id = await pool.submit(payload)
            result = await pool.get_result(task_id, timeout=5.0)
            assert result["status"] == "done"
            assert result["result"] == payload
        finally:
            await pool.shutdown(timeout=5.0)

    @pytest.mark.asyncio
    async def test_unknown_task_id_returns_error(self) -> None:
        pool = make_pool(min_size=1)
        await pool.start()
        try:
            result = await pool.get_result("nonexistent-id", timeout=1.0)
            assert result["status"] == "error"
        finally:
            await pool.shutdown(timeout=5.0)


# ===========================================================================
# 5. get_metrics() — returns active_workers and queue_depth
# ===========================================================================


class TestGetMetrics:
    @pytest.mark.asyncio
    async def test_metrics_keys_present(self) -> None:
        pool = make_pool(min_size=2)
        await pool.start()
        try:
            m = pool.get_metrics()
            assert "active_workers" in m
            assert "queue_depth" in m
            assert "processed_total" in m
        finally:
            await pool.shutdown(timeout=5.0)

    @pytest.mark.asyncio
    async def test_processed_total_increments(self) -> None:
        pool = make_pool(min_size=1)
        await pool.start()
        try:
            n = 3
            ids = [await pool.submit({"i": i}) for i in range(n)]
            for tid in ids:
                await pool.get_result(tid, timeout=5.0)
            assert pool.get_metrics()["processed_total"] == n
        finally:
            await pool.shutdown(timeout=5.0)


# ===========================================================================
# 6. _should_scale_up() predicate
# ===========================================================================


class TestScaleUpPredicate:
    @pytest.mark.asyncio
    async def test_scale_up_when_queue_exceeds_threshold(self) -> None:
        pool = make_pool(min_size=1, max_size=5, scale_up_threshold=3)
        await pool.start()
        try:
            # Block pool so tasks pile up
            pool._running = False  # pause workers
            for _ in range(3):
                pool._queue.put_nowait(("fake-id", {}))
            assert pool._should_scale_up() is True
        finally:
            pool._running = True
            await pool.shutdown(timeout=2.0)

    def test_no_scale_up_below_threshold(self) -> None:
        pool = make_pool(min_size=1, max_size=5, scale_up_threshold=3)
        # Queue is empty → depth = 0 < threshold
        assert pool._should_scale_up() is False

    def test_no_scale_up_at_max_size(self) -> None:
        pool = make_pool(min_size=2, max_size=2, scale_up_threshold=1)
        # Manually set slot count to max
        pool._slots = {0: None, 1: None}  # type: ignore[assignment]
        pool._queue.put_nowait(("id", {}))
        assert pool._should_scale_up() is False


# ===========================================================================
# 7. _should_scale_down() predicate
# ===========================================================================


class TestScaleDownPredicate:
    def test_no_scale_down_at_min_size(self) -> None:
        pool = make_pool(min_size=2, max_size=5, scale_down_delay=10.0)
        pool._slots = {0: None, 1: None}  # type: ignore[assignment]
        pool._idle_ticks = {0: 100, 1: 100}
        assert pool._should_scale_down() is False

    def test_scale_down_when_idle_above_min(self) -> None:
        pool = make_pool(min_size=1, max_size=5, scale_down_delay=10.0)
        # ticks_threshold = 10 / 5 = 2
        pool._slots = {0: None, 1: None, 2: None}  # type: ignore[assignment]
        pool._idle_ticks = {0: 0, 1: 0, 2: 5}  # slot 2 is very idle
        assert pool._should_scale_down() is True

    def test_no_scale_down_when_not_idle_enough(self) -> None:
        pool = make_pool(min_size=1, max_size=5, scale_down_delay=60.0)
        # ticks_threshold = 60 / 5 = 12
        pool._slots = {0: None, 1: None}  # type: ignore[assignment]
        pool._idle_ticks = {0: 0, 1: 3}  # 3 < 12
        assert pool._should_scale_down() is False


# ===========================================================================
# 8. Concurrent submit — correctness under load
# ===========================================================================


class TestConcurrentSubmit:
    @pytest.mark.asyncio
    async def test_concurrent_submits_all_complete(self) -> None:
        pool = make_pool(min_size=3, max_size=5)
        await pool.start()
        try:
            n = 10
            task_ids = await asyncio.gather(*[pool.submit({"idx": i}) for i in range(n)])
            results = await asyncio.gather(
                *[pool.get_result(tid, timeout=10.0) for tid in task_ids]
            )
            done = [r for r in results if r["status"] == "done"]
            assert len(done) == n
        finally:
            await pool.shutdown(timeout=10.0)


# ===========================================================================
# 9. shutdown() — cleans up all slots
# ===========================================================================


class TestShutdown:
    @pytest.mark.asyncio
    async def test_slots_empty_after_shutdown(self) -> None:
        pool = make_pool(min_size=2)
        await pool.start()
        assert len(pool._slots) == 2
        await pool.shutdown(timeout=5.0)
        assert len(pool._slots) == 0

    @pytest.mark.asyncio
    async def test_double_shutdown_is_safe(self) -> None:
        pool = make_pool(min_size=1)
        await pool.start()
        await pool.shutdown(timeout=5.0)
        # Second shutdown must not raise
        await pool.shutdown(timeout=2.0)


# ===========================================================================
# 10. Error resilience — faulty task does not crash the pool
# ===========================================================================


class TestErrorResilience:
    @pytest.mark.asyncio
    async def test_error_task_recorded_not_crash(self) -> None:
        """A task that raises must mark result as error, not kill the pool."""

        class FaultyPool(WorkerPool):
            async def _execute_task(self, task: dict) -> dict:
                if task.get("fail"):
                    raise RuntimeError("intentional failure")
                return task

        cfg = WorkerPoolConfig(min_size=1, max_size=3, worker_timeout=5.0)
        pool = FaultyPool(cfg)
        await pool.start()
        try:
            bad_id = await pool.submit({"fail": True})
            good_id = await pool.submit({"ok": True})

            bad_result = await pool.get_result(bad_id, timeout=5.0)
            good_result = await pool.get_result(good_id, timeout=5.0)

            assert bad_result["status"] == "error"
            assert good_result["status"] == "done"
            # Pool is still alive
            assert pool.get_metrics()["active_workers"] >= 1
        finally:
            await pool.shutdown(timeout=5.0)
