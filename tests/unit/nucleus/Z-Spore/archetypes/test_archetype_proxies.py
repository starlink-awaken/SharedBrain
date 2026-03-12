"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Archetype Proxies ≡ Test
# 内涵 ≝ {Test, Archetype, Proxies}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestArchetypeProxies)}
# 功能 ⊢ {Test_Archetype, Archetype_Proxies, Proxies_Init}
# =============================================================================

"""Tests for Z-Spore Archetype proxy implementations (M1-T2a–d)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../../.."))

from unittest.mock import MagicMock

# ---------------------------------------------------------------------------
# T2a: ToolDispatcherProxy
# ---------------------------------------------------------------------------
from nucleus.Z_Spore.archetypes.organs.tool_dispatcher import (
    IToolDispatcher,
    ToolDispatcherProxy,
)


def test_tool_dispatcher_implements_interface():
    assert issubclass(ToolDispatcherProxy, IToolDispatcher)


def test_tool_dispatcher_invoke_and_audit():
    proxy = ToolDispatcherProxy()
    result = proxy.invoke_tool("echo-tool", "run", {"msg": "hello"})
    assert "call_id" in result
    assert result["status"] in ("success", "error")

    audit = proxy.audit_invocation(result["call_id"])
    assert audit["call_id"] == result["call_id"]
    assert audit["tool_id"] == "echo-tool"


def test_tool_dispatcher_audit_missing_call_id():
    proxy = ToolDispatcherProxy()
    audit = proxy.audit_invocation("nonexistent-id")
    assert audit["status"] == "not_found"


def test_tool_dispatcher_uses_injected_dispatcher():
    mock_disp = MagicMock()
    mock_disp.call.return_value = {"output": "42"}
    proxy = ToolDispatcherProxy(dispatcher=mock_disp)
    result = proxy.invoke_tool("calc", "add", {"a": 1, "b": 2})
    assert result["status"] == "success"
    mock_disp.call.assert_called_once_with("calc", "add", {"a": 1, "b": 2})


# ---------------------------------------------------------------------------
# T2b: AgentOrchestratorProxy
# ---------------------------------------------------------------------------

from nucleus.Z_Spore.archetypes.organs.agent_orchestrator import (
    AgentOrchestratorProxy,
    IAgentOrchestrator,
)


def test_agent_orchestrator_implements_interface():
    assert issubclass(AgentOrchestratorProxy, IAgentOrchestrator)


def test_agent_orchestrator_decompose_semicolon():
    ao = AgentOrchestratorProxy()
    tasks = ao.decompose_task("fetch data; process data; write output")
    assert len(tasks) == 3
    assert all("task_id" in t for t in tasks)
    assert tasks[0]["description"] == "fetch data"


def test_agent_orchestrator_decompose_single():
    ao = AgentOrchestratorProxy()
    tasks = ao.decompose_task("single task")
    assert len(tasks) == 1


def test_agent_orchestrator_assign_worker_no_registry():
    ao = AgentOrchestratorProxy()
    worker_id = ao.assign_worker("t-1", ["nlp"])
    assert worker_id == ""


def test_agent_orchestrator_assign_worker_with_registry():
    mock_record = MagicMock()
    mock_record.synapse_id = "worker-nlp-7"
    registry = MagicMock()
    registry.discover.return_value = [mock_record]
    ao = AgentOrchestratorProxy(synapse_registry=registry)
    worker_id = ao.assign_worker("t-1", ["nlp"])
    assert worker_id == "worker-nlp-7"


def test_agent_orchestrator_track_session_not_found():
    ao = AgentOrchestratorProxy()
    state = ao.track_session("no-such-session")
    assert state["status"] == "not_found"


def test_agent_orchestrator_create_and_track_session():
    ao = AgentOrchestratorProxy()
    tasks = ao.decompose_task("a; b")
    sid = ao.create_session(tasks)
    state = ao.track_session(sid)
    assert state["status"] == "running"
    assert state["total"] == 2


# ---------------------------------------------------------------------------
# T2c: URIRouterProxy
# ---------------------------------------------------------------------------

from nucleus.Z_Spore.archetypes.organs.uri_router import IURIRouter, URIRouterProxy


def test_uri_router_proxy_implements_interface():
    assert issubclass(URIRouterProxy, IURIRouter)


def test_uri_router_proxy_register_and_resolve():
    proxy = URIRouterProxy()
    proxy.register_route("memory/*/query", "mem-worker-1")
    assert proxy.resolve_uri("bos://memory/nks/query") == "mem-worker-1"


def test_uri_router_proxy_no_route_returns_none():
    proxy = URIRouterProxy()
    assert proxy.resolve_uri("bos://unknown/x/y") is None


# ---------------------------------------------------------------------------
# T2d: ExecutionCoordinatorProxy
# ---------------------------------------------------------------------------

from nucleus.Z_Spore.archetypes.organs.execution_coordinator import (
    ExecutionCoordinatorProxy,
    IExecutionCoordinator,
)


def test_execution_coordinator_implements_interface():
    assert issubclass(ExecutionCoordinatorProxy, IExecutionCoordinator)


def test_execution_coordinator_phases():
    ec = ExecutionCoordinatorProxy()
    ctx = {"flow_id": "flow-1"}
    assert ec.coordinate_phase(1, ctx) is True
    assert ec.coordinate_phase(2, ctx) is True
    assert ec.coordinate_phase(3, ctx) is True
    assert ec.coordinate_phase(4, ctx) is True
    state = ec.get_flow_state("flow-1")
    assert state["phase"] == 4
    assert len(state["history"]) == 4


def test_execution_coordinator_rollback():
    ec = ExecutionCoordinatorProxy()
    ec.coordinate_phase(1, {"flow_id": "flow-rb"})
    ec.coordinate_phase(2, {"flow_id": "flow-rb"})
    assert ec.rollback_execution("flow-rb") is True
    assert ec.get_flow_state("flow-rb")["status"] == "rolled_back"


def test_execution_coordinator_rollback_nonexistent():
    ec = ExecutionCoordinatorProxy()
    assert ec.rollback_execution("ghost-flow") is False
