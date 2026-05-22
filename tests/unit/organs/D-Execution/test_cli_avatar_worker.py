from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: tests/unit/AGENTS.md
Layer: L3
---
"""

import threading
import time

from tests.unit.bootstrap import ensure_organs_paths_on_sys_path

ensure_organs_paths_on_sys_path()

from organs.D_Execution.organs.engine.cli_avatar_worker import CliAvatarWorker


def test_cli_avatar_worker_stop_signals_background_thread_shutdown(monkeypatch) -> None:
    worker = CliAvatarWorker(
        worker_id="test-cli-worker",
        cli_command=["echo", "ok"],
        persona="test persona",
        capabilities=["test.cli"],
    )
    monkeypatch.setattr(worker, "_unregister_from_synapse_registry", lambda: None)

    started = threading.Event()

    def _background_loop() -> None:
        started.set()
        while worker._running:
            time.sleep(0.01)

    worker._running = True
    worker._thread = threading.Thread(target=_background_loop, daemon=True)
    worker._thread.start()
    assert started.wait(0.5)

    try:
        worker.stop()
        assert worker._running is False
        assert worker._thread is not None
        assert not worker._thread.is_alive()
    finally:
        worker._running = False
        if worker._thread is not None:
            worker._thread.join(timeout=0.5)
