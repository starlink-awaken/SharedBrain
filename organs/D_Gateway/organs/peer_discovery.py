from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: L3
Summary: "Kademlia-inspired peer discovery — replaces UDP broadcast with subnet-independent DHT bootstrap."
Authority: organs/D-Gateway/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Peer Discovery ≡ Module
# 内涵 ≝ {PeerDiscovery}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, PeerDiscovery)}
# 功能 ⊢ {Bootstrap, Add_Peer, Find_Peers, Evict_Stale}
# =============================================================================
import hashlib
import logging
import time

try:
    from .dht_routing_table import DHTNode, DHTRoutingTable
except ImportError:
    from dht_routing_table import DHTNode, DHTRoutingTable  # type: ignore[no-redef]

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)

__all__ = ["PeerDiscovery"]


def _synthetic_node_id(host: str, port: int) -> str:
    """Derive a stable 160-bit node-id from (host, port) when none is known.

    Uses SHA-1 so the result fits cleanly in the Kademlia 160-bit space.
    """
    raw = f"{host}:{port}".encode()
    return hashlib.sha1(raw).hexdigest()  # 40 hex chars = 160 bits


class PeerDiscovery(BaseMembrane):
    """Kademlia-inspired peer discovery replacing UDP broadcast.

    Lifecycle
    ---------
    1. Instantiate with the local node-id and optional bootstrap addresses.
    2. Call :meth:`bootstrap` once to seed the routing table.
    3. Use :meth:`add_peer` / :meth:`find_peers` during normal operation.
    4. Call :meth:`evict_stale` periodically to prune dead nodes.
    """

    def __init__(
        self,
        local_node_id: str,
        bootstrap_nodes: list[tuple[str, int]] | None = None,
    ) -> None:
        super().__init__()
        self._local_node_id = local_node_id
        self._routing_table = DHTRoutingTable(local_node_id)
        self._bootstrap_nodes: list[tuple[str, int]] = bootstrap_nodes or []

    # ------------------------------------------------------------------
    # Bootstrap
    # ------------------------------------------------------------------

    def bootstrap(self) -> int:
        """Seed the routing table with bootstrap nodes.

        For each ``(host, port)`` in *bootstrap_nodes* a :class:`DHTNode` is
        created using a synthetic node-id derived from the address.  In a
        production implementation this step would perform an actual network
        handshake to learn the remote node's real id.

        Returns the number of nodes successfully added.
        """
        added = 0
        for host, port in self._bootstrap_nodes:
            node_id = _synthetic_node_id(host, port)
            node = DHTNode(node_id=node_id, host=host, port=port)
            self._routing_table.add_node(node)
            added += 1
            _log.debug("bootstrap: added %s:%d (id=%s…)", host, port, node_id[:8])
        return added

    # ------------------------------------------------------------------
    # Peer management
    # ------------------------------------------------------------------

    def add_peer(self, node_id: str, host: str, port: int) -> None:
        """Insert or refresh a peer in the routing table."""
        node = DHTNode(node_id=node_id, host=host, port=port)
        self._routing_table.add_node(node)

    def find_peers(self, target_id: str, count: int = 3) -> list[DHTNode]:
        """Return up to *count* peers closest to *target_id* by XOR distance."""
        return self._routing_table.find_closest(target_id, count)

    # ------------------------------------------------------------------
    # Maintenance
    # ------------------------------------------------------------------

    def evict_stale(self, max_age_seconds: float = 300.0) -> int:
        """Remove nodes not seen within *max_age_seconds*.

        Returns the number of nodes evicted.
        """
        now = time.monotonic()
        stale = [
            nd.node_id
            for nd in self._routing_table.all_nodes()
            if (now - nd.last_seen) > max_age_seconds
        ]
        for node_id in stale:
            self._routing_table.remove_node(node_id)
        if stale:
            _log.debug("evict_stale: removed %d stale node(s)", len(stale))
        return len(stale)

    # ------------------------------------------------------------------
    # Introspection
    # ------------------------------------------------------------------

    def peer_count(self) -> int:
        """Current number of known peers."""
        return self._routing_table.size()

    def to_dict(self) -> dict:
        """Serialize state for debugging / persistence."""
        return {
            "local_node_id": self._local_node_id,
            "bootstrap_nodes": [{"host": h, "port": p} for h, p in self._bootstrap_nodes],
            "routing_table": self._routing_table.to_dict(),
        }
