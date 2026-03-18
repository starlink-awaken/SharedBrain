"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
Layer: L3
---
"""

from __future__ import annotations

import asyncio
import importlib
import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

os.environ.setdefault("BOS_ROOT", "/tmp/sharedbrain-test")

from nucleus.Z_Microkernel.infrastructure.bos_daemon import api as daemon_api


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
        expected = tmp_path / "data" / "db" / "execution"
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
