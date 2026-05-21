from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
Layer: L3
Summary: Focused regressions for SwarmWatchdog liveness semantics.
---
"""

import importlib
import threading
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from nucleus.Z_Microkernel.infrastructure.bos_daemon import api as daemon_api
from nucleus.Z_Spore.interfaces.swarm import WorkerState

rpc_dispatcher = importlib.import_module(
    "nucleus.Z_Microkernel.infrastructure.bos_daemon.rpc_dispatcher"
)
swarm_lifecycle = importlib.import_module(
    "nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm_lifecycle"
)
SwarmHatchRequest = rpc_dispatcher.SwarmHatchRequest
SwarmWatchdog = swarm_lifecycle.SwarmWatchdog


def _make_watchdog_hatcher(*, worker_id: str = "worker-1", pid: int = 1234):
    process = MagicMock()
    process.poll.return_value = None
    handle = SimpleNamespace(
        worker_id=worker_id,
        spore_id="agent.cli.work",
        pid=pid,
        process=process,
        state=WorkerState.ACTIVE,
        capabilities=["analysis.*"],
        started_at=0.0,
    )
    hatcher = SimpleNamespace(
        _lock=threading.Lock(),
        _handles={worker_id: handle},
        _threads={},
        _cancel_events={},
    )
    return hatcher, handle


def test_watchdog_does_not_reap_alive_worker_without_explicit_heartbeat(monkeypatch) -> None:
    hatcher, handle = _make_watchdog_hatcher()
    watchdog = SwarmWatchdog(hatcher)

    monotonic_values = iter([0.0, swarm_lifecycle._PROCESS_LIVENESS_TIMEOUT_S + 1.0])
    monkeypatch.setattr(swarm_lifecycle.time, "monotonic", lambda: next(monotonic_values))

    watchdog._tick()
    watchdog._tick()

    assert handle.state == WorkerState.ACTIVE
    assert handle.worker_id in hatcher._handles


def test_watchdog_reaps_worker_after_explicit_heartbeat_goes_stale(monkeypatch) -> None:
    hatcher, handle = _make_watchdog_hatcher(pid=4321)
    watchdog = SwarmWatchdog(hatcher)

    monkeypatch.setattr(swarm_lifecycle.time, "monotonic", lambda: 0.0)
    watchdog.touch_heartbeat(handle.worker_id)

    kill_calls: list[tuple[int, int]] = []
    monkeypatch.setattr(
        swarm_lifecycle.os,
        "kill",
        lambda pid, sig: kill_calls.append((pid, sig)),
    )
    monkeypatch.setattr(
        swarm_lifecycle.time,
        "monotonic",
        lambda: swarm_lifecycle._PROCESS_LIVENESS_TIMEOUT_S + 1.0,
    )

    watchdog._tick()

    assert kill_calls == [(4321, swarm_lifecycle.signal.SIGTERM)]
    assert handle.state == WorkerState.REAPED
    assert handle.worker_id not in hatcher._handles


def test_watchdog_loop_tolerates_unexpected_tick_exceptions(monkeypatch, caplog) -> None:
    hatcher, _handle = _make_watchdog_hatcher()
    watchdog = SwarmWatchdog(hatcher)
    outcomes = iter([KeyError("boom"), None])
    tick_calls = 0

    def _tick() -> None:
        nonlocal tick_calls
        tick_calls += 1
        outcome = next(outcomes)
        if outcome is not None:
            raise outcome
        watchdog._stop_event.set()

    monkeypatch.setattr(watchdog, "_tick", _tick)
    monkeypatch.setattr(watchdog._stop_event, "wait", lambda _timeout: None)
    caplog.set_level("ERROR", logger=swarm_lifecycle._log.name)

    watchdog._loop()

    assert tick_calls == 2
    assert "[Watchdog] Tick failed" in caplog.text


@pytest.mark.asyncio
async def test_hatch_worker_does_not_prime_watchdog_heartbeat(monkeypatch) -> None:
    class _FakeHatcher:
        def hatch(self, **_kwargs):
            return SimpleNamespace(
                worker_id="worker-1",
                pid=1234,
                state=WorkerState.ACTIVE,
                capabilities=["analysis.*"],
                started_at=1.0,
            )

    class _FakeWatchdog:
        def __init__(self) -> None:
            self.touched: list[str] = []

        def instance_counts(self) -> dict[str, int]:
            return {}

        def touch_heartbeat(self, worker_id: str) -> None:
            self.touched.append(worker_id)

    watchdog = _FakeWatchdog()
    monkeypatch.setattr(rpc_dispatcher._api, "_get_hatcher", lambda: _FakeHatcher())
    monkeypatch.setattr(rpc_dispatcher, "SporeRegistry", {"agent.cli.work": {"id": "agent.cli.work"}})
    daemon_api._hatcher_ref.clear()
    monkeypatch.setitem(rpc_dispatcher._api._hatcher_ref, "watchdog", watchdog)

    response = await rpc_dispatcher.hatch_worker(
        SwarmHatchRequest(spore_id="agent.cli.work", task_prompt="run")
    )

    assert response["status"] == "success"
    assert watchdog.touched == []
