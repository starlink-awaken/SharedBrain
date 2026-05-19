from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tcp Federation Transport ≡ Module
# 内涵 ≝ {Tcp, Federation, Transport}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TcpFederationTransport)}
# 功能 ⊢ {Tcp_Federation, Federation_Transport, Transport_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: protocol
# status: active
# ---

import json
import logging
import queue
import socket
import struct
import threading
import time
import uuid
from collections.abc import Callable
from dataclasses import asdict
from typing import Any

from nucleus.Z_Microkernel.mesh.protocols.federation_transport import (
    NodeEndpoint,
    TransportMessage,
)

logger = logging.getLogger(__name__)

_HEADER_FMT = "!I"
_HEADER_SIZE = struct.calcsize(_HEADER_FMT)


def _recv_exact(sock: socket.socket, n: int) -> bytes:
    """Read exactly *n* bytes from *sock*, or raise ``ConnectionError``."""
    chunks: list[bytes] = []
    remaining = n
    while remaining > 0:
        chunk = sock.recv(remaining)
        if not chunk:
            raise ConnectionError("connection closed while reading")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


# ------------------------------------------------------------------
# TcpServer — background TCP listener
# ------------------------------------------------------------------


class TcpServer:
    """Accept inbound TCP connections and deliver length-prefixed messages."""

    def __init__(self, host: str, port: int, on_message: Callable[[bytes], None]) -> None:
        self.host = host
        self.port = port
        self.on_message = on_message
        self._sock: socket.socket | None = None
        self._thread: threading.Thread | None = None
        self._running = False

    # -- lifecycle ---------------------------------------------------

    def start(self) -> None:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind((self.host, self.port))
        self.port = self._sock.getsockname()[1]  # resolve port=0
        self._sock.listen(32)
        self._sock.settimeout(0.5)
        self._running = True
        self._thread = threading.Thread(
            target=self._accept_loop, daemon=True, name=f"tcp-srv-{self.port}"
        )
        self._thread.start()
        logger.info("TcpServer listening on %s:%d", self.host, self.port)

    def stop(self) -> None:
        self._running = False
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
            self._sock = None
        if self._thread is not None:
            self._thread.join(timeout=3)
            self._thread = None

    # -- internal ----------------------------------------------------

    def _accept_loop(self) -> None:
        while self._running:
            sock = self._sock
            if sock is None:
                break
            try:
                conn, _addr = sock.accept()
            except TimeoutError:
                continue
            except OSError:
                break
            t = threading.Thread(
                target=self._safe_handle,
                args=(conn,),
                daemon=True,
            )
            t.start()

    def _safe_handle(self, conn: socket.socket) -> None:
        try:
            conn.settimeout(5.0)
            self._handle_connection(conn)
        except (OSError, ConnectionError, struct.error):
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass

    def _handle_connection(self, conn: socket.socket) -> None:
        """Read length-prefixed messages from *conn* until it closes."""
        while self._running:
            header = _recv_exact(conn, _HEADER_SIZE)
            length = struct.unpack(_HEADER_FMT, header)[0]
            data = _recv_exact(conn, length)
            self.on_message(data)


# ------------------------------------------------------------------
# TcpClient — outbound connection helper
# ------------------------------------------------------------------


class TcpClient:
    """Send length-prefixed messages over reusable TCP connections."""

    def __init__(self) -> None:
        self._connections: dict[tuple[str, int], socket.socket] = {}
        self._send_locks: dict[tuple[str, int], threading.Lock] = {}
        self._registry_lock = threading.Lock()

    def _get_connection(self, host: str, port: int) -> tuple[socket.socket, threading.Lock]:
        key = (host, port)
        with self._registry_lock:
            sock = self._connections.get(key)
            send_lock = self._send_locks.get(key)
            if sock is None or send_lock is None:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5.0)
                sock.connect(key)
                send_lock = threading.Lock()
                self._connections[key] = sock
                self._send_locks[key] = send_lock
        return sock, send_lock

    def _drop_connection(self, host: str, port: int) -> None:
        key = (host, port)
        with self._registry_lock:
            sock = self._connections.pop(key, None)
            self._send_locks.pop(key, None)
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass

    def send(self, host: str, port: int, data: bytes) -> bool:
        frame = struct.pack(_HEADER_FMT, len(data)) + data
        for _attempt in range(2):
            try:
                sock, send_lock = self._get_connection(host, port)
                with send_lock:
                    sock.sendall(frame)
                return True
            except (OSError, ConnectionError):
                self._drop_connection(host, port)
        logger.debug("send failed to %s:%d", host, port)
        return False

    def close_all(self) -> None:
        """Close all cached outbound sockets."""
        with self._registry_lock:
            sockets = list(self._connections.values())
            self._connections.clear()
            self._send_locks.clear()
        for sock in sockets:
            try:
                sock.close()
            except OSError:
                pass


# ------------------------------------------------------------------
# TcpFederationTransport — real TCP drop-in transport
# ------------------------------------------------------------------


class TcpFederationTransport:
    """Drop-in replacement for ``FederationTransport`` using real TCP sockets.

    Each instance binds a ``TcpServer`` to *host:port* and uses a ``TcpClient``
    for outbound delivery.  Messages are length-prefixed JSON over TCP.
    """

    HEARTBEAT_INTERVAL = 5.0
    CONNECTION_TIMEOUT = 10.0
    MAX_QUEUE_SIZE = 1000

    def __init__(
        self,
        node_id: str,
        host: str = "127.0.0.1",
        port: int = 0,
    ) -> None:
        self.node_id = node_id
        self.host = host
        self.port = port

        self._lock = threading.Lock()
        self._nodes: dict[str, NodeEndpoint] = {}
        self._inbox: queue.Queue[TransportMessage] = queue.Queue()
        self._client = TcpClient()
        self._server = TcpServer(host, port, self._on_message)

        self._stats: dict[str, int] = {
            "messages_sent": 0,
            "messages_received": 0,
            "messages_dropped": 0,
            "heartbeats_sent": 0,
            "heartbeats_received": 0,
            "messages_expired": 0,
        }

    # -- lifecycle ---------------------------------------------------

    def start(self) -> None:
        self._server.start()
        self.port = self._server.port

    def stop(self) -> None:
        self._server.stop()
        self._client.close_all()

    # -- internal callback -------------------------------------------

    def _on_message(self, data: bytes) -> None:
        """Called by ``TcpServer`` when a full message arrives."""
        try:
            msg = self._deserialize(data)
        except (json.JSONDecodeError, KeyError, TypeError):
            logger.warning("failed to deserialize inbound message")
            return
        # TTL check
        if time.time() - msg.timestamp > msg.ttl:
            with self._lock:
                self._stats["messages_expired"] += 1
            return
        self._inbox.put(msg)

    # -- node management ---------------------------------------------

    def register_node(self, endpoint: NodeEndpoint) -> bool:
        with self._lock:
            if endpoint.node_id == self.node_id:
                logger.warning("Cannot register self as remote node")
                return False
            self._nodes[endpoint.node_id] = endpoint
            endpoint.status = "connected"
            logger.info(
                "Registered node %s at %s:%d",
                endpoint.node_id,
                endpoint.host,
                endpoint.port,
            )
            return True

    def unregister_node(self, node_id: str) -> bool:
        with self._lock:
            if node_id not in self._nodes:
                return False
            del self._nodes[node_id]
            logger.info("Unregistered node %s", node_id)
            return True

    def get_node(self, node_id: str) -> NodeEndpoint | None:
        with self._lock:
            return self._nodes.get(node_id)

    def list_nodes(self, status: str | None = None) -> list[NodeEndpoint]:
        with self._lock:
            nodes = list(self._nodes.values())
        if status is not None:
            nodes = [n for n in nodes if n.status == status]
        return nodes

    # -- messaging ---------------------------------------------------

    def send(
        self, receiver: str, msg_type: str, payload: dict[str, Any]
    ) -> TransportMessage | None:
        msg = TransportMessage(
            message_id=str(uuid.uuid4()),
            sender=self.node_id,
            receiver=receiver,
            msg_type=msg_type,
            payload=payload,
        )
        with self._lock:
            node = self._nodes.get(receiver)
            if node is None or node.status == "failed":
                self._stats["messages_dropped"] += 1
                logger.warning("Cannot send to %s: node not available", receiver)
                return None

        data = self._serialize(msg)
        ok = self._client.send(node.host, node.port, data)
        if not ok:
            with self._lock:
                self._stats["messages_dropped"] += 1
            return None
        with self._lock:
            self._stats["messages_sent"] += 1
        logger.debug("Sent %s to %s (id=%s)", msg_type, receiver, msg.message_id)
        return msg

    def broadcast(
        self, msg_type: str, payload: dict[str, Any]
    ) -> list[TransportMessage]:
        with self._lock:
            node_ids = list(self._nodes.keys())
        results: list[TransportMessage] = []
        for nid in node_ids:
            msg = self.send(nid, msg_type, payload)
            if msg is not None:
                results.append(msg)
        return results

    def receive(self, timeout: float | None = None) -> TransportMessage | None:
        try:
            msg = self._inbox.get(timeout=timeout)
        except queue.Empty:
            return None
        with self._lock:
            self._stats["messages_received"] += 1
        return msg

    def peek(self) -> int:
        return self._inbox.qsize()

    # -- heartbeat ---------------------------------------------------

    def send_heartbeat(self, target: str) -> bool:
        with self._lock:
            node = self._nodes.get(target)
            if node is None:
                return False
        payload = {"node_id": self.node_id, "timestamp": time.time()}
        msg = self.send(target, "heartbeat", payload)
        if msg is None:
            return False
        with self._lock:
            self._stats["heartbeats_sent"] += 1
        return True

    def process_heartbeat(self, msg: TransportMessage) -> None:
        with self._lock:
            node = self._nodes.get(msg.sender)
            if node is None:
                return
            now = time.time()
            if node.last_heartbeat is not None:
                node.latency_ms = (now - msg.payload.get("timestamp", now)) * 1000
            node.last_heartbeat = now
            node.status = "connected"
            self._stats["heartbeats_received"] += 1

    def check_health(self) -> dict[str, str]:
        result: dict[str, str] = {}
        now = time.time()
        with self._lock:
            for nid, node in self._nodes.items():
                if node.last_heartbeat is None:
                    result[nid] = node.status
                elif now - node.last_heartbeat > self.CONNECTION_TIMEOUT:
                    node.status = "disconnected"
                    result[nid] = "disconnected"
                else:
                    result[nid] = node.status
        return result

    # -- serialization -----------------------------------------------

    @staticmethod
    def _serialize(msg: TransportMessage) -> bytes:
        return json.dumps(asdict(msg), separators=(",", ":")).encode("utf-8")

    @staticmethod
    def _deserialize(data: bytes) -> TransportMessage:
        d: dict[str, Any] = json.loads(data.decode("utf-8"))
        return TransportMessage(**d)

    # -- stats -------------------------------------------------------

    def get_stats(self) -> dict[str, Any]:
        with self._lock:
            return {
                **self._stats,
                "node_count": len(self._nodes),
                "inbox_size": self._inbox.qsize(),
            }
