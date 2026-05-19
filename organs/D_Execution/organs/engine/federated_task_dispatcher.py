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
# Federated Task Dispatcher ≡ Module
# 内涵 ≝ {Federated, Task, Dispatcher}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, FederatedTaskDispatcher)}
# 功能 ⊢ {Federated_Task, Task_Dispatcher, Dispatcher_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import importlib
import logging
import threading
import time
from typing import TYPE_CHECKING

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from nucleus.Z_Microkernel.mesh.protocols.federation_transport import (
        FederationTransport,
        NodeEndpoint,
        TransportMessage,
    )
    from organs.D_Execution.organs.engine.swarm_dispatcher import (
        SwarmDispatcher,
        SwarmNode,
        SwarmTask,
        SwarmTaskStatus,
    )
else:
    _sd = importlib.import_module("organs.D_Execution.organs.engine.swarm_dispatcher")
    SwarmDispatcher = _sd.SwarmDispatcher
    SwarmTask = _sd.SwarmTask
    SwarmNode = _sd.SwarmNode
    SwarmTaskStatus = _sd.SwarmTaskStatus

    _ft = importlib.import_module("nucleus.Z_Microkernel.mesh.protocols.federation_transport")
    NodeEndpoint = _ft.NodeEndpoint
    TransportMessage = _ft.TransportMessage
    FederationTransport = _ft.FederationTransport


class FederatedTaskDispatcher:
    """Extends local task dispatch with cross-node federation capability.

    Queries remote nodes for capabilities via ``TcpFederationTransport``,
    compares with local availability, and dispatches to the best node
    (local or remote) based on load and latency.
    """

    LOCAL_LOAD_THRESHOLD = 0.8  # fraction of max_load

    def __init__(
        self,
        local_dispatcher: SwarmDispatcher,
        federation_transport: FederationTransport,
        node_id: str,
    ) -> None:
        self._local = local_dispatcher
        self._transport = federation_transport
        self._node_id = node_id
        self._remote_capabilities: dict[str, list[str]] = {}
        self._remote_load: dict[str, float] = {}
        self._lock = threading.Lock()
        self._dispatched_remote: int = 0
        self._dispatched_local: int = 0
        self._remote_results: dict[str, dict[str, object]] = {}

    # ------------------------------------------------------------------
    # Peer discovery
    # ------------------------------------------------------------------

    def discover_and_register_peers(self, bootstrap_nodes: list[tuple[str, int]]) -> list[str]:
        """Probe bootstrap nodes via TCP, exchange capability manifests.

        Returns list of discovered peer node_ids.
        """
        discovered: list[str] = []
        for host, port in bootstrap_nodes:
            peer_id = f"node-{host}:{port}"
            endpoint = NodeEndpoint(node_id=peer_id, host=host, port=port)
            if not self._transport.register_node(endpoint):
                continue

            msg = self._transport.send(
                receiver=peer_id,
                msg_type="capability_query",
                payload={"requester": self._node_id},
            )
            if msg is None:
                logger.warning("Failed to query capabilities from %s:%d", host, port)
                continue

            # Try to receive capability response (short timeout)
            response = self._transport.receive(timeout=2.0)
            if response and response.msg_type == "capability_response":
                caps_payload = response.payload.get("capabilities", [])
                caps = [str(cap) for cap in caps_payload] if isinstance(caps_payload, list) else []
                load = float(response.payload.get("load", 0.0))
                remote_id = response.sender
                with self._lock:
                    self._remote_capabilities[remote_id] = caps
                    self._remote_load[remote_id] = load
                discovered.append(remote_id)
                logger.info("Discovered peer %s with capabilities %s", remote_id, caps)
            else:
                # Register with the generated id even without capability info
                with self._lock:
                    self._remote_capabilities[peer_id] = []
                    self._remote_load[peer_id] = 0.0
                discovered.append(peer_id)
                logger.info("Registered peer %s (no capability info)", peer_id)

        return discovered

    # ------------------------------------------------------------------
    # Node selection
    # ------------------------------------------------------------------

    def find_best_node(self, task: SwarmTask) -> tuple[str, bool]:
        """Find best node (local or remote) for a task.

        Returns ``(node_id, is_remote)``.
        """
        # 1. Try local dispatcher first
        local_node = self._local.find_best_node(task)
        local_overloaded = self._is_local_overloaded()

        if local_node and not local_overloaded:
            return local_node, False

        # 2. Check remote nodes
        best_remote = self._select_best_remote(task)
        if best_remote is not None:
            return best_remote, True

        # 3. Fall back to local even if overloaded
        if local_node:
            return local_node, False

        # 4. Last resort: self
        return self._node_id, False

    def _is_local_overloaded(self) -> bool:
        """Check whether the local node exceeds the load threshold."""
        with self._local._lock:
            node = self._local._nodes.get(self._node_id)
            if node is None:
                return False
            if node.max_load == 0:
                return True
            load_ratio = node.load / node.max_load
            return bool(load_ratio >= self.LOCAL_LOAD_THRESHOLD)

    def _select_best_remote(self, task: SwarmTask) -> str | None:
        """Pick the remote node with the best fit for *task*."""
        required = set(task.required_capabilities) if task.required_capabilities else set()

        with self._lock:
            candidates: list[tuple[str, float]] = []
            for nid, caps in self._remote_capabilities.items():
                if required and not required.issubset(set(caps)):
                    continue
                load = self._remote_load.get(nid, 0.0)
                # Factor in latency from the transport endpoint
                endpoint = self._transport.get_node(nid)
                latency = (endpoint.latency_ms or 0.0) if endpoint else 0.0
                score = load + latency / 1000.0  # normalize ms → s
                candidates.append((nid, score))

        if not candidates:
            return None
        candidates.sort(key=lambda c: c[1])
        return candidates[0][0]

    # ------------------------------------------------------------------
    # Dispatch
    # ------------------------------------------------------------------

    def dispatch(self, task: SwarmTask) -> dict[str, object]:
        """Dispatch task to best available node (local or remote)."""
        # Ensure the task is registered locally
        self._local.submit_task(task)
        node_id, is_remote = self.find_best_node(task)
        if is_remote:
            return self._dispatch_remote(node_id, task)
        return self._dispatch_local(node_id, task)

    def _dispatch_remote(self, node_id: str, task: SwarmTask) -> dict[str, object]:
        """Send task to remote node via federation transport."""
        msg = self._transport.send(
            receiver=node_id,
            msg_type="task_dispatch",
            payload={
                "task_id": task.task_id,
                "task_type": getattr(task, "task_type", "generic"),
                "required_capabilities": task.required_capabilities or [],
                "priority": task.priority,
                "estimated_eu": task.estimated_eu,
                "payload": task.result if isinstance(task.result, dict) else {},
                "command": task.command,
            },
        )
        self._dispatched_remote += 1
        return {
            "status": "dispatched",
            "node_id": node_id,
            "is_remote": True,
            "message_id": msg.message_id if msg else None,
        }

    def _dispatch_local(self, node_id: str, task: SwarmTask) -> dict[str, object]:
        """Dispatch task to local SwarmDispatcher."""
        success = self._local.claim_task(task.task_id, node_id)
        self._dispatched_local += 1
        return {
            "status": "dispatched" if success else "failed",
            "node_id": node_id,
            "is_remote": False,
        }

    # ------------------------------------------------------------------
    # Remote result handling
    # ------------------------------------------------------------------

    def handle_remote_result(self, msg: TransportMessage) -> dict[str, object]:
        """Process task result received from a remote node."""
        payload = msg.payload
        task_id = payload.get("task_id", "")
        status = payload.get("status", "completed")
        result = payload.get("result", {})

        with self._lock:
            self._remote_results[task_id] = {
                "node_id": msg.sender,
                "status": status,
                "result": result,
                "received_at": time.time(),
            }

        # Update local task record if it exists
        if status == "completed":
            self._local.complete_task(task_id, result)
        elif status == "failed":
            self._local.fail_task(task_id, result.get("error", "remote failure"))

        return {
            "task_id": task_id,
            "status": status,
            "node_id": msg.sender,
        }

    # ------------------------------------------------------------------
    # Remote capability management
    # ------------------------------------------------------------------

    def update_remote_load(self, node_id: str, load: float) -> None:
        """Update cached load factor for a remote node."""
        with self._lock:
            self._remote_load[node_id] = load

    def update_remote_capabilities(self, node_id: str, capabilities: list[str]) -> None:
        """Update cached capabilities for a remote node."""
        with self._lock:
            self._remote_capabilities[node_id] = capabilities

    # ------------------------------------------------------------------
    # Stats
    # ------------------------------------------------------------------

    def get_federation_stats(self) -> dict[str, object]:
        """Return stats about federation dispatch."""
        with self._lock:
            remote_nodes = len(self._remote_capabilities)
            remote_results = len(self._remote_results)
        return {
            "node_id": self._node_id,
            "dispatched_local": self._dispatched_local,
            "dispatched_remote": self._dispatched_remote,
            "remote_nodes": remote_nodes,
            "remote_results_received": remote_results,
        }
