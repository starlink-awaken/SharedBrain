from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Marcus'
Layer: tests/unit
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Summary: "Tests for A2A HTTP transport layer — delivery tiers, endpoint registry, bos:// routing"
Tags:
  - tests
  - a2a
  - transport
  - nucleus
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# A2A_Transport_Tests ≡ Test_Suite
# 内涵 ≝ {Delivery, Registry, Routing, Transport}
# 外延 ≝ {t | t ∈ tests ∧ verifies(t, A2ATransport)}
# 功能 ⊢ {TestTier1, TestTier2, TestRegistry, TestBosRouting}
# =============================================================================
"""
A2A Transport Layer Tests

Verifies the multi-tier delivery pipeline:
  1. In-process asyncio queue delivery (tier-1)
  2. HTTP transport fallback (tier-2) via HttpRPCRelay
  3. Undelivered status when no route is available
  4. Endpoint registry (register / lookup / unregister)
  5. DeliveryResult awaitable wires through a2a_transport.deliver_frame
  6. bos://execution/task/create routes to a registered handler end-to-end
"""

import asyncio
from unittest.mock import AsyncMock, patch

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _run(coro):
    """Run a coroutine in a fresh event loop (sync test helper, Python 3.10+)."""
    return asyncio.run(coro)


# ---------------------------------------------------------------------------
# Endpoint registry tests
# ---------------------------------------------------------------------------


def test_register_and_lookup_endpoint():
    """register_endpoint / lookup_endpoint round-trip."""
    from nucleus.Z_Spore.engine import a2a_transport

    a2a_transport.register_endpoint("reg-agent-1", "http://host1:8080")
    assert a2a_transport.lookup_endpoint("reg-agent-1") == "http://host1:8080"
    a2a_transport.unregister_endpoint("reg-agent-1")


def test_lookup_missing_endpoint_returns_none():
    """lookup_endpoint returns None for an unregistered agent."""
    from nucleus.Z_Spore.engine import a2a_transport

    assert a2a_transport.lookup_endpoint("nonexistent-agent-xyz-abc") is None


def test_unregister_endpoint_removes_entry():
    """unregister_endpoint removes the registered URL."""
    from nucleus.Z_Spore.engine import a2a_transport

    a2a_transport.register_endpoint("unreg-agent", "http://host2:9090")
    a2a_transport.unregister_endpoint("unreg-agent")
    assert a2a_transport.lookup_endpoint("unreg-agent") is None


def test_list_endpoints_snapshot():
    """list_endpoints returns a dict snapshot of current registrations."""
    from nucleus.Z_Spore.engine import a2a_transport

    a2a_transport.register_endpoint("snap-agent", "http://snap:1111")
    endpoints = a2a_transport.list_endpoints()
    assert "snap-agent" in endpoints
    assert endpoints["snap-agent"] == "http://snap:1111"
    a2a_transport.unregister_endpoint("snap-agent")


# ---------------------------------------------------------------------------
# Tier-1: in-process asyncio queue delivery
# ---------------------------------------------------------------------------


def test_deliver_frame_tier1_inprocess_success():
    """deliver_frame delivers via in-process queue when agent is registered."""
    from nucleus.Z_Spore.engine import a2a_transport, message_transport

    agent_id = "transport-test-agent-tier1"
    message_transport.register_agent(agent_id)
    try:
        frame = {
            "jsonrpc": "2.0",
            "id": "msg-t1",
            "method": "test.ping",
            "params": {},
        }
        result = _run(a2a_transport.deliver_frame(agent_id, frame))

        assert result["status"] == "delivered"
        assert result["tier"] == "in-process"
        assert result["target"] == agent_id
    finally:
        message_transport.unregister_agent(agent_id)


def test_deliver_frame_tier1_frame_queued():
    """After tier-1 delivery, the frame is retrievable from the agent's queue."""
    from nucleus.Z_Spore.engine import a2a_transport, message_transport

    agent_id = "transport-test-queue-check"
    q = message_transport.register_agent(agent_id)
    try:
        frame = {"jsonrpc": "2.0", "id": "q1", "method": "queue.check", "params": {}}
        _run(a2a_transport.deliver_frame(agent_id, frame))

        assert not q.empty()
        received = q.get_nowait()
        assert received["method"] == "queue.check"
    finally:
        message_transport.unregister_agent(agent_id)


# ---------------------------------------------------------------------------
# Tier-2: HTTP transport fallback
# ---------------------------------------------------------------------------


def test_deliver_frame_tier2_http_fallback():
    """deliver_frame falls back to HTTP when agent is not in-process."""
    from nucleus.Z_Spore.engine import a2a_transport

    agent_id = "remote-http-agent"
    a2a_transport.register_endpoint(agent_id, "http://remote-host:8888")
    try:
        frame = {"jsonrpc": "2.0", "id": "http-t2", "method": "remote.call", "params": {}}

        with patch(
            "nucleus.Z_Microkernel.mesh.protocols.http_rpc_relay.HttpRPCRelay.call_remote",
            new_callable=AsyncMock,
        ) as mock_http:
            mock_http.return_value = {"status": "ok", "result": "ack"}
            result = _run(a2a_transport.deliver_frame(agent_id, frame))

        assert result["status"] == "delivered"
        assert result["tier"] == "http"
        assert result["target"] == agent_id
        assert result["endpoint"] == "http://remote-host:8888"
        mock_http.assert_called_once()
    finally:
        a2a_transport.unregister_endpoint(agent_id)


def test_deliver_frame_tier2_http_error_falls_to_undelivered():
    """When HTTP transport returns error, deliver_frame returns undelivered."""
    from nucleus.Z_Spore.engine import a2a_transport

    agent_id = "remote-http-err-agent"
    a2a_transport.register_endpoint(agent_id, "http://remote-err:7777")
    try:
        frame = {"jsonrpc": "2.0", "id": "err-t2", "method": "fail.call", "params": {}}

        with patch(
            "nucleus.Z_Microkernel.mesh.protocols.http_rpc_relay.HttpRPCRelay.call_remote",
            new_callable=AsyncMock,
        ) as mock_http:
            mock_http.return_value = {"status": "error", "message": "connection refused"}
            result = _run(a2a_transport.deliver_frame(agent_id, frame))

        assert result["status"] == "undelivered"
    finally:
        a2a_transport.unregister_endpoint(agent_id)


# ---------------------------------------------------------------------------
# Tier-3: no route available — undelivered
# ---------------------------------------------------------------------------


def test_deliver_frame_undelivered_when_no_route():
    """deliver_frame returns undelivered when target has no queue or HTTP endpoint."""
    from nucleus.Z_Spore.engine import a2a_transport

    frame = {"jsonrpc": "2.0", "id": "no-route", "method": "void.call", "params": {}}
    result = _run(a2a_transport.deliver_frame("ghost-agent-zzz", frame))

    assert result["status"] == "undelivered"
    assert result["target"] == "ghost-agent-zzz"


# ---------------------------------------------------------------------------
# DeliveryResult: send_request awaitable wires to deliver_frame
# ---------------------------------------------------------------------------


def test_send_request_await_delivers_inprocess():
    """Awaiting send_request delivers via in-process tier and returns JSON-RPC response."""
    from nucleus.Z_Spore.engine import message_transport
    from nucleus.Z_Spore.engine.a2a_protocol import A2AProtocol

    target = "delivery-result-target"
    message_transport.register_agent(target)
    try:
        proto = A2AProtocol()
        delivery_result = proto.send_request("sender-agent", target, "task.execute", {"x": 1})

        # It must be a dict subclass (sync compatible)
        assert isinstance(delivery_result, dict)
        assert delivery_result["method"] == "task.execute"

        # Awaiting it must deliver via transport
        async def _await_it():
            return await delivery_result

        response = _run(_await_it())
        assert response.get("result", {}).get("status") == "delivered"
    finally:
        message_transport.unregister_agent(target)


def test_send_request_no_await_returns_frame():
    """send_request without await returns the raw JSON-RPC frame (backward compat)."""
    from nucleus.Z_Spore.engine.a2a_protocol import A2AProtocol

    proto = A2AProtocol()
    frame = proto.send_request("from-a", "to-b", "info.query", {"q": "test"})

    assert frame["jsonrpc"] == "2.0"
    assert frame["method"] == "info.query"
    assert frame["params"] == {"q": "test"}
    assert "id" in frame


def test_send_request_await_no_route_returns_explicit_undelivered_result():
    """Awaited send_request must expose transport failure instead of echoing the request frame."""
    from nucleus.Z_Spore.engine.a2a_protocol import A2AProtocol

    proto = A2AProtocol()
    delivery_result = proto.send_request("sender-agent", "ghost-agent", "task.execute", {"x": 1})

    async def _await_it():
        return await delivery_result

    response = _run(_await_it())
    assert response["jsonrpc"] == "2.0"
    assert response["id"] == delivery_result["id"]
    assert response["result"]["status"] == "undelivered"
    assert response["result"]["target"] == "ghost-agent"
    assert "method" not in response


def test_send_request_await_mocked_undelivered_transport_never_returns_raw_frame():
    """Awaited send_request must preserve explicit undelivered transport results."""
    from nucleus.Z_Spore.engine.a2a_protocol import A2AProtocol

    proto = A2AProtocol()
    delivery_result = proto.send_request("sender-agent", "target-agent", "task.execute", {"x": 1})

    async def _await_it():
        return await delivery_result

    with patch(
        "nucleus.Z_Spore.engine.a2a_transport.deliver_frame",
        new_callable=AsyncMock,
    ) as mock_deliver:
        mock_deliver.return_value = {
            "status": "undelivered",
            "target": "target-agent",
            "reason": "simulated-transport-failure",
        }
        response = _run(_await_it())

    assert response["jsonrpc"] == "2.0"
    assert response["id"] == delivery_result["id"]
    assert response["result"]["status"] == "undelivered"
    assert response["result"]["reason"] == "simulated-transport-failure"
    assert "method" not in response


# ---------------------------------------------------------------------------
# bos:// URI routing integration
# ---------------------------------------------------------------------------


def test_bos_execution_task_routes_to_registered_handler():
    """bos://execution/task/create routes to a directly registered task handler
    when coordinator is not available (fallback path)."""
    from nucleus.Z_Microkernel.organs.uri_router import URIRouter

    router = URIRouter()
    received: list[dict] = []

    async def task_handler(uri: str, params: dict | None = None):
        received.append({"uri": uri, "params": params})
        return {"status": "ok", "action": "created", "uri": uri}

    # Remove coordinator so the fallback path to specific handlers is exercised
    router.unregister("execution", "coordinator")
    router.register("execution", "task", task_handler)
    try:
        result = _run(router.call("bos://execution/task/create", {"task_name": "test-job"}))

        # Handler must have been called
        assert len(received) == 1
        assert received[0]["uri"] == "bos://execution/task/create"
        assert received[0]["params"]["task_name"] == "test-job"
        assert result["status"] == "ok"
    finally:
        router.unregister("execution", "task")


def test_bos_memory_workspace_routes_to_handler():
    """bos://memory/workspace/test resolves and calls a registered handler."""
    from nucleus.Z_Microkernel.organs.uri_router import URIRouter

    router = URIRouter()
    called: list[str] = []

    async def workspace_handler(uri: str, params: dict | None = None):
        called.append(uri)
        return {"status": "ok", "uri": uri}

    router.register("memory", "workspace", workspace_handler)
    try:
        result = _run(router.call("bos://memory/workspace/test", None))
        assert len(called) == 1
        assert called[0] == "bos://memory/workspace/test"
        assert result["status"] == "ok"
    finally:
        router.unregister("memory", "workspace")
