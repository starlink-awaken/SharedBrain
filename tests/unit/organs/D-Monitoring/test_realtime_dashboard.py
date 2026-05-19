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
# Test Realtime Dashboard ≡ Test
# 内涵 ≝ {Test, Realtime, Dashboard}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestRealtimeDashboard)}
# 功能 ⊢ {Test_Realtime, Realtime_Dashboard, Dashboard_Init}
# =============================================================================

"""
# ---
# Type: TestSuite
# Status: ACTIVE
# Version: 1.0.0
# Authority: TEST-02
# Layer: L4
# Domain: D-Monitoring
# Keywords: [realtime, dashboard, websocket, aggregation, exception-governance]
# Summary: "Exception-governance tests for RealtimeDashboard operator surfaces"
# ---
"""


import asyncio
import sys
import time
from collections import deque
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

import pytest

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
ROOT = Path(__file__).resolve().parents[4]

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

managed_connection_module = ModuleType("nucleus.Z_Spore.interfaces.managed_connection")
managed_connection_module.managed_connection = managed_connection
sys.modules.setdefault(
    "nucleus.Z_Spore.interfaces.managed_connection",
    managed_connection_module,
)

from organs.D_Monitoring.organs import realtime_dashboard
from organs.D_Monitoring.organs.realtime_dashboard import (
    DashboardConfig,
    MetricSnapshot,
    RealtimeDashboard,
)


def _make_dashboard(tmp_path: Path) -> RealtimeDashboard:
    return RealtimeDashboard(
        DashboardConfig(
            db_path=str(tmp_path / "dashboard.db"),
            push_interval=1,
        )
    )


def _make_snapshot(endpoint: str = "/health", timestamp: float | None = None) -> MetricSnapshot:
    return MetricSnapshot(
        endpoint=endpoint,
        timestamp=time.time() if timestamp is None else timestamp,
        latency_p50=10.0,
        latency_p95=15.0,
        latency_p99=20.0,
        success_rate=1.0,
        error_count=0,
        sample_count=1,
    )


def test_send_initial_data_logs_runtime_send_failure(tmp_path: Path) -> None:
    dashboard = _make_dashboard(tmp_path)
    dashboard._clients["client-1"] = {"/health"}
    dashboard._metric_cache["/health"] = deque(
        [_make_snapshot(), _make_snapshot()],
        maxlen=10,
    )

    class _RuntimeFailingWebSocket:
        def __init__(self) -> None:
            self.calls = 0

        async def send(self, _message: str) -> None:
            self.calls += 1
            raise RuntimeError("socket offline")

    websocket = _RuntimeFailingWebSocket()

    with patch.object(realtime_dashboard.logger, "exception") as log_exception:
        asyncio.run(dashboard._send_initial_data(websocket, "client-1"))

    assert websocket.calls == 1
    log_exception.assert_called_once()


def test_send_initial_data_propagates_programming_bug(tmp_path: Path) -> None:
    dashboard = _make_dashboard(tmp_path)
    dashboard._clients["client-2"] = {"/health"}
    dashboard._metric_cache["/health"] = deque([_make_snapshot()], maxlen=10)

    class _BuggyWebSocket:
        async def send(self, _message: str) -> None:
            raise TypeError("send programming bug")

    with pytest.raises(TypeError, match="send programming bug"):
        asyncio.run(dashboard._send_initial_data(_BuggyWebSocket(), "client-2"))


def test_aggregation_loop_logs_runtime_error_and_retries(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dashboard = _make_dashboard(tmp_path)
    dashboard._running = True
    sleep_calls: list[float] = []

    def _runtime_failure() -> list[str]:
        raise RuntimeError("aggregation offline")

    async def _sleep(seconds: float) -> None:
        sleep_calls.append(seconds)
        dashboard._running = False

    monkeypatch.setattr(dashboard, "get_all_endpoints", _runtime_failure)
    monkeypatch.setattr(realtime_dashboard.asyncio, "sleep", _sleep)

    with patch.object(realtime_dashboard.logger, "exception") as log_exception:
        asyncio.run(dashboard._aggregation_loop())

    assert sleep_calls == [5]
    log_exception.assert_called_once()


def test_aggregation_loop_propagates_programming_bug(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dashboard = _make_dashboard(tmp_path)
    dashboard._running = True

    def _buggy_get_all_endpoints() -> list[str]:
        raise TypeError("aggregation programming bug")

    async def _unexpected_sleep(_seconds: float) -> None:
        raise AssertionError("sleep should not run after programming bug")

    monkeypatch.setattr(dashboard, "get_all_endpoints", _buggy_get_all_endpoints)
    monkeypatch.setattr(realtime_dashboard.asyncio, "sleep", _unexpected_sleep)

    with pytest.raises(TypeError, match="aggregation programming bug"):
        asyncio.run(dashboard._aggregation_loop())
