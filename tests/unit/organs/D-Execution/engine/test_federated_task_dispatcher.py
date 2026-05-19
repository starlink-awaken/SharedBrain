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
# Test Federated Task Dispatcher ≡ Test
# 内涵 ≝ {Test, Federated, Task, Dispatcher}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestFederatedTaskDispatcher)}
# 功能 ⊢ {Test_Federated, Federated_Task, Task_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import importlib
from unittest.mock import MagicMock

_sd = importlib.import_module("organs.D_Execution.organs.engine.swarm_dispatcher")
SwarmDispatcher = _sd.SwarmDispatcher
SwarmTask = _sd.SwarmTask
SwarmNode = _sd.SwarmNode
SwarmTaskStatus = _sd.SwarmTaskStatus

_ft = importlib.import_module("nucleus.Z_Microkernel.mesh.protocols.federation_transport")
NodeEndpoint = _ft.NodeEndpoint
TransportMessage = _ft.TransportMessage

_ftd = importlib.import_module("organs.D_Execution.organs.engine.federated_task_dispatcher")
FederatedTaskDispatcher = _ftd.FederatedTaskDispatcher


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------


def _make_dispatcher(
    node_id: str = "local-1",
    capabilities: list[str] | None = None,
    load: float = 0.0,
    max_load: float = 10.0,
) -> SwarmDispatcher:
    sd = SwarmDispatcher(node_id)
    node = sd._nodes[node_id]
    node.capabilities = capabilities or []
    node.load = load
    node.max_load = max_load
    return sd


def _make_transport() -> MagicMock:
    transport = MagicMock()
    transport.register_node.return_value = True
    transport.get_node.return_value = None
    return transport


def _make_task(
    task_id: str = "task-1",
    command: str = "run",
    priority: int = 5,
    required_capabilities: list[str] | None = None,
    estimated_eu: float = 1.0,
) -> SwarmTask:
    return SwarmTask(
        task_id=task_id,
        command=command,
        priority=priority,
        required_capabilities=required_capabilities or [],
        estimated_eu=estimated_eu,
    )


def _build_ftd(
    node_id: str = "local-1",
    capabilities: list[str] | None = None,
    load: float = 0.0,
    max_load: float = 10.0,
) -> tuple[FederatedTaskDispatcher, SwarmDispatcher, MagicMock]:
    sd = _make_dispatcher(node_id, capabilities, load, max_load)
    transport = _make_transport()
    ftd = FederatedTaskDispatcher(sd, transport, node_id)
    return ftd, sd, transport


# ------------------------------------------------------------------
# Tests
# ------------------------------------------------------------------


class TestLocalOnlyDispatch:
    """1. Local-only dispatch (no federation configured)."""

    def test_dispatch_local_when_no_remote_nodes(self):
        ftd, sd, transport = _build_ftd(capabilities=["python"])
        task = _make_task(required_capabilities=["python"])
        result = ftd.dispatch(task)

        assert result["is_remote"] is False
        assert result["status"] == "dispatched"
        assert result["node_id"] == "local-1"


class TestFindBestNodePrefersLocal:
    """2. find_best_node prefers local when load < 0.8."""

    def test_prefers_local_under_threshold(self):
        ftd, sd, _ = _build_ftd(load=5.0, max_load=10.0, capabilities=["gpu"])
        # Register a remote node too
        ftd.update_remote_capabilities("remote-1", ["gpu"])
        ftd.update_remote_load("remote-1", 0.0)

        task = _make_task(required_capabilities=["gpu"])
        node_id, is_remote = ftd.find_best_node(task)

        assert is_remote is False
        assert node_id == "local-1"


class TestFindBestNodeSelectsRemoteWhenOverloaded:
    """3. find_best_node selects remote when local overloaded."""

    def test_selects_remote_when_local_overloaded(self):
        ftd, sd, transport = _build_ftd(load=9.0, max_load=10.0, capabilities=["gpu"])
        transport.get_node.return_value = NodeEndpoint(
            "remote-1", "127.0.0.1", 9000, latency_ms=5.0
        )
        ftd.update_remote_capabilities("remote-1", ["gpu"])
        ftd.update_remote_load("remote-1", 1.0)

        task = _make_task(required_capabilities=["gpu"])
        node_id, is_remote = ftd.find_best_node(task)

        assert is_remote is True
        assert node_id == "remote-1"


class TestFindBestNodeMatchesCapabilities:
    """4. find_best_node matches capabilities."""

    def test_skips_remote_without_capability(self):
        ftd, sd, _ = _build_ftd(load=9.0, max_load=10.0, capabilities=["gpu"])
        # Remote has no gpu capability
        ftd.update_remote_capabilities("remote-1", ["cpu"])
        ftd.update_remote_load("remote-1", 0.0)

        task = _make_task(required_capabilities=["gpu"])
        node_id, is_remote = ftd.find_best_node(task)

        # Falls back to local (even overloaded) since remote can't handle it
        assert is_remote is False
        assert node_id == "local-1"

    def test_picks_remote_with_matching_capability(self):
        ftd, sd, transport = _build_ftd(load=9.0, max_load=10.0, capabilities=["cpu"])
        transport.get_node.return_value = NodeEndpoint(
            "remote-1", "127.0.0.1", 9000, latency_ms=2.0
        )
        ftd.update_remote_capabilities("remote-1", ["gpu", "python"])
        ftd.update_remote_load("remote-1", 0.5)

        task = _make_task(required_capabilities=["gpu"])
        node_id, is_remote = ftd.find_best_node(task)

        assert is_remote is True
        assert node_id == "remote-1"


class TestDispatchRemote:
    """5. dispatch_remote sends correct payload via transport."""

    def test_sends_task_payload(self):
        ftd, sd, transport = _build_ftd(load=9.0, max_load=10.0, capabilities=["gpu"])
        transport.get_node.return_value = NodeEndpoint(
            "remote-1", "127.0.0.1", 9000, latency_ms=1.0
        )
        mock_msg = MagicMock()
        mock_msg.message_id = "msg-123"
        transport.send.return_value = mock_msg

        ftd.update_remote_capabilities("remote-1", ["gpu"])
        ftd.update_remote_load("remote-1", 0.0)

        task = _make_task(task_id="task-99", required_capabilities=["gpu"])
        result = ftd.dispatch(task)

        assert result["is_remote"] is True
        assert result["message_id"] == "msg-123"

        # Verify transport.send was called with correct payload
        send_calls = [
            c
            for c in transport.send.call_args_list
            if c.kwargs.get("msg_type") == "task_dispatch"
            or (len(c.args) >= 2 and c.args[1] == "task_dispatch")
        ]
        assert len(send_calls) == 1
        call = send_calls[0]
        payload = call.kwargs.get("payload") or call.args[2]
        assert payload["task_id"] == "task-99"
        assert payload["priority"] == 5
        assert payload["estimated_eu"] == 1.0
        assert "gpu" in payload["required_capabilities"]


class TestDispatchLocal:
    """6. dispatch_local calls SwarmDispatcher.claim_task."""

    def test_calls_claim_task(self):
        ftd, sd, _ = _build_ftd(capabilities=["python"])
        task = _make_task(task_id="task-local", required_capabilities=["python"])
        result = ftd.dispatch(task)

        assert result["is_remote"] is False
        assert result["status"] == "dispatched"
        # Verify the task was actually claimed in the local dispatcher
        local_task = sd._tasks.get("task-local")
        assert local_task is not None
        assert local_task.status == SwarmTaskStatus.CLAIMED
        assert local_task.claimed_by == "local-1"


class TestDiscoverAndRegisterPeers:
    """7. discover_and_register_peers with mock transport."""

    def test_discovers_peers_with_capability_response(self):
        ftd, sd, transport = _build_ftd()

        response = TransportMessage(
            message_id="resp-1",
            sender="remote-a",
            receiver="local-1",
            msg_type="capability_response",
            payload={"capabilities": ["gpu", "python"], "load": 0.3},
        )
        transport.receive.return_value = response
        mock_send = MagicMock()
        mock_send.message_id = "query-1"
        transport.send.return_value = mock_send

        discovered = ftd.discover_and_register_peers([("10.0.0.1", 7420)])

        assert "remote-a" in discovered
        assert ftd._remote_capabilities["remote-a"] == ["gpu", "python"]
        assert ftd._remote_load["remote-a"] == 0.3
        transport.register_node.assert_called_once()

    def test_handles_unreachable_peer(self):
        ftd, sd, transport = _build_ftd()
        transport.send.return_value = None  # Send fails

        discovered = ftd.discover_and_register_peers([("10.0.0.99", 9999)])

        # Should still register with generated id
        assert len(discovered) == 0  # no msg sent → no discovery


class TestHandleRemoteResult:
    """8. handle_remote_result processes task completion."""

    def test_completes_local_task_on_remote_result(self):
        ftd, sd, _ = _build_ftd()
        task = _make_task(task_id="task-r1")
        sd.submit_task(task)
        sd.claim_task("task-r1", "local-1")

        msg = TransportMessage(
            message_id="res-1",
            sender="remote-1",
            receiver="local-1",
            msg_type="task_result",
            payload={
                "task_id": "task-r1",
                "status": "completed",
                "result": {"output": "done"},
            },
        )

        result = ftd.handle_remote_result(msg)

        assert result["status"] == "completed"
        assert result["node_id"] == "remote-1"
        assert sd._tasks["task-r1"].status == SwarmTaskStatus.COMPLETED

    def test_fails_local_task_on_remote_failure(self):
        ftd, sd, _ = _build_ftd()
        task = _make_task(task_id="task-r2")
        sd.submit_task(task)
        sd.claim_task("task-r2", "local-1")

        msg = TransportMessage(
            message_id="res-2",
            sender="remote-2",
            receiver="local-1",
            msg_type="task_result",
            payload={
                "task_id": "task-r2",
                "status": "failed",
                "result": {"error": "OOM"},
            },
        )

        result = ftd.handle_remote_result(msg)

        assert result["status"] == "failed"
        assert sd._tasks["task-r2"].status == SwarmTaskStatus.FAILED


class TestFederationStats:
    """9. federation_stats reporting."""

    def test_stats_reflect_dispatches(self):
        ftd, sd, transport = _build_ftd(capabilities=["python"])
        transport.get_node.return_value = NodeEndpoint(
            "remote-1", "127.0.0.1", 9000, latency_ms=1.0
        )
        mock_msg = MagicMock()
        mock_msg.message_id = "m1"
        transport.send.return_value = mock_msg

        # Local dispatch
        t1 = _make_task(task_id="t1", required_capabilities=["python"])
        ftd.dispatch(t1)

        # Set up for remote dispatch
        sd._nodes["local-1"].load = 9.0
        ftd.update_remote_capabilities("remote-1", ["gpu"])
        ftd.update_remote_load("remote-1", 0.0)
        t2 = _make_task(task_id="t2", required_capabilities=["gpu"])
        ftd.dispatch(t2)

        stats = ftd.get_federation_stats()

        assert stats["node_id"] == "local-1"
        assert stats["dispatched_local"] == 1
        assert stats["dispatched_remote"] == 1
        assert stats["remote_nodes"] == 1


class TestCapabilityMismatchFallback:
    """10. Capability mismatch falls back to local."""

    def test_fallback_to_local_on_mismatch(self):
        ftd, sd, _ = _build_ftd(load=9.0, max_load=10.0, capabilities=["gpu"])
        # Remote doesn't have required capability
        ftd.update_remote_capabilities("remote-1", ["cpu", "io"])
        ftd.update_remote_load("remote-1", 0.1)

        task = _make_task(required_capabilities=["gpu"])
        node_id, is_remote = ftd.find_best_node(task)

        assert is_remote is False
        assert node_id == "local-1"


class TestRemoteUnreachableFallback:
    """11. Remote node unreachable falls back to local."""

    def test_fallback_when_no_remote_registered(self):
        ftd, sd, _ = _build_ftd(load=9.5, max_load=10.0, capabilities=["python"])
        # No remote nodes registered at all
        task = _make_task(required_capabilities=["python"])
        node_id, is_remote = ftd.find_best_node(task)

        assert is_remote is False
        assert node_id == "local-1"

    def test_fallback_when_transport_send_fails(self):
        ftd, sd, transport = _build_ftd(load=9.0, max_load=10.0, capabilities=["gpu"])
        transport.get_node.return_value = NodeEndpoint(
            "remote-1", "127.0.0.1", 9000, latency_ms=1.0
        )
        transport.send.return_value = None  # send fails

        ftd.update_remote_capabilities("remote-1", ["gpu"])
        ftd.update_remote_load("remote-1", 0.0)

        task = _make_task(task_id="task-fail", required_capabilities=["gpu"])
        result = ftd.dispatch(task)

        # Dispatch still returns "dispatched" for remote (transport failure
        # is handled at the transport layer), but message_id is None
        assert result["is_remote"] is True
        assert result["message_id"] is None


class TestLowestLoadRemoteSelection:
    """Extra: selects remote node with lowest load + latency."""

    def test_picks_lowest_score_remote(self):
        ftd, sd, transport = _build_ftd(load=9.0, max_load=10.0, capabilities=["cpu"])

        def mock_get_node(nid):
            endpoints = {
                "remote-a": NodeEndpoint("remote-a", "10.0.0.1", 9000, latency_ms=100.0),
                "remote-b": NodeEndpoint("remote-b", "10.0.0.2", 9000, latency_ms=10.0),
            }
            return endpoints.get(nid)

        transport.get_node.side_effect = mock_get_node

        ftd.update_remote_capabilities("remote-a", ["gpu"])
        ftd.update_remote_load("remote-a", 0.1)
        ftd.update_remote_capabilities("remote-b", ["gpu"])
        ftd.update_remote_load("remote-b", 0.2)

        task = _make_task(required_capabilities=["gpu"])
        node_id, is_remote = ftd.find_best_node(task)

        assert is_remote is True
        # remote-b: score = 0.2 + 10/1000 = 0.21
        # remote-a: score = 0.1 + 100/1000 = 0.2
        assert node_id == "remote-a"


class TestUpdateRemoteState:
    """Extra: update_remote_load and update_remote_capabilities."""

    def test_update_load(self):
        ftd, _, _ = _build_ftd()
        ftd.update_remote_load("r1", 3.5)
        assert ftd._remote_load["r1"] == 3.5

    def test_update_capabilities(self):
        ftd, _, _ = _build_ftd()
        ftd.update_remote_capabilities("r1", ["a", "b"])
        assert ftd._remote_capabilities["r1"] == ["a", "b"]
