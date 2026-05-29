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


def _explicit_imports(source: str) -> set[str]:
    tree = ast.parse(source)
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module)
    return imports


def test_no_module_scope_bos_root_mutation() -> None:
    source = Path(__file__).read_text(encoding="utf-8")
    assert not _has_module_scope_bos_root_mutation(source)


def test_daemon_api_avoids_explicit_internal_llm_worker_import() -> None:
    source = (Path(__file__).resolve().parents[5] / "nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py").read_text(
        encoding="utf-8"
    )

    assert "organs.D_Execution.organs.engine.internal_llm_worker" not in _explicit_imports(source)
    assert 'importlib.import_module("organs.D_Execution.organs.engine.internal_llm_worker")' in source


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
