from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Claude Code Adapter ≡ Test
# 内涵 ≝ {Test, Claude, Code, Adapter}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestClaudeCodeAdapter)}
# 功能 ⊢ {Test_Claude, Claude_Code, Code_Init}
# =============================================================================



import pytest

pytest.skip("adapters module not yet implemented (D-Extension Phase 3)", allow_module_level=True)

import io
from types import SimpleNamespace

from organs.D_Execution.organs.adapters import claude_code_adapter as adapter_module
from organs.D_Execution.organs.adapters.claude_code_adapter import ClaudeCodeAdapter


class _FakeThread:
    def __init__(self, target=None, args=(), kwargs=None, daemon=None, name=None):
        self.target = target
        self.args = args
        self.kwargs = kwargs or {}
        self.daemon = daemon
        self.name = name
        self.started = False

    def start(self):
        self.started = True


def test_query_eu_balance_uses_bos_uri_via_coordinator(monkeypatch):
    adapter = ClaudeCodeAdapter()
    observed = {}

    async def fake_call(uri, params=None):
        observed["uri"] = uri
        observed["params"] = params
        return {"status": "success", "balance": 42.5}

    monkeypatch.setattr(
        adapter_module,
        "Coordinator",
        SimpleNamespace(call=fake_call),
        raising=False,
    )

    balance = adapter._query_eu_balance()

    assert balance == 42.5
    assert observed == {"uri": "bos://economy/ledger/balance", "params": None}


def test_eu_monitor_thread_halts_process_when_balance_is_exhausted(monkeypatch):
    adapter = ClaudeCodeAdapter()
    adapter._eu_check_interval = 0
    halts = []

    monkeypatch.setattr(adapter_module.time, "sleep", lambda _: None)
    monkeypatch.setattr(adapter, "_query_eu_balance", lambda: 0.0)
    monkeypatch.setattr(adapter, "send_halt", lambda process: halts.append(process.pid) or True)

    process = SimpleNamespace(pid=321, poll=lambda: None)

    adapter._eu_monitor_thread(process, "worker-1")

    assert halts == [321]


def test_spawn_process_starts_eu_monitor_thread(monkeypatch):
    adapter = ClaudeCodeAdapter()
    started_threads = []
    process = SimpleNamespace(
        pid=777, stdin=io.StringIO(), stdout=io.StringIO(), stderr=io.StringIO()
    )

    monkeypatch.setattr(adapter_module.subprocess, "Popen", lambda *args, **kwargs: process)

    def fake_thread(*args, **kwargs):
        thread = _FakeThread(*args, **kwargs)
        started_threads.append(thread)
        return thread

    monkeypatch.setattr(adapter_module.threading, "Thread", fake_thread)

    spawned = adapter.spawn_process("worker-7", "do the work", "http://mcp.local")

    assert spawned is process
    assert len(started_threads) == 1
    assert started_threads[0].target == adapter._eu_monitor_thread
    assert started_threads[0].args == (process, "worker-7")
    assert started_threads[0].daemon is True
    assert started_threads[0].started is True
    assert adapter._running_monitors[777] is started_threads[0]
