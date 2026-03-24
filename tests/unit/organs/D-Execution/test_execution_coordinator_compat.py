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

import importlib
import sqlite3
import sys
import types
from types import SimpleNamespace

import pytest

from nucleus.interfaces.swarm import TaskResult
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from organs.D_Execution.organs.engine.result_bus import ResultBus
from organs.D_Execution.organs.engine.task_store import TaskRecord, TaskState, TaskStore


class _OrchestratorStub:
    def __init__(self):
        self._swarm_manager = None
        self.db_path = str(ProjectPaths.get_db_path("execution", "tasks.db"))
        self._store = TaskStore(self.db_path)
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "CREATE TABLE IF NOT EXISTS visions (id TEXT PRIMARY KEY, content TEXT, status TEXT, created_at REAL)"
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS task_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id TEXT NOT NULL,
                worker_id TEXT NOT NULL,
                success INTEGER NOT NULL,
                output TEXT NOT NULL,
                eu_consumed REAL NOT NULL,
                duration_s REAL NOT NULL,
                quality_score REAL NOT NULL,
                error TEXT NOT NULL,
                created_at REAL NOT NULL
            )
            """
        )
        conn.execute("DELETE FROM visions")
        conn.execute("DELETE FROM task_results")
        conn.commit()
        conn.close()

    def get_status(self):
        return {"status": "ACTIVE", "recent_tasks": [], "active_visions": [], "agents": []}

    def receive_vision(self, content: str) -> str:
        task_id = "VIS-TEST-1"
        self._store.save(TaskRecord(task_id=task_id, intent=content, state=TaskState.pending))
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


@pytest.fixture
def coordinator(monkeypatch):
    agent_module = types.ModuleType("organs.D_Execution.organs.agent_orchestrator")
    tool_module = types.ModuleType("organs.D_Execution.organs.tool_dispatcher")
    agent_module.Orchestrator = _OrchestratorStub()
    tool_module.Dispatcher = _DispatcherStub()

    monkeypatch.setitem(sys.modules, "organs.D_Execution.organs.agent_orchestrator", agent_module)
    monkeypatch.setitem(sys.modules, "organs.D_Execution.organs.tool_dispatcher", tool_module)

    import organs.D_Execution.organs.execution_coordinator as execution_coordinator_module

    execution_coordinator_module = importlib.reload(execution_coordinator_module)
    return execution_coordinator_module.ExecutionCoordinator(_OrchestratorStub(), _DispatcherStub())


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
async def test_compat_results_list_returns_result_bus_records(coordinator):
    ResultBus.reset_instance()
    ResultBus.get_instance().post_result(
        TaskResult(
            task_id="task-001",
            worker_id="worker-A",
            success=True,
            output="done",
            eu_consumed=1.25,
            duration_s=0.5,
            quality_score=0.9,
        )
    )

    result = await coordinator.call("bos://execution/results/list")

    assert result["status"] == "success"
    assert result["data"] == [
        {
            "task_id": "task-001",
            "worker_id": "worker-A",
            "success": True,
            "output": "done",
            "eu_consumed": 1.25,
            "duration_s": 0.5,
            "quality_score": 0.9,
            "error": "",
        }
    ]


@pytest.mark.asyncio
async def test_compat_results_list_survives_result_bus_reset(coordinator):
    ResultBus.reset_instance()
    ResultBus.get_instance().post_result(
        TaskResult(
            task_id="task-persisted",
            worker_id="worker-B",
            success=True,
            output="persist me",
            eu_consumed=2.0,
            duration_s=1.0,
            quality_score=0.75,
        )
    )
    ResultBus.reset_instance()

    result = await coordinator.call("bos://execution/results/list")

    assert result["status"] == "success"
    assert any(
        row["task_id"] == "task-persisted"
        and row["worker_id"] == "worker-B"
        and row["output"] == "persist me"
        for row in result["data"]
    )


@pytest.mark.asyncio
async def test_compat_swarm_radar_returns_worker_list(coordinator):
    handle = SimpleNamespace(
        worker_id="worker-1",
        state=SimpleNamespace(value="ACTIVE"),
        eu_budget=10.0,
        eu_consumed=2.5,
        capabilities=["code", "review"],
    )
    coordinator.agent_orchestrator._swarm_manager = SimpleNamespace(list_active=lambda: [handle])

    result = await coordinator.call("bos://execution/swarm/radar")

    assert result["status"] == "success"
    assert result["data"][0]["worker_id"] == "worker-1"
