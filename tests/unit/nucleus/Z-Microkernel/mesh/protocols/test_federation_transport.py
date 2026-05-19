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
# Test Federation Transport ≡ Test
# 内涵 ≝ {Test, Federation, Transport}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFederationTransport)}
# 功能 ⊢ {Test_Federation, Federation_Transport, Transport_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import json
import time

import pytest

from nucleus.Z_Microkernel.mesh.protocols.federation_transport import (
    FederationTransport,
    NodeEndpoint,
    TransportMessage,
)

# ------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------


@pytest.fixture()
def node_a() -> FederationTransport:
    return FederationTransport("node-a", host="127.0.0.1", port=9000)


@pytest.fixture()
def node_b() -> FederationTransport:
    return FederationTransport("node-b", host="127.0.0.1", port=9001)


@pytest.fixture()
def connected_pair(node_a: FederationTransport, node_b: FederationTransport):
    """Two nodes registered with each other."""
    node_a.register_node(NodeEndpoint("node-b", "127.0.0.1", 9001))
    node_b.register_node(NodeEndpoint("node-a", "127.0.0.1", 9000))
    return node_a, node_b


# ------------------------------------------------------------------
# Node management
# ------------------------------------------------------------------


class TestNodeManagement:
    def test_register_node(self, node_a: FederationTransport) -> None:
        ep = NodeEndpoint("node-b", "127.0.0.1", 9001)
        assert node_a.register_node(ep) is True
        assert node_a.get_node("node-b") is ep
        assert ep.status == "connected"

    def test_register_self_rejected(self, node_a: FederationTransport) -> None:
        ep = NodeEndpoint("node-a", "127.0.0.1", 9000)
        assert node_a.register_node(ep) is False

    def test_unregister_node(self, node_a: FederationTransport) -> None:
        node_a.register_node(NodeEndpoint("node-b", "127.0.0.1", 9001))
        assert node_a.unregister_node("node-b") is True
        assert node_a.get_node("node-b") is None

    def test_unregister_unknown_node(self, node_a: FederationTransport) -> None:
        assert node_a.unregister_node("ghost") is False

    def test_list_nodes_all(self, connected_pair) -> None:
        node_a, _ = connected_pair
        nodes = node_a.list_nodes()
        assert len(nodes) == 1
        assert nodes[0].node_id == "node-b"

    def test_list_nodes_by_status(self, node_a: FederationTransport) -> None:
        ep = NodeEndpoint("node-b", "127.0.0.1", 9001)
        node_a.register_node(ep)
        assert len(node_a.list_nodes(status="connected")) == 1
        assert len(node_a.list_nodes(status="failed")) == 0


# ------------------------------------------------------------------
# Messaging
# ------------------------------------------------------------------


class TestMessaging:
    def test_send_and_deliver(self, connected_pair) -> None:
        node_a, node_b = connected_pair
        msg = node_a.send("node-b", "request", {"cmd": "ping"})
        assert msg.sender == "node-a"
        assert msg.receiver == "node-b"
        node_a.deliver_to(node_b)
        received = node_b.receive(timeout=0.1)
        assert received is not None
        assert received.payload == {"cmd": "ping"}

    def test_send_to_unknown_node(self, node_a: FederationTransport) -> None:
        msg = node_a.send("ghost", "request", {})
        assert msg.sender == "node-a"
        assert node_a.get_stats()["messages_dropped"] == 1

    def test_broadcast(self, node_a: FederationTransport) -> None:
        node_a.register_node(NodeEndpoint("node-b", "127.0.0.1", 9001))
        node_a.register_node(NodeEndpoint("node-c", "127.0.0.1", 9002))
        msgs = node_a.broadcast("request", {"action": "sync"})
        assert len(msgs) == 2

    def test_receive_empty_returns_none(self, node_a: FederationTransport) -> None:
        assert node_a.receive(timeout=0.05) is None

    def test_peek(self, connected_pair) -> None:
        node_a, node_b = connected_pair
        assert node_b.peek() == 0
        node_a.send("node-b", "request", {"x": 1})
        node_a.deliver_to(node_b)
        assert node_b.peek() == 1


# ------------------------------------------------------------------
# Heartbeat
# ------------------------------------------------------------------


class TestHeartbeat:
    def test_send_heartbeat(self, connected_pair) -> None:
        node_a, node_b = connected_pair
        assert node_a.send_heartbeat("node-b") is True
        node_a.deliver_to(node_b)
        msg = node_b.receive(timeout=0.1)
        assert msg is not None
        assert msg.msg_type == "heartbeat"

    def test_process_heartbeat_updates_status(self, connected_pair) -> None:
        node_a, node_b = connected_pair
        hb = TransportMessage(
            message_id="hb-1",
            sender="node-a",
            receiver="node-b",
            msg_type="heartbeat",
            payload={"node_id": "node-a", "timestamp": time.time()},
        )
        node_b.process_heartbeat(hb)
        ep = node_b.get_node("node-a")
        assert ep is not None
        assert ep.status == "connected"
        assert ep.last_heartbeat is not None

    def test_check_health_disconnected(self, connected_pair) -> None:
        node_a, node_b = connected_pair
        ep = node_a.get_node("node-b")
        assert ep is not None
        ep.last_heartbeat = time.time() - 20  # well past timeout
        health = node_a.check_health()
        assert health["node-b"] == "disconnected"


# ------------------------------------------------------------------
# Serialization
# ------------------------------------------------------------------


class TestSerialization:
    def test_round_trip(self, node_a: FederationTransport) -> None:
        msg = TransportMessage(
            message_id="m1",
            sender="node-a",
            receiver="node-b",
            msg_type="request",
            payload={"key": "value"},
            timestamp=1000.0,
            ttl=60,
        )
        data = node_a.serialize(msg)
        assert isinstance(data, bytes)
        restored = node_a.deserialize(data)
        assert restored.message_id == msg.message_id
        assert restored.payload == msg.payload
        assert restored.ttl == 60

    def test_serialize_is_json(self, node_a: FederationTransport) -> None:
        msg = TransportMessage("m2", "a", "b", "request", {"v": 1})
        data = node_a.serialize(msg)
        parsed = json.loads(data)
        assert parsed["message_id"] == "m2"


# ------------------------------------------------------------------
# Queue management & stats
# ------------------------------------------------------------------


class TestQueueManagement:
    def test_expire_messages(self, connected_pair) -> None:
        node_a, _ = connected_pair
        # Send a message with very short TTL
        msg = node_a.send("node-b", "request", {"x": 1})
        msg.ttl = 0  # already expired
        msg.timestamp = time.time() - 1
        expired = node_a.expire_messages()
        assert expired >= 1
        assert node_a.get_stats()["messages_expired"] >= 1

    def test_get_stats(self, node_a: FederationTransport) -> None:
        stats = node_a.get_stats()
        assert "messages_sent" in stats
        assert "node_count" in stats
        assert stats["node_count"] == 0
