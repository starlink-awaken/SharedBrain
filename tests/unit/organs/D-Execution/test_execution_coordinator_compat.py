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
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Spore.interfaces.swarm import TaskResult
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

    def receive_vision(self, content: str, metadata: dict[str, object] | None = None) -> str:
        task_id = "VIS-TEST-1"
        self._store.save(
            TaskRecord(
                task_id=task_id,
                intent=content,
                state=TaskState.pending,
                metadata=dict(metadata or {}),
            )
        )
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


def test_execution_dispatch_compat_surface_lives_in_helper_module() -> None:
    compat_module = importlib.import_module("organs.D_Execution.organs.engine.dispatch.compat")
    coordinator_source = Path(
        "organs/D_Execution/organs/engine/dispatch/coordinator.py"
    ).read_text(encoding="utf-8")
    handler_source = Path(
        "organs/D_Execution/organs/engine/dispatch/handlers/execution.py"
    ).read_text(encoding="utf-8")

    assert hasattr(compat_module, "ExecutionCompatHelper")
    assert "def _compat_task_list" not in coordinator_source
    assert "def _compat_task_status" not in coordinator_source
    assert "def _compat_results_list" not in coordinator_source
    assert "def _compat_swarm_radar" not in coordinator_source
    assert "def _compat_swarm_governance_action" not in coordinator_source
    assert "_CoordinatorProtocol" not in handler_source


def test_supports_agent_lifecycle_requires_all_callable_members() -> None:
    import organs.D_Execution.organs.execution_coordinator as execution_coordinator_module

    class _InvalidLifecycle:
        start_agent = "not-callable"

        def stop_agent(self, _agent_id: str) -> bool:
            return True

        def get_status(self) -> dict[str, object]:
            return {}

    assert execution_coordinator_module._supports_agent_lifecycle(_InvalidLifecycle()) is False


def test_supports_agent_lifecycle_accepts_callable_contract() -> None:
    import organs.D_Execution.organs.execution_coordinator as execution_coordinator_module

    class _ValidLifecycle:
        def start_agent(self, _agent_id: str) -> str:
            return "ok"

        def stop_agent(self, _agent_id: str) -> bool:
            return True

        def get_status(self) -> dict[str, object]:
            return {"status": "ACTIVE"}

    assert execution_coordinator_module._supports_agent_lifecycle(_ValidLifecycle()) is True


@pytest.mark.asyncio
async def test_compat_intent_digest_returns_task_id(coordinator):
    result = await coordinator.call(
        "bos://execution/intent/digest",
        {"goal": "Write a compatibility layer test"},
    )

    assert result["status"] == "success"
    assert result["data"]["task_id"]


@pytest.mark.asyncio
async def test_compat_intent_digest_returns_error_when_receive_vision_fails(coordinator):
    coordinator.agent_orchestrator.receive_vision = lambda _content: (_ for _ in ()).throw(
        RuntimeError("vision store unavailable")
    )

    result = await coordinator.call(
        "bos://execution/intent/digest",
        {"goal": "This should fail cleanly"},
    )

    assert result["status"] == "error"
    assert "Intent digest failed" in result["message"]
    assert "vision store unavailable" in result["message"]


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
async def test_compat_projects_flagship_journey_from_task_metadata(coordinator):
    created = await coordinator.call(
        "bos://execution/intent/digest",
        {
            "goal": "Run research via Minerva and Sophia, then store truth in SSOT",
            "journey_id": "flagship_research",
            "journey_display_name": "Flagship research result-home journey",
        },
    )
    task_id = created["data"]["task_id"]

    status_result = await coordinator.call("bos://execution/task/status", {"task_id": task_id})
    ResultBus.reset_instance()
    ResultBus.get_instance().post_result(
        TaskResult(
            task_id=task_id,
            worker_id="worker-journey",
            success=True,
            output="research done",
            eu_consumed=1.5,
            duration_s=0.75,
            quality_score=0.95,
        )
    )
    results_result = await coordinator.call("bos://execution/results/list")

    assert created["data"]["journey_id"] == "flagship_research"
    assert created["data"]["journey_display_name"] == "Flagship research result-home journey"
    assert status_result["data"]["journey_id"] == "flagship_research"
    assert status_result["data"]["journey_display_name"] == "Flagship research result-home journey"
    assert any(
        row["task_id"] == task_id
        and row["journey_id"] == "flagship_research"
        and row["journey_display_name"] == "Flagship research result-home journey"
        for row in results_result["data"]
    )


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
        governance_status="DEGRADED",
        governance_history=[
            {
                "action": "DOWNGRADE",
                "actor_id": "governance-core",
                "reason": "safe mode",
            }
        ],
        control_plane="cockpit",
        controller_node_id="cockpit-root",
    )
    coordinator.agent_orchestrator._swarm_manager = SimpleNamespace(list_active=lambda: [handle])

    result = await coordinator.call("bos://execution/swarm/radar")

    assert result["status"] == "success"
    assert result["data"][0]["worker_id"] == "worker-1"
    assert result["data"][0]["governance_status"] == "DEGRADED"
    assert result["data"][0]["control_plane"] == "cockpit"
    assert result["data"][0]["controller_node_id"] == "cockpit-root"
    assert result["data"][0]["last_governance_action"] == "DOWNGRADE"
    assert result["data"][0]["last_governance_reason"] == "safe mode"


@pytest.mark.asyncio
async def test_compat_swarm_radar_uses_daemon_singleton_when_local_missing(
    coordinator, monkeypatch
):
    handle = SimpleNamespace(
        worker_id="worker-daemon-radar",
        state=SimpleNamespace(value="STARVING"),
        eu_budget=0.5,
        eu_consumed=0.2,
        capabilities=["audit"],
        governance_status="DEGRADED",
        governance_history=[
            {
                "action": "DOWNGRADE",
                "actor_id": "governance-core",
                "reason": "safe mode",
            }
        ],
        control_plane="cockpit",
        controller_node_id="cockpit-root",
    )
    coordinator.agent_orchestrator._swarm_manager = None

    daemon_swarm_module = types.SimpleNamespace(
        get_lifecycle_manager=lambda: SimpleNamespace(list_active=lambda: [handle])
    )
    monkeypatch.setitem(
        sys.modules,
        "nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm",
        daemon_swarm_module,
    )

    result = await coordinator.call("bos://execution/swarm/radar")

    assert result["status"] == "success"
    assert result["data"][0]["worker_id"] == "worker-daemon-radar"
    assert result["data"][0]["governance_status"] == "DEGRADED"


@pytest.mark.asyncio
async def test_compat_swarm_governance_action_calls_swarm_manager(coordinator):
    swarm_manager = MagicMock()
    swarm_manager.apply_governance_action.return_value = {
        "worker_id": "worker-1",
        "governance_status": "FROZEN",
        "runtime_effect": "reaped",
        "last_action": "FREEZE",
        "last_reason": "manual freeze",
    }
    coordinator.agent_orchestrator._swarm_manager = swarm_manager

    result = await coordinator.call(
        "bos://execution/swarm/governance_action",
        {
            "worker_id": "worker-1",
            "action": "freeze",
            "actor_id": "governance-core",
            "reason": "manual freeze",
        },
    )

    assert result["status"] == "success"
    assert result["data"] == {
        "worker_id": "worker-1",
        "governance_status": "FROZEN",
        "runtime_effect": "reaped",
        "last_action": "FREEZE",
        "last_reason": "manual freeze",
    }
    assert result["eu_consumed"] == 0.0
    swarm_manager.apply_governance_action.assert_called_once_with(
        "worker-1",
        action="freeze",
        actor_id="governance-core",
        reason="manual freeze",
    )


@pytest.mark.asyncio
async def test_compat_swarm_governance_action_errors_when_swarm_manager_missing(coordinator):
    coordinator.agent_orchestrator._swarm_manager = None

    result = await coordinator.call(
        "bos://execution/swarm/governance_action",
        {
            "worker_id": "worker-1",
            "action": "freeze",
            "actor_id": "governance-core",
            "reason": "manual freeze",
        },
    )

    assert result["status"] == "error"
    assert "SwarmLifecycleManager unavailable" in result["message"]


@pytest.mark.asyncio
async def test_compat_swarm_governance_action_uses_daemon_singleton_when_local_missing(
    coordinator, monkeypatch
):
    coordinator.agent_orchestrator._swarm_manager = None
    swarm_manager = MagicMock()
    swarm_manager.apply_governance_action.return_value = {
        "worker_id": "worker-daemon",
        "governance_status": "FROZEN",
        "runtime_effect": "reaped",
        "last_action": "FREEZE",
        "last_reason": "manual freeze",
    }

    daemon_swarm = types.ModuleType("daemon_swarm")
    daemon_swarm.get_lifecycle_manager = lambda: swarm_manager
    monkeypatch.setitem(
        sys.modules,
        "nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm",
        daemon_swarm,
    )

    result = await coordinator.call(
        "bos://execution/swarm/governance_action",
        {
            "worker_id": "worker-daemon",
            "action": "freeze",
            "actor_id": "governance-core",
            "reason": "manual freeze",
        },
    )

    assert result["status"] == "success"
    assert result["data"]["worker_id"] == "worker-daemon"
    swarm_manager.apply_governance_action.assert_called_once_with(
        "worker-daemon",
        action="freeze",
        actor_id="governance-core",
        reason="manual freeze",
    )


@pytest.mark.asyncio
async def test_compat_swarm_governance_action_applies_task_scope_to_active_workers(
    coordinator, monkeypatch
):
    ResultBus.reset_instance()
    ResultBus.get_instance().post_result(
        TaskResult(
            task_id="task-batch-runtime",
            worker_id="worker-a",
            success=True,
            output="done",
            eu_consumed=1.0,
            duration_s=0.5,
            quality_score=0.8,
        )
    )
    ResultBus.get_instance().post_result(
        TaskResult(
            task_id="task-batch-runtime",
            worker_id="worker-b",
            success=True,
            output="done",
            eu_consumed=1.0,
            duration_s=0.5,
            quality_score=0.8,
        )
    )
    ResultBus.get_instance().post_result(
        TaskResult(
            task_id="task-batch-runtime",
            worker_id="worker-c",
            success=True,
            output="done",
            eu_consumed=1.0,
            duration_s=0.5,
            quality_score=0.8,
        )
    )

    handle_a = SimpleNamespace(worker_id="worker-a")
    handle_c = SimpleNamespace(worker_id="worker-c")
    swarm_manager = MagicMock()
    swarm_manager.list_active.return_value = [handle_a, handle_c]
    swarm_manager.apply_governance_action.side_effect = [
        {
            "worker_id": "worker-a",
            "governance_status": "DEGRADED",
            "runtime_effect": "budget_capped",
            "last_action": "DOWNGRADE",
            "last_reason": "safe mode",
        },
        {
            "worker_id": "worker-c",
            "governance_status": "DEGRADED",
            "runtime_effect": "budget_capped",
            "last_action": "DOWNGRADE",
            "last_reason": "safe mode",
        },
    ]
    coordinator.agent_orchestrator._swarm_manager = swarm_manager

    result = await coordinator.call(
        "bos://execution/swarm/governance_action",
        {
            "task_id": "task-batch-runtime",
            "action": "downgrade",
            "actor_id": "governance-core",
            "reason": "safe mode",
        },
    )

    assert result["status"] == "success"
    assert result["data"]["target_scope"] == "task"
    assert result["data"]["task_id"] == "task-batch-runtime"
    assert result["data"]["total_workers"] == 3
    assert result["data"]["affected_count"] == 2
    assert result["data"]["affected_workers"] == ["worker-a", "worker-c"]
    assert result["data"]["skipped_workers"] == ["worker-b"]
    assert result["data"]["partial_failure"] is True
    assert result["data"]["governance_status"] == "DEGRADED"
    assert result["data"]["runtime_effect"] == "partial_failure"
    assert swarm_manager.apply_governance_action.call_count == 2


@pytest.mark.asyncio
async def test_compat_swarm_governance_action_reports_task_scope_partial_failures(
    coordinator, monkeypatch
):
    ResultBus.reset_instance()
    for worker_id in ("worker-a", "worker-b", "worker-c"):
        ResultBus.get_instance().post_result(
            TaskResult(
                task_id="task-batch-partial",
                worker_id=worker_id,
                success=True,
                output="done",
                eu_consumed=1.0,
                duration_s=0.5,
                quality_score=0.8,
            )
        )

    handle_a = SimpleNamespace(worker_id="worker-a")
    handle_c = SimpleNamespace(worker_id="worker-c")
    swarm_manager = MagicMock()
    swarm_manager.list_active.return_value = [handle_a, handle_c]

    def _runtime_apply(worker_id: str, *, action: str, actor_id: str, reason: str):
        if worker_id == "worker-c":
            raise RuntimeError("runtime channel broken")
        return {
            "worker_id": worker_id,
            "governance_status": "DEGRADED",
            "runtime_effect": "budget_capped",
            "last_action": "DOWNGRADE",
            "last_reason": reason,
        }

    swarm_manager.apply_governance_action.side_effect = _runtime_apply
    coordinator.agent_orchestrator._swarm_manager = swarm_manager

    result = await coordinator.call(
        "bos://execution/swarm/governance_action",
        {
            "task_id": "task-batch-partial",
            "action": "downgrade",
            "actor_id": "governance-core",
            "reason": "safe mode",
        },
    )

    assert result["status"] == "success"
    assert result["data"]["target_scope"] == "task"
    assert result["data"]["total_workers"] == 3
    assert result["data"]["affected_count"] == 1
    assert result["data"]["affected_workers"] == ["worker-a"]
    assert result["data"]["skipped_workers"] == ["worker-b"]
    assert result["data"]["failed_workers"] == [
        {"worker_id": "worker-c", "message": "runtime channel broken"}
    ]
    assert result["data"]["partial_failure"] is True
    assert result["data"]["runtime_effect"] == "partial_failure"


@pytest.mark.asyncio
async def test_compat_swarm_governance_action_reports_task_scope_partial_restore(
    coordinator, monkeypatch
):
    ResultBus.reset_instance()
    for worker_id in ("worker-r1", "worker-r2", "worker-r3"):
        ResultBus.get_instance().post_result(
            TaskResult(
                task_id="task-batch-restore-partial",
                worker_id=worker_id,
                success=True,
                output="done",
                eu_consumed=1.0,
                duration_s=0.5,
                quality_score=0.8,
                governance_status="DEGRADED",
                governance_history=[
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            )
        )

    handle_a = SimpleNamespace(worker_id="worker-r1")
    handle_c = SimpleNamespace(worker_id="worker-r3")
    swarm_manager = MagicMock()
    swarm_manager.list_active.return_value = [handle_a, handle_c]

    def _runtime_apply(worker_id: str, *, action: str, actor_id: str, reason: str):
        if worker_id == "worker-r3":
            raise RuntimeError("restore channel broken")
        return {
            "worker_id": worker_id,
            "governance_status": "ACTIVE",
            "runtime_effect": "restored",
            "last_action": "RESTORE",
            "last_reason": reason,
        }

    swarm_manager.apply_governance_action.side_effect = _runtime_apply
    coordinator.agent_orchestrator._swarm_manager = swarm_manager

    result = await coordinator.call(
        "bos://execution/swarm/governance_action",
        {
            "task_id": "task-batch-restore-partial",
            "action": "restore",
            "actor_id": "governance-core",
            "reason": "resume after review",
        },
    )

    assert result["status"] == "success"
    assert result["data"]["target_scope"] == "task"
    assert result["data"]["total_workers"] == 3
    assert result["data"]["affected_count"] == 1
    assert result["data"]["affected_workers"] == ["worker-r1"]
    assert result["data"]["skipped_workers"] == ["worker-r2"]
    assert result["data"]["failed_workers"] == [
        {"worker_id": "worker-r3", "message": "restore channel broken"}
    ]
    assert result["data"]["partial_failure"] is True
    assert result["data"]["governance_status"] == "ACTIVE"
    assert result["data"]["runtime_effect"] == "partial_failure"
