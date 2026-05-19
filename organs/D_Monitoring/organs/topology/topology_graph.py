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
# Topology Graph ≡ Module
# 内涵 ≝ {Topology, Graph}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TopologyGraph)}
# 功能 ⊢ {Topology_Graph, Init_Topology, Validate_Graph}
# =============================================================================

# ---
# Type: Organ
# Layer: L4
# Domain: D-Monitoring
# Status: ACTIVE
# Updated: 2025-07-17
# Authority: 5
# Keywords: [topology, graph, neuro-viz, neural, visualization, pulse, energy]
# ---
"""TopologyGraph — models neural-network topology for B-OS neuro-viz.

Maintains a live, thread-safe graph of nodes (organs, workers, peers,
gateways) and edges (data-flow, control, federation, healing) with
real-time pulse tracking and energy-unit (EU) flow accounting.
"""


import threading
import time
import uuid
from collections import deque
from dataclasses import asdict, dataclass, field
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub when running outside full B-OS stack."""

        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------


@dataclass
class TopologyNode:
    """A single node in the B-OS neural topology."""

    id: str
    node_type: str  # "organ" | "worker" | "peer" | "gateway"
    status: str  # "active" | "idle" | "error"
    metadata: dict[str, Any] = field(default_factory=dict)
    last_seen: float = field(default_factory=time.time)
    eu_balance: float = 0.0


@dataclass
class TopologyEdge:
    """Directed edge between two topology nodes."""

    source_id: str
    target_id: str
    edge_type: str  # "data_flow" | "control" | "federation" | "healing"
    weight: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)
    last_active: float = field(default_factory=time.time)


@dataclass
class PulseEvent:
    """A single data-flow pulse traversing the topology."""

    event_id: str
    source_node: str
    target_node: str
    event_type: str
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    eu_cost: float = 0.0


@dataclass
class TopologySnapshot:
    """Immutable point-in-time view of the full topology."""

    nodes: list[TopologyNode]
    edges: list[TopologyEdge]
    timestamp: float
    total_eu_flow: float = 0.0
    active_connections: int = 0


# ---------------------------------------------------------------------------
# TopologyGraph
# ---------------------------------------------------------------------------

_IDLE_THRESHOLD_S = 120.0
_ERROR_THRESHOLD_S = 300.0
_WEIGHT_WINDOW_S = 60.0


class TopologyGraph(BaseMembrane):
    """Thread-safe, live topology graph for neuro-viz dashboards.

    Nodes are indexed by *id*; edges by *(source_id, target_id)* tuple.
    Pulse history is bounded by *max_history* via a ``collections.deque``.
    """

    def __init__(self, max_history: int = 1000) -> None:
        super().__init__(
            metadata_path="organs/D-Monitoring/organs/topology_graph.py",
        )
        self._lock = threading.Lock()
        self._nodes: dict[str, TopologyNode] = {}
        self._edges: dict[tuple[str, str], TopologyEdge] = {}
        self._pulse_history: deque[PulseEvent] = deque(maxlen=max_history)
        self._total_eu_flow: float = 0.0

    # -- Node operations ----------------------------------------------------

    def register_node(self, node: TopologyNode) -> None:
        """Add a new node or update an existing one in-place."""
        with self._lock:
            self._nodes[node.id] = node

    def remove_node(self, node_id: str) -> None:
        """Remove *node_id* and every edge touching it."""
        with self._lock:
            self._nodes.pop(node_id, None)
            stale_keys = [k for k in self._edges if k[0] == node_id or k[1] == node_id]
            for k in stale_keys:
                del self._edges[k]

    # -- Edge operations ----------------------------------------------------

    def add_edge(self, edge: TopologyEdge) -> None:
        """Insert or replace an edge identified by *(source, target)*."""
        key = (edge.source_id, edge.target_id)
        with self._lock:
            self._edges[key] = edge

    def remove_edge(self, source_id: str, target_id: str) -> None:
        """Remove a single directed edge.  No-op if it doesn't exist."""
        with self._lock:
            self._edges.pop((source_id, target_id), None)

    # -- Pulse recording ----------------------------------------------------

    def record_pulse(self, pulse: PulseEvent) -> None:
        """Record a data-flow event and update edge weights + node status."""
        now = time.time()
        with self._lock:
            self._pulse_history.append(pulse)
            self._total_eu_flow += pulse.eu_cost

            # Update / create edge
            key = (pulse.source_node, pulse.target_node)
            edge = self._edges.get(key)
            if edge is None:
                edge = TopologyEdge(
                    source_id=pulse.source_node,
                    target_id=pulse.target_node,
                    edge_type="data_flow",
                    weight=0.0,
                )
                self._edges[key] = edge

            # Recompute weight = count of pulses in the last WEIGHT_WINDOW_S
            cutoff = now - _WEIGHT_WINDOW_S
            weight = sum(
                1.0
                for p in self._pulse_history
                if p.source_node == pulse.source_node
                and p.target_node == pulse.target_node
                and p.timestamp >= cutoff
            )
            edge.weight = weight
            edge.last_active = now

            # Touch source & target last_seen
            if pulse.source_node in self._nodes:
                self._nodes[pulse.source_node].last_seen = now
            if pulse.target_node in self._nodes:
                self._nodes[pulse.target_node].last_seen = now

    # -- Queries ------------------------------------------------------------

    def get_snapshot(self) -> TopologySnapshot:
        """Return an immutable snapshot of the current topology state."""
        now = time.time()
        with self._lock:
            # Auto-degrade node statuses based on last_seen
            for node in self._nodes.values():
                age = now - node.last_seen
                if age >= _ERROR_THRESHOLD_S:
                    node.status = "error"
                elif age >= _IDLE_THRESHOLD_S:
                    node.status = "idle"

            return TopologySnapshot(
                nodes=list(self._nodes.values()),
                edges=list(self._edges.values()),
                timestamp=now,
                total_eu_flow=self._total_eu_flow,
                active_connections=len(self._edges),
            )

    def get_node_neighbors(self, node_id: str) -> list[TopologyNode]:
        """Return all nodes adjacent to *node_id* (either direction)."""
        with self._lock:
            neighbor_ids: set[str] = set()
            for src, tgt in self._edges:
                if src == node_id:
                    neighbor_ids.add(tgt)
                elif tgt == node_id:
                    neighbor_ids.add(src)
            return [self._nodes[nid] for nid in neighbor_ids if nid in self._nodes]

    def get_hot_paths(self, top_n: int = 5) -> list[TopologyEdge]:
        """Return the *top_n* edges with highest weight (descending)."""
        with self._lock:
            edges = sorted(
                self._edges.values(),
                key=lambda e: e.weight,
                reverse=True,
            )
            return edges[:top_n]

    def get_energy_flow(self) -> dict[str, float]:
        """Return net EU flow per node (negative = outbound, positive = inbound)."""
        with self._lock:
            flow: dict[str, float] = {}
            for pulse in self._pulse_history:
                flow[pulse.source_node] = flow.get(pulse.source_node, 0.0) - pulse.eu_cost
                flow[pulse.target_node] = flow.get(pulse.target_node, 0.0) + pulse.eu_cost
            return flow

    # -- Maintenance --------------------------------------------------------

    def prune_stale_nodes(self, max_age_seconds: float = 300.0) -> int:
        """Remove nodes not seen for longer than *max_age_seconds*.

        Returns the number of pruned nodes.
        """
        cutoff = time.time() - max_age_seconds
        with self._lock:
            stale_ids = [nid for nid, node in self._nodes.items() if node.last_seen < cutoff]
            for nid in stale_ids:
                del self._nodes[nid]
                edge_keys = [k for k in self._edges if k[0] == nid or k[1] == nid]
                for k in edge_keys:
                    del self._edges[k]
            return len(stale_ids)

    # -- Serialization ------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable dict of the current topology."""
        snap = self.get_snapshot()
        return {
            "nodes": [asdict(n) for n in snap.nodes],
            "edges": [asdict(e) for e in snap.edges],
            "timestamp": snap.timestamp,
            "total_eu_flow": snap.total_eu_flow,
            "active_connections": snap.active_connections,
        }

    # -- BOS-URI call interface ---------------------------------------------

    def call(self, action: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Unified BOS-URI action dispatcher."""
        params = params or {}
        if action == "snapshot":
            action = "get_snapshot"
        handler = getattr(self, f"_handle_{action}", None)
        if handler is not None:
            return handler(params)
        return {"error": f"unknown action: {action}"}

    def _handle_get_snapshot(self, params: dict[str, Any]) -> dict[str, Any]:
        return self.to_dict()

    def _handle_get_hot_paths(self, params: dict[str, Any]) -> dict[str, Any]:
        top_n = int(params.get("top_n", 5))
        paths = self.get_hot_paths(top_n=top_n)
        return {"hot_paths": [asdict(e) for e in paths]}

    def _handle_get_energy_flow(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"energy_flow": self.get_energy_flow()}


# ---------------------------------------------------------------------------
# PulseEventBridge — converts EventBus events to topology pulses
# ---------------------------------------------------------------------------

_EVENT_TYPE_MAP: dict[str, str] = {
    "worker_": "data_flow",
    "consensus_": "control",
    "federation_": "federation",
    "heal_": "healing",
}


class PulseEventBridge:
    """Bridges :class:`EventBus` events into :class:`TopologyGraph` pulses.

    Instantiate with a reference to the topology, then pass each
    ``BOSEvent``-like dict to :meth:`on_event`.
    """

    def __init__(self, topology: TopologyGraph) -> None:
        self._topology = topology

    # ------------------------------------------------------------------

    def on_event(self, event: dict[str, Any]) -> None:
        """Convert a raw event dict to a :class:`PulseEvent` and record it."""
        event_type: str = event.get("event_type", "")
        source: str = event.get("source", "unknown")
        payload: dict[str, Any] = event.get("payload", {})
        target: str = payload.get("target", source)
        timestamp: float = event.get("timestamp", time.time())
        eu_cost: float = float(payload.get("eu_cost", 0.0))
        event_id: str = event.get("event_id", uuid.uuid4().hex[:8])

        edge_type = self._classify_edge(event_type)

        pulse = PulseEvent(
            event_id=event_id,
            source_node=source,
            target_node=target,
            event_type=event_type,
            payload=payload,
            timestamp=timestamp,
            eu_cost=eu_cost,
        )
        self._topology.record_pulse(pulse)

        # Patch the auto-created edge to the correct type
        key = (source, target)
        with self._topology._lock:
            edge = self._topology._edges.get(key)
            if edge is not None:
                edge.edge_type = edge_type

    @staticmethod
    def _classify_edge(event_type: str) -> str:
        """Map event_type prefix to an edge type."""
        for prefix, etype in _EVENT_TYPE_MAP.items():
            if event_type.startswith(prefix):
                return etype
        return "data_flow"
