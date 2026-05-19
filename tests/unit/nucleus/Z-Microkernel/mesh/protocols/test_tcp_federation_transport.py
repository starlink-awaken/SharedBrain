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
# Test Tcp Federation Transport ≡ Test
# 内涵 ≝ {Test, Tcp, Federation, Transport}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTcpFederationTransport)}
# 功能 ⊢ {Test_Tcp, Tcp_Federation, Federation_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import json
import socket
import struct
import threading
import time

from nucleus.Z_Microkernel.mesh.protocols.tcp_federation_transport import (
    _HEADER_FMT,
    _HEADER_SIZE,
    NodeEndpoint,
    TcpClient,
    TcpFederationTransport,
    TcpServer,
    TransportMessage,
)

# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------


def _make_pair():
    """Create two started TcpFederationTransport instances registered with each other."""
    a = TcpFederationTransport("node-a", "127.0.0.1", 0)
    b = TcpFederationTransport("node-b", "127.0.0.1", 0)
    a.start()
    b.start()
    a.register_node(NodeEndpoint("node-b", "127.0.0.1", b.port, "connected"))
    b.register_node(NodeEndpoint("node-a", "127.0.0.1", a.port, "connected"))
    return a, b


# ------------------------------------------------------------------
# TcpServer tests
# ------------------------------------------------------------------


class TestTcpServer:
    def test_server_starts_and_binds(self) -> None:
        received: list[bytes] = []
        srv = TcpServer("127.0.0.1", 0, received.append)
        srv.start()
        try:
            assert srv.port > 0
            assert srv._running is True
        finally:
            srv.stop()

    def test_server_stops_cleanly(self) -> None:
        srv = TcpServer("127.0.0.1", 0, lambda _: None)
        srv.start()
        port = srv.port
        srv.stop()
        assert srv._running is False
        assert srv._sock is None
        # port should be free again — bind to it to verify
        probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind(("127.0.0.1", port))
        finally:
            probe.close()

    def test_server_receives_message(self) -> None:
        received: list[bytes] = []
        srv = TcpServer("127.0.0.1", 0, received.append)
        srv.start()
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect(("127.0.0.1", srv.port))
            payload = b'{"hello":"world"}'
            sock.sendall(struct.pack(_HEADER_FMT, len(payload)) + payload)
            sock.close()
            time.sleep(0.2)
            assert len(received) == 1
            assert received[0] == payload
        finally:
            srv.stop()


# ------------------------------------------------------------------
# TcpClient tests
# ------------------------------------------------------------------


class TestTcpClient:
    def test_client_connect_and_send(self) -> None:
        received: list[bytes] = []
        srv = TcpServer("127.0.0.1", 0, received.append)
        srv.start()
        try:
            client = TcpClient()
            ok = client.send("127.0.0.1", srv.port, b"ping")
            assert ok is True
            time.sleep(0.2)
            assert len(received) == 1
            assert received[0] == b"ping"
            client.close_all()
        finally:
            srv.stop()

    def test_client_connection_refused(self) -> None:
        client = TcpClient()
        ok = client.send("127.0.0.1", 1, b"nope")
        assert ok is False
        client.close_all()


# ------------------------------------------------------------------
# Length-prefix protocol test
# ------------------------------------------------------------------


class TestLengthPrefix:
    def test_length_prefix_protocol(self) -> None:
        received: list[bytes] = []
        srv = TcpServer("127.0.0.1", 0, received.append)
        srv.start()
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect(("127.0.0.1", srv.port))
            data = b"A" * 256
            header = struct.pack(_HEADER_FMT, len(data))
            assert len(header) == _HEADER_SIZE == 4
            sock.sendall(header + data)
            sock.close()
            time.sleep(0.2)
            assert received[0] == data
        finally:
            srv.stop()


# ------------------------------------------------------------------
# TcpFederationTransport tests
# ------------------------------------------------------------------


class TestTransportNodeManagement:
    def test_transport_register_node(self) -> None:
        t = TcpFederationTransport("node-x", "127.0.0.1", 0)
        t.start()
        try:
            ep = NodeEndpoint("node-y", "127.0.0.1", 55555, "unknown")
            assert t.register_node(ep) is True
            assert t.get_node("node-y") is ep
            assert ep.status == "connected"
        finally:
            t.stop()

    def test_register_self_rejected(self) -> None:
        t = TcpFederationTransport("node-x", "127.0.0.1", 0)
        t.start()
        try:
            assert t.register_node(NodeEndpoint("node-x", "127.0.0.1", 1)) is False
        finally:
            t.stop()

    def test_unregister_node(self) -> None:
        t = TcpFederationTransport("node-x", "127.0.0.1", 0)
        t.start()
        try:
            t.register_node(NodeEndpoint("node-y", "127.0.0.1", 1))
            assert t.unregister_node("node-y") is True
            assert t.get_node("node-y") is None
        finally:
            t.stop()

    def test_list_nodes_filter(self) -> None:
        t = TcpFederationTransport("node-x", "127.0.0.1", 0)
        t.start()
        try:
            t.register_node(NodeEndpoint("a", "127.0.0.1", 1))
            t.register_node(NodeEndpoint("b", "127.0.0.1", 2))
            node_b = t.get_node("b")
            assert node_b is not None
            node_b.status = "failed"
            assert len(t.list_nodes(status="connected")) == 1
        finally:
            t.stop()


class TestTransportMessaging:
    def test_transport_send_receive(self) -> None:
        a, b = _make_pair()
        try:
            msg = a.send("node-b", "test", {"data": "hello"})
            assert msg is not None
            received = b.receive(timeout=2.0)
            assert received is not None
            assert received.payload["data"] == "hello"
            assert received.sender == "node-a"
            assert received.receiver == "node-b"
        finally:
            a.stop()
            b.stop()

    def test_transport_broadcast(self) -> None:
        a = TcpFederationTransport("node-a", "127.0.0.1", 0)
        b = TcpFederationTransport("node-b", "127.0.0.1", 0)
        c = TcpFederationTransport("node-c", "127.0.0.1", 0)
        a.start()
        b.start()
        c.start()
        try:
            a.register_node(NodeEndpoint("node-b", "127.0.0.1", b.port))
            a.register_node(NodeEndpoint("node-c", "127.0.0.1", c.port))
            b.register_node(NodeEndpoint("node-a", "127.0.0.1", a.port))
            c.register_node(NodeEndpoint("node-a", "127.0.0.1", a.port))

            msgs = a.broadcast("announce", {"v": 1})
            assert len(msgs) == 2

            rb = b.receive(timeout=2.0)
            rc = c.receive(timeout=2.0)
            assert rb is not None
            assert rc is not None
            assert rb.payload["v"] == 1
            assert rc.payload["v"] == 1
        finally:
            a.stop()
            b.stop()
            c.stop()

    def test_transport_message_serialization(self) -> None:
        a, b = _make_pair()
        try:
            payload = {"key": "value", "number": 42, "nested": {"ok": True}}
            a.send("node-b", "data", payload)
            received = b.receive(timeout=2.0)
            assert received is not None
            assert received.payload == payload
        finally:
            a.stop()
            b.stop()

    def test_transport_large_payload(self) -> None:
        a, b = _make_pair()
        try:
            big = {"blob": "X" * 8192}
            a.send("node-b", "big", big)
            received = b.receive(timeout=2.0)
            assert received is not None
            assert len(received.payload["blob"]) == 8192
        finally:
            a.stop()
            b.stop()

    def test_transport_multiple_messages(self) -> None:
        a, b = _make_pair()
        try:
            for i in range(10):
                a.send("node-b", "seq", {"i": i})
            results = []
            for _ in range(10):
                m = b.receive(timeout=2.0)
                assert m is not None
                results.append(m.payload["i"])
            assert results == list(range(10))
        finally:
            a.stop()
            b.stop()

    def test_transport_concurrent_sends(self) -> None:
        a, b = _make_pair()
        try:
            errors: list[str] = []

            def sender(idx: int) -> None:
                try:
                    a.send("node-b", "thread", {"idx": idx})
                except Exception as exc:  # noqa: BLE001
                    errors.append(str(exc))

            threads = [threading.Thread(target=sender, args=(i,)) for i in range(5)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            assert not errors
            received_count = 0
            for _ in range(5):
                m = b.receive(timeout=2.0)
                if m is not None:
                    received_count += 1
            assert received_count == 5
        finally:
            a.stop()
            b.stop()

    def test_transport_connection_refused(self) -> None:
        a = TcpFederationTransport("node-a", "127.0.0.1", 0)
        a.start()
        try:
            a.register_node(NodeEndpoint("ghost", "127.0.0.1", 1))
            msg = a.send("ghost", "ping", {})
            assert msg is None
            assert a.get_stats()["messages_dropped"] >= 1
        finally:
            a.stop()

    def test_send_to_unknown_node(self) -> None:
        a = TcpFederationTransport("node-a", "127.0.0.1", 0)
        a.start()
        try:
            msg = a.send("nobody", "ping", {})
            assert msg is None
        finally:
            a.stop()

    def test_transport_bidirectional(self) -> None:
        a, b = _make_pair()
        try:
            a.send("node-b", "ping", {"from": "a"})
            b.send("node-a", "pong", {"from": "b"})
            rb = b.receive(timeout=2.0)
            ra = a.receive(timeout=2.0)
            assert rb is not None and rb.payload["from"] == "a"
            assert ra is not None and ra.payload["from"] == "b"
        finally:
            a.stop()
            b.stop()


class TestTransportAutoPort:
    def test_transport_auto_port(self) -> None:
        t = TcpFederationTransport("x", "127.0.0.1", 0)
        t.start()
        try:
            assert t.port > 0
        finally:
            t.stop()


class TestTransportHeartbeat:
    def test_transport_heartbeat_rtt(self) -> None:
        a, b = _make_pair()
        try:
            assert a.send_heartbeat("node-b") is True
            hb = b.receive(timeout=2.0)
            assert hb is not None
            assert hb.msg_type == "heartbeat"
            b.process_heartbeat(hb)
            node_a_view = b.get_node("node-a")
            assert node_a_view is not None
            assert node_a_view.last_heartbeat is not None
        finally:
            a.stop()
            b.stop()

    def test_transport_heartbeat_health_check(self) -> None:
        a, b = _make_pair()
        try:
            # Force last_heartbeat to be in the past
            node_b_view = a.get_node("node-b")
            assert node_b_view is not None
            node_b_view.last_heartbeat = time.time() - 20
            health = a.check_health()
            assert health["node-b"] == "disconnected"
        finally:
            a.stop()
            b.stop()

    def test_heartbeat_unknown_target(self) -> None:
        a = TcpFederationTransport("node-a", "127.0.0.1", 0)
        a.start()
        try:
            assert a.send_heartbeat("nobody") is False
        finally:
            a.stop()


class TestTransportTTL:
    def test_transport_ttl_expiry(self) -> None:
        a, b = _make_pair()
        try:
            msg = TransportMessage(
                message_id="exp-1",
                sender="node-a",
                receiver="node-b",
                msg_type="old",
                payload={"stale": True},
                timestamp=time.time() - 100,
                ttl=1,
            )
            data = json.dumps(
                {
                    "message_id": msg.message_id,
                    "sender": msg.sender,
                    "receiver": msg.receiver,
                    "msg_type": msg.msg_type,
                    "payload": msg.payload,
                    "timestamp": msg.timestamp,
                    "ttl": msg.ttl,
                },
                separators=(",", ":"),
            ).encode()

            # Send raw expired message directly over TCP
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect(("127.0.0.1", b.port))
            sock.sendall(struct.pack(_HEADER_FMT, len(data)) + data)
            sock.close()
            time.sleep(0.3)

            received = b.receive(timeout=0.5)
            assert received is None
            assert b.get_stats()["messages_expired"] >= 1
        finally:
            a.stop()
            b.stop()


class TestTransportStats:
    def test_transport_stats(self) -> None:
        a, b = _make_pair()
        try:
            a.send("node-b", "s", {"x": 1})
            b.receive(timeout=2.0)
            sa = a.get_stats()
            sb = b.get_stats()
            assert sa["messages_sent"] >= 1
            assert sb["messages_received"] >= 1
            assert sa["node_count"] == 1
        finally:
            a.stop()
            b.stop()


class TestTransportPeek:
    def test_transport_peek_inbox(self) -> None:
        a, b = _make_pair()
        try:
            a.send("node-b", "p", {"v": 1})
            a.send("node-b", "p", {"v": 2})
            time.sleep(0.3)
            assert b.peek() >= 2
            b.receive(timeout=1.0)
            assert b.peek() >= 1
        finally:
            a.stop()
            b.stop()


class TestTransportNodeLifecycle:
    def test_transport_node_lifecycle(self) -> None:
        a, b = _make_pair()
        try:
            # Send works
            msg = a.send("node-b", "ok", {})
            assert msg is not None

            # Unregister → send fails
            a.unregister_node("node-b")
            msg2 = a.send("node-b", "fail", {})
            assert msg2 is None

            # Re-register → send works again
            a.register_node(NodeEndpoint("node-b", "127.0.0.1", b.port))
            msg3 = a.send("node-b", "ok2", {})
            assert msg3 is not None
        finally:
            a.stop()
            b.stop()
