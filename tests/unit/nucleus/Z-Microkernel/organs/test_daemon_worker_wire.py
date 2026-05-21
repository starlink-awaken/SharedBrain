from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Daemon Worker Wire ≡ Test
# 内涵 ≝ {Test, Daemon, Worker, Wire}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDaemonWorkerWire)}
# 功能 ⊢ {Test_Daemon, Daemon_Worker, Worker_Init}
# =============================================================================



import ast
import asyncio
import importlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from nucleus.Z_Microkernel.infrastructure.bos_daemon import api as daemon_api


@pytest.fixture(autouse=True)
def _isolate_bos_root(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))


def _has_module_scope_bos_root_mutation(source: str) -> bool:
    tree = ast.parse(source)
    for node in tree.body:
        if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Call):
            continue
        call = node.value
        if not isinstance(call.func, ast.Attribute) or call.func.attr != "setdefault":
            continue
        env_obj = call.func.value
        if (
            not isinstance(env_obj, ast.Attribute)
            or env_obj.attr != "environ"
            or not isinstance(env_obj.value, ast.Name)
            or env_obj.value.id != "os"
        ):
            continue
        if call.args and isinstance(call.args[0], ast.Constant) and call.args[0].value == "BOS_ROOT":
            return True
    return False


def test_no_module_scope_bos_root_mutation() -> None:
    source = Path(__file__).read_text(encoding="utf-8")
    assert not _has_module_scope_bos_root_mutation(source)


class TestStartLocalWorker:
    """Tests for _start_local_worker helper."""

    def test_returns_worker_when_importable(self, tmp_path, monkeypatch):
        """LocalWorker is created and returned when D-Execution is available."""
        monkeypatch.setenv("BOS_ROOT", str(tmp_path))

        async def _run():
            worker = daemon_api._start_local_worker()
            assert worker is not None
            # Allow the start() task to execute
            await asyncio.sleep(0)
            assert worker._running is True
            await worker.stop()
            return worker

        loop = asyncio.new_event_loop()
        try:
            worker = loop.run_until_complete(_run())
            assert worker is not None
        finally:
            loop.close()

    def test_returns_none_on_import_error(self):
        """Returns None gracefully when D-Execution is missing."""
        original_import_module = importlib.import_module

        def _block_import(name, *args, **kwargs):
            if "local_worker" in name:
                raise ImportError("mocked")
            return original_import_module(name, *args, **kwargs)

        with patch("importlib.import_module", side_effect=_block_import):
            worker = daemon_api._start_local_worker()
            assert worker is None

    def test_creates_db_directory(self, tmp_path, monkeypatch):
        """Ensure the execution db directory is created."""
        monkeypatch.setenv("BOS_ROOT", str(tmp_path))

        async def _run():
            worker = daemon_api._start_local_worker()
            if worker:
                await asyncio.sleep(0)
                await worker.stop()

        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(_run())
        finally:
            loop.close()
        expected = tmp_path / "data" / "db" / "organs" / "execution"
        assert expected.is_dir()


class TestCheckWorkersLocalWorker:
    """Tests for _check_workers() reporting LocalWorker status."""

    def test_includes_local_worker_when_set(self, monkeypatch):
        """_check_workers includes local_worker info when available."""
        mock_worker = MagicMock()
        mock_worker._running = True
        mock_worker._tasks = {MagicMock(), MagicMock()}
        monkeypatch.setattr(daemon_api, "_local_worker", mock_worker)

        info = daemon_api._check_workers()
        assert "local_worker" in info
        assert info["local_worker"]["running"] is True
        assert info["local_worker"]["active_tasks"] == 2

    def test_excludes_local_worker_when_none(self, monkeypatch):
        """_check_workers omits local_worker info when not available."""
        monkeypatch.setattr(daemon_api, "_local_worker", None)

        info = daemon_api._check_workers()
        assert "local_worker" not in info


class TestLifespanWorkerIntegration:
    """Tests for the lifespan hook worker integration."""

    @pytest.mark.asyncio
    async def test_lifespan_starts_and_stops_worker(self, monkeypatch, tmp_path):
        """Lifespan context starts LocalWorker and stops it on exit."""
        monkeypatch.setenv("BOS_ROOT", str(tmp_path))
        monkeypatch.setattr(daemon_api, "_register_rate_limiter", lambda: None)

        mock_worker = AsyncMock()
        mock_worker._running = True
        mock_worker._tasks = set()
        mock_worker.stop = AsyncMock()

        monkeypatch.setattr(
            daemon_api,
            "_start_local_worker",
            lambda: mock_worker,
        )
        # Suppress heartbeat_loop to avoid side effects
        monkeypatch.setattr(
            daemon_api,
            "heartbeat_loop",
            AsyncMock(side_effect=asyncio.CancelledError),
        )

        async with daemon_api._lifespan(daemon_api.app):
            pass

        mock_worker.stop.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_lifespan_tolerates_no_worker(self, monkeypatch):
        """Lifespan continues normally when _start_local_worker returns None."""
        monkeypatch.setattr(daemon_api, "_register_rate_limiter", lambda: None)
        monkeypatch.setattr(daemon_api, "_start_local_worker", lambda: None)
        monkeypatch.setattr(
            daemon_api,
            "heartbeat_loop",
            AsyncMock(side_effect=asyncio.CancelledError),
        )

        async with daemon_api._lifespan(daemon_api.app):
            pass  # should not raise

    @pytest.mark.asyncio
    async def test_lifespan_shutdown_times_out_stubborn_heartbeat_and_still_stops_worker(
        self, monkeypatch, caplog
    ):
        """Heartbeat shutdown should be bounded so worker stop still runs."""
        monkeypatch.setattr(daemon_api, "_register_rate_limiter", lambda: None)
        monkeypatch.setattr(daemon_api, "_LIFESPAN_SHUTDOWN_TIMEOUT_SECONDS", 0.01)

        mock_worker = AsyncMock()
        mock_worker._running = True
        mock_worker._tasks = set()
        mock_worker.stop = AsyncMock()
        heartbeat_can_exit = asyncio.Event()
        heartbeat_task: asyncio.Task[None] | None = None

        monkeypatch.setattr(daemon_api, "_start_local_worker", lambda: mock_worker)

        async def _stubborn_heartbeat() -> None:
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                await heartbeat_can_exit.wait()

        def _start_stubborn_heartbeat_task() -> asyncio.Task[None]:
            nonlocal heartbeat_task
            heartbeat_task = asyncio.create_task(_stubborn_heartbeat(), name="stubborn-heartbeat")
            return heartbeat_task

        monkeypatch.setattr(
            daemon_api,
            "_start_heartbeat_task",
            _start_stubborn_heartbeat_task,
        )
        caplog.set_level("WARNING", logger=daemon_api._log.name)

        async def _run_lifespan() -> None:
            async with daemon_api._lifespan(daemon_api.app):
                await asyncio.sleep(0)

        await asyncio.wait_for(_run_lifespan(), timeout=0.5)
        heartbeat_can_exit.set()
        assert heartbeat_task is not None
        await asyncio.wait_for(heartbeat_task, timeout=0.1)

        mock_worker.stop.assert_awaited_once()
        assert "heartbeat shutdown timed out" in caplog.text

    @pytest.mark.asyncio
    async def test_lifespan_shutdown_times_out_slow_worker_stop(self, monkeypatch, caplog):
        """Worker shutdown should be bounded instead of hanging forever."""
        monkeypatch.setattr(daemon_api, "_register_rate_limiter", lambda: None)
        monkeypatch.setattr(daemon_api, "_LIFESPAN_SHUTDOWN_TIMEOUT_SECONDS", 0.01)

        mock_worker = AsyncMock()
        mock_worker._running = True
        mock_worker._tasks = set()

        async def _hang_forever() -> None:
            await asyncio.Event().wait()

        mock_worker.stop = AsyncMock(side_effect=_hang_forever)

        monkeypatch.setattr(daemon_api, "_start_local_worker", lambda: mock_worker)
        monkeypatch.setattr(
            daemon_api,
            "heartbeat_loop",
            AsyncMock(side_effect=asyncio.CancelledError),
        )
        caplog.set_level("WARNING", logger=daemon_api._log.name)

        async def _run_lifespan() -> None:
            async with daemon_api._lifespan(daemon_api.app):
                pass

        await asyncio.wait_for(_run_lifespan(), timeout=0.5)

        assert "local worker shutdown timed out" in caplog.text

    @pytest.mark.asyncio
    async def test_lifespan_stops_hatcher_watchdog_swarm_and_llm_runtime(self, monkeypatch):
        """Shutdown tears down auxiliary daemon runtime, not only the local worker."""
        monkeypatch.setattr(daemon_api, "_register_rate_limiter", lambda: None)
        order: list[str] = []

        mock_worker = AsyncMock()
        mock_worker._running = True
        mock_worker._tasks = set()

        async def _record_local_worker_stop(_worker) -> None:
            order.append("local_worker.stop")

        monkeypatch.setattr(daemon_api, "_start_local_worker", lambda: mock_worker)
        monkeypatch.setattr(daemon_api, "_stop_worker_with_timeout", _record_local_worker_stop)

        async def _record_heartbeat_cancel(_task, *, name: str) -> None:
            order.append(f"{name}.cancel")

        monkeypatch.setattr(daemon_api, "_cancel_task_with_timeout", _record_heartbeat_cancel)
        monkeypatch.setattr(daemon_api, "_start_heartbeat_task", lambda: asyncio.create_task(asyncio.sleep(3600)))

        llm_stop_event = MagicMock()
        llm_worker = MagicMock()
        llm_worker._stop_event = llm_stop_event
        llm_worker.shutdown.side_effect = lambda: order.append("llm.shutdown")
        llm_thread = MagicMock()
        llm_thread.join.side_effect = lambda timeout=None: order.append(f"llm.join:{timeout}")
        llm_thread.is_alive.return_value = False

        def _start_llm_worker() -> None:
            daemon_api._llm_worker_ref.clear()
            daemon_api._llm_worker_ref["worker"] = llm_worker
            daemon_api._llm_worker_ref["thread"] = llm_thread

        monkeypatch.setattr(daemon_api, "_start_llm_worker", _start_llm_worker)

        watchdog = MagicMock()
        watchdog.stop.side_effect = lambda: order.append("watchdog.stop")
        hatcher = MagicMock()
        hatcher.shutdown.side_effect = lambda: order.append("hatcher.shutdown")

        def _start_hatcher() -> None:
            daemon_api._hatcher_ref.clear()
            daemon_api._hatcher_ref["instance"] = hatcher
            daemon_api._hatcher_ref["watchdog"] = watchdog

        monkeypatch.setattr(daemon_api, "_start_hatcher", _start_hatcher)

        swarm_module = importlib.import_module(
            "nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm"
        )
        monkeypatch.setattr(swarm_module, "start_swarm_standby_workers", lambda: None)
        monkeypatch.setattr(
            swarm_module,
            "stop_swarm_standby_workers",
            lambda: order.append("swarm.stop"),
        )

        async with daemon_api._lifespan(daemon_api.app):
            pass

        llm_stop_event.set.assert_called_once()
        assert "llm.shutdown" in order
        assert any(item.startswith("llm.join:") for item in order)
        assert order.index("watchdog.stop") < order.index("swarm.stop") < order.index("hatcher.shutdown")

    @pytest.mark.asyncio
    async def test_lifespan_shutdown_continues_after_swarm_stop_failure(self, monkeypatch, caplog):
        """Auxiliary teardown remains symmetric even when one cleanup step fails."""
        monkeypatch.setattr(daemon_api, "_register_rate_limiter", lambda: None)
        caplog.set_level("WARNING", logger=daemon_api._log.name)

        mock_worker = AsyncMock()
        mock_worker._running = True
        mock_worker._tasks = set()
        monkeypatch.setattr(daemon_api, "_start_local_worker", lambda: mock_worker)
        monkeypatch.setattr(daemon_api, "_start_heartbeat_task", lambda: asyncio.create_task(asyncio.sleep(3600)))
        monkeypatch.setattr(
            daemon_api,
            "_cancel_task_with_timeout",
            AsyncMock(),
        )
        monkeypatch.setattr(
            daemon_api,
            "_stop_worker_with_timeout",
            AsyncMock(),
        )

        llm_worker = MagicMock()
        llm_worker._stop_event = MagicMock()
        llm_thread = MagicMock()
        llm_thread.is_alive.return_value = False

        monkeypatch.setattr(
            daemon_api,
            "_start_llm_worker",
            lambda: daemon_api._llm_worker_ref.update({"worker": llm_worker, "thread": llm_thread}),
        )

        watchdog = MagicMock()
        hatcher = MagicMock()
        monkeypatch.setattr(
            daemon_api,
            "_start_hatcher",
            lambda: daemon_api._hatcher_ref.update({"instance": hatcher, "watchdog": watchdog}),
        )

        swarm_module = importlib.import_module(
            "nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm"
        )
        monkeypatch.setattr(swarm_module, "start_swarm_standby_workers", lambda: None)

        def _broken_stop() -> None:
            raise RuntimeError("swarm stop failed")

        monkeypatch.setattr(swarm_module, "stop_swarm_standby_workers", _broken_stop)

        async with daemon_api._lifespan(daemon_api.app):
            pass

        watchdog.stop.assert_called_once()
        hatcher.shutdown.assert_called_once()
        llm_worker.shutdown.assert_called_once()
        assert "swarm standby shutdown failed" in caplog.text

    @pytest.mark.asyncio
    async def test_lifespan_metrics_persistence_uses_stable_root_when_bos_root_unset(
        self, monkeypatch, tmp_path
    ):
        """Metrics snapshot paths should still resolve from the repository root."""
        monkeypatch.delenv("BOS_ROOT", raising=False)
        monkeypatch.setattr(daemon_api, "_register_rate_limiter", lambda: None)
        monkeypatch.setattr(daemon_api, "_start_local_worker", lambda: None)
        monkeypatch.setattr(daemon_api, "_start_llm_worker", lambda: None)
        monkeypatch.setattr(daemon_api, "_start_hatcher", lambda: None)
        monkeypatch.setattr(daemon_api, "_stop_hatcher_stack", lambda: None)
        monkeypatch.setattr(daemon_api, "_stop_llm_worker", lambda: None)
        monkeypatch.setattr(
            daemon_api,
            "heartbeat_loop",
            AsyncMock(side_effect=asyncio.CancelledError),
        )

        collector = MagicMock()
        collector.restore.return_value = 3
        monkeypatch.setattr(daemon_api, "get_metrics_collector", lambda: collector)

        swarm_module = importlib.import_module(
            "nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm"
        )
        monkeypatch.setattr(swarm_module, "start_swarm_standby_workers", lambda: None)
        monkeypatch.setattr(swarm_module, "stop_swarm_standby_workers", lambda: None)

        resolved_root = tmp_path / "resolved-root"
        with patch(
            "nucleus.Z_Core.L0_Genome.path_resolver.PathResolver.get_root",
            return_value=resolved_root,
        ):
            async with daemon_api._lifespan(daemon_api.app):
                pass

        expected = str(resolved_root / "data" / "metrics" / "counters.db")
        collector.restore.assert_called_once_with(expected)
        collector.persist.assert_called_once_with(expected)


class TestLlmWorkerIntegration:
    """Tests for the daemon-managed InternalLlmWorker thread."""

    def test_start_llm_worker_thread_tolerates_unexpected_exceptions(self, monkeypatch, caplog):
        """Daemon thread should log and survive uncaught worker exceptions like KeyError."""
        original_import_module = daemon_api.importlib.import_module

        class _FakeWorker:
            def __init__(self, **kwargs) -> None:
                self.agent_id = kwargs["agent_id"]
                self.capabilities = kwargs["capabilities"]
                self.current_eu = 0.0

            def run(self) -> None:
                raise KeyError("boom")

        fake_module = SimpleNamespace(InternalLlmWorker=_FakeWorker)

        def _import_module(name: str, *args, **kwargs):
            if name == "organs.D_Execution.organs.engine.internal_llm_worker":
                return fake_module
            return original_import_module(name, *args, **kwargs)

        class _InlineThread:
            def __init__(self, *, target, name: str, daemon: bool) -> None:
                self._target = target
                self.name = name
                self.daemon = daemon

            def start(self) -> None:
                self._target()

        daemon_api._llm_worker_ref.clear()
        monkeypatch.setattr(daemon_api.importlib, "import_module", _import_module)
        monkeypatch.setattr(daemon_api.threading, "Thread", _InlineThread)
        caplog.set_level("ERROR", logger=daemon_api._log.name)

        daemon_api._start_llm_worker()

        assert "InternalLlmWorker thread exited" in caplog.text
        assert daemon_api._llm_worker_ref["worker"].agent_id == "internal_llm_01"
