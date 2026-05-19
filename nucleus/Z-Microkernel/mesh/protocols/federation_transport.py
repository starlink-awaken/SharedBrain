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
# Federation Transport ≡ Module
# 内涵 ≝ {Federation, Transport}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, FederationTransport)}
# 功能 ⊢ {Federation_Transport, Init_Federation, Validate_Transport}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: mesh
# status: active
# ---

import json
import logging
import threading
import time
import uuid
from collections import deque
from dataclasses import asdict, dataclass, field
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class TransportMessage:
    message_id: str
    sender: str
    receiver: str
    msg_type: str  # "request", "response", "heartbeat", "broadcast"
    payload: dict[str, Any]
    timestamp: float = field(default_factory=time.time)
    ttl: int = 30  # seconds


@dataclass
class NodeEndpoint:
    node_id: str
    host: str
    port: int
    status: str = "unknown"  # unknown, connected, disconnected, failed
    last_heartbeat: float | None = None
    latency_ms: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class FederationTransport:
    """Node-to-node communication layer for federation.

    Provides:
    1. Node registration and discovery
    2. Message sending/receiving (point-to-point and broadcast)
    3. Heartbeat monitoring
    4. Message serialization (JSON)
    5. Connection health tracking
    6. Message queue with TTL expiry
    """

    HEARTBEAT_INTERVAL = 5.0
    CONNECTION_TIMEOUT = 10.0
    MAX_QUEUE_SIZE = 1000

    def __init__(
        self,
        node_id: str,
        host: str = "localhost",
        port: int = 0,
        config: dict[str, Any] | None = None,
    ) -> None:
        self.node_id = node_id
        self.host = host
        self.port = port
        self.config = config or {}

        self._lock = threading.Lock()
        self._nodes: dict[str, NodeEndpoint] = {}
        # Per-node outbox queues (simulated delivery)
        self._outbox: dict[str, deque[TransportMessage]] = {}
        # Inbox for this node
        self._inbox: deque[TransportMessage] = deque()

        self._stats: dict[str, int] = {
            "messages_sent": 0,
            "messages_received": 0,
            "messages_dropped": 0,
            "heartbeats_sent": 0,
            "heartbeats_received": 0,
            "messages_expired": 0,
        }

    # ------------------------------------------------------------------
    # Node management
    # ------------------------------------------------------------------

    def register_node(self, endpoint: NodeEndpoint) -> bool:
        with self._lock:
            if endpoint.node_id == self.node_id:
                logger.warning("Cannot register self as remote node")
                return False
            if endpoint.node_id in self._nodes:
                logger.info("Node %s already registered, updating", endpoint.node_id)
            self._nodes[endpoint.node_id] = endpoint
            if endpoint.node_id not in self._outbox:
                self._outbox[endpoint.node_id] = deque()
            endpoint.status = "connected"
            logger.info(
                "Registered node %s at %s:%d", endpoint.node_id, endpoint.host, endpoint.port
            )
            return True

    def unregister_node(self, node_id: str) -> bool:
        with self._lock:
            if node_id not in self._nodes:
                return False
            del self._nodes[node_id]
            self._outbox.pop(node_id, None)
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

    # ------------------------------------------------------------------
    # Messaging
    # ------------------------------------------------------------------

    def send(
        self, receiver: str, msg_type: str, payload: dict[str, Any]
    ) -> TransportMessage:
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
                return msg
            queue = self._outbox.setdefault(receiver, deque())
            if len(queue) >= self.MAX_QUEUE_SIZE:
                self._stats["messages_dropped"] += 1
                logger.warning("Queue full for %s, dropping message", receiver)
                return msg
            queue.append(msg)
            self._stats["messages_sent"] += 1
        logger.debug("Sent %s to %s (id=%s)", msg_type, receiver, msg.message_id)
        return msg

    def broadcast(
        self, msg_type: str, payload: dict[str, Any]
    ) -> list[TransportMessage]:
        messages: list[TransportMessage] = []
        with self._lock:
            node_ids = list(self._nodes.keys())
        for nid in node_ids:
            messages.append(self.send(nid, msg_type, payload))
        return messages

    def receive(self, timeout: float | None = None) -> TransportMessage | None:
        deadline = time.time() + timeout if timeout else None
        while True:
            with self._lock:
                if self._inbox:
                    msg = self._inbox.popleft()
                    self._stats["messages_received"] += 1
                    return msg
            if deadline is None:
                return None
            if time.time() >= deadline:
                return None
            time.sleep(0.01)

    def peek(self) -> int:
        with self._lock:
            return len(self._inbox)

    def deliver_to(self, target_transport: FederationTransport) -> int:
        """Simulate network delivery: move outbox messages destined to target into its inbox.

        Returns the number of messages delivered.
        """
        target_id = target_transport.node_id
        delivered = 0
        with self._lock:
            queue = self._outbox.get(target_id)
            if not queue:
                return 0
            messages = list(queue)
            queue.clear()
        for msg in messages:
            with target_transport._lock:
                target_transport._inbox.append(msg)
            delivered += 1
        return delivered

    # ------------------------------------------------------------------
    # Heartbeat
    # ------------------------------------------------------------------

    def send_heartbeat(self, target: str) -> bool:
        with self._lock:
            node = self._nodes.get(target)
            if node is None:
                return False
        payload = {"node_id": self.node_id, "timestamp": time.time()}
        self.send(target, "heartbeat", payload)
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

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def serialize(self, msg: TransportMessage) -> bytes:
        return json.dumps(asdict(msg), separators=(",", ":")).encode("utf-8")

    def deserialize(self, data: bytes) -> TransportMessage:
        d: dict[str, Any] = json.loads(data.decode("utf-8"))
        return TransportMessage(**d)

    # ------------------------------------------------------------------
    # Queue management
    # ------------------------------------------------------------------

    def expire_messages(self) -> int:
        now = time.time()
        expired = 0
        with self._lock:
            for queue in self._outbox.values():
                before = len(queue)
                remaining = deque(m for m in queue if now - m.timestamp < m.ttl)
                expired += before - len(remaining)
                queue.clear()
                queue.extend(remaining)
            # Also expire inbox
            before = len(self._inbox)
            remaining = deque(m for m in self._inbox if now - m.timestamp < m.ttl)
            expired += before - len(remaining)
            self._inbox.clear()
            self._inbox.extend(remaining)
            self._stats["messages_expired"] += expired
        return expired

    # ------------------------------------------------------------------
    # Stats
    # ------------------------------------------------------------------

    def get_stats(self) -> dict[str, Any]:
        with self._lock:
            return {
                **self._stats,
                "node_count": len(self._nodes),
                "inbox_size": len(self._inbox),
                "outbox_sizes": {nid: len(q) for nid, q in self._outbox.items()},
            }
