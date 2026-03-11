"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
"""

from __future__ import annotations

import os
import sqlite3
import sys
import types
from types import SimpleNamespace

import pytest

os.environ.setdefault("BOS_ROOT", "/tmp/sharedbrain-test")
os.makedirs("/tmp/sharedbrain-test/data/db/organs/execution", exist_ok=True)
sys.path.insert(0, "organs/D-Execution/organs")
sys.path.insert(0, "nucleus/Z-Microkernel/organs")

_agent_module = types.ModuleType("organs.D_Execution.organs.agent_orchestrator")
_tool_module = types.ModuleType("organs.D_Execution.organs.tool_dispatcher")


class _OrchestratorStub:
    db_path = "/tmp/sharedbrain-test/data/db/organs/execution/tasks.db"

    def __init__(self):
        self._swarm_manager = None
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "CREATE TABLE IF NOT EXISTS visions (id TEXT PRIMARY KEY, content TEXT, status TEXT, created_at REAL)"
        )
        conn.commit()
        conn.close()

    def get_status(self):
        return {"status": "ACTIVE", "recent_tasks": [], "active_visions": [], "agents": []}

    def receive_vision(self, content: str) -> str:
        task_id = "VIS-TEST-1"
        conn = sqlite3.connect(self.db_path)
        conn.execute("DELETE FROM visions")
        conn.execute(
            "INSERT INTO visions (id, content, status, created_at) VALUES (?, ?, ?, 0.0)",
            (task_id, content, "PENDING"),
        )
        conn.commit()
        conn.close()
        return task_id


class _DispatcherStub:
    def list_tools(self):
        return []

    def call(self, tool_id, action, params):
        return {"status": "success", "tool_id": tool_id, "action": action, "params": params}


_agent_module.Orchestrator = _OrchestratorStub()
_tool_module.Dispatcher = _DispatcherStub()
sys.modules["organs.D_Execution.organs.agent_orchestrator"] = _agent_module
sys.modules["organs.D_Execution.organs.tool_dispatcher"] = _tool_module

from execution_coordinator import ExecutionCoordinator


@pytest.fixture
def coordinator():
    return ExecutionCoordinator(_OrchestratorStub(), _DispatcherStub())


@pytest.mark.asyncio
async def test_compat_intent_digest_returns_task_id(coordinator):
    result = await coordinator.call(
        "bos://execution/intent/digest",
        {"goal": "Write a compatibility layer test"},
    )

    assert result["status"] == "success"
    assert result["data"]["task_id"]


@pytest.mark.asyncio
async def test_compat_task_list_returns_data_list(coordinator):
    await coordinator.call("bos://execution/intent/digest", {"goal": "Seed one task for list"})

    result = await coordinator.call("bos://execution/task/list")

    assert result["status"] == "success"
    assert isinstance(result["data"], list)


@pytest.mark.asyncio
async def test_compat_task_status_returns_task_payload(coordinator):
    created = await coordinator.call("bos://execution/intent/digest", {"goal": "Inspect status"})
    task_id = created["data"]["task_id"]

    result = await coordinator.call("bos://execution/task/status", {"task_id": task_id})

    assert result["status"] == "success"
    assert result["data"]["task_id"] == task_id
    assert "phase" in result["data"]
    assert "progress" in result["data"]


@pytest.mark.asyncio
async def test_compat_results_list_returns_data_list(coordinator):
    result = await coordinator.call("bos://execution/results/list")

    assert result["status"] == "success"
    assert result["data"] == []


@pytest.mark.asyncio
async def test_compat_swarm_radar_returns_worker_list(coordinator):
    handle = SimpleNamespace(
        worker_id="worker-1",
        state=SimpleNamespace(value="ACTIVE"),
        eu_budget=10.0,
        eu_consumed=2.5,
        capabilities=["code", "review"],
    )
    coordinator.agent_orchestrator._swarm_manager = SimpleNamespace(
        list_active=lambda: [handle]
    )

    result = await coordinator.call("bos://execution/swarm/radar")

    assert result["status"] == "success"
    assert result["data"][0]["worker_id"] == "worker-1"
