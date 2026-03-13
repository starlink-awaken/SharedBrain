# ---
# domain: D-Gateway
# layer: organ
# status: active
# ---
from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: L3
Summary: "Peer discovery lifecycle — bootstrap, announce, discover over Kademlia DHT."
Authority: organs/D-Gateway/AGENTS.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# PeerDiscovery ≡ Module
# 内涵 ≝ {PeerDiscovery}
# 外延 ≝ {e | e ∈ D-Gateway.discovery ∧ implements(e, PeerDiscovery)}
# 功能 ⊢ {bootstrap, discover_peers, announce, get_announcements, ping}
# =============================================================================

import logging
import time
import uuid

try:
    from .dht_routing import DHTRoutingTable
except ImportError:
    from dht_routing import DHTRoutingTable  # type: ignore[no-redef]

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

_log = logging.getLogger(__name__)

__all__ = ["PeerDiscovery"]


class PeerDiscovery(BaseMembrane):
    """High-level peer-discovery facade over a Kademlia DHT routing table.

    Lifecycle
    ---------
    1. Instantiate with a *local_node_id* (and optional pre-built
       *routing_table*).
    2. Call :meth:`bootstrap` with a list of seed-peer dicts to seed the
       routing table.
    3. Use :meth:`announce` to publish local services.
    4. Use :meth:`discover_peers` / :meth:`get_announcements` to find
       remote services and peers.
    5. Use :meth:`ping` to test whether a peer is currently reachable.
    """

    def __init__(
        self,
        local_node_id: str,
        routing_table: DHTRoutingTable | None = None,
    ) -> None:
        super().__init__()
        self._local_node_id = local_node_id
        self._routing_table = routing_table or DHTRoutingTable(local_node_id)
        # service_name → list of announcement dicts
        self._announcements: dict[str, list[dict]] = {}

    # ------------------------------------------------------------------
    # Bootstrap
    # ------------------------------------------------------------------

    def bootstrap(self, seed_peers: list[dict]) -> int:
        """Seed the routing table from a list of peer descriptors.

        Each descriptor must contain at least ``peer_id``, ``address``, and
        ``port`` keys.  Unknown keys are silently ignored.

        Returns the number of peers successfully added.
        """
        added = 0
        for peer in seed_peers:
            peer_id = peer.get("peer_id") or peer.get("node_id", "")
            address = peer.get("address") or peer.get("host", "")
            port = int(peer.get("port", 0))
            if not (peer_id and address and port):
                _log.warning("bootstrap: skipping incomplete peer record %r", peer)
                continue
            self._routing_table.add_peer(peer_id, address, port)
            added += 1
        _log.debug("bootstrap: added %d peer(s)", added)
        return added

    # ------------------------------------------------------------------
    # Discovery
    # ------------------------------------------------------------------

    def discover_peers(self, target_id: str) -> list[dict]:
        """Return the known peers closest to *target_id* (up to 3).

        The result list is sorted by ascending XOR distance and each element
        contains ``peer_id``, ``address``, ``port``, ``distance``.
        """
        return self._routing_table.find_closest(target_id, count=3)

    # ------------------------------------------------------------------
    # Announcements
    # ------------------------------------------------------------------

    def announce(self, service_name: str, metadata: dict) -> str:
        """Publish a local service under *service_name*.

        Parameters
        ----------
        service_name:
            Logical name of the service (e.g. ``"memory-sync"``).
        metadata:
            Arbitrary key/value pairs describing the service endpoint.

        Returns
        -------
        str
            A unique ``announcement_id`` that can be used to retract or
            update the announcement later.
        """
        announcement_id = str(uuid.uuid4())
        record = {
            "announcement_id": announcement_id,
            "service_name": service_name,
            "node_id": self._local_node_id,
            "metadata": dict(metadata),
            "timestamp": time.time(),
        }
        self._announcements.setdefault(service_name, []).append(record)
        _log.debug(
            "announce: service=%r id=%s", service_name, announcement_id[:8]
        )
        return announcement_id

    def get_announcements(self, service_name: str) -> list[dict]:
        """Return all announcements registered under *service_name*.

        Returns an empty list if no announcements exist for the given name.
        """
        return list(self._announcements.get(service_name, []))

    # ------------------------------------------------------------------
    # Ping
    # ------------------------------------------------------------------

    def ping(self, peer_id: str) -> bool:
        """Simulated ping — returns ``True`` iff *peer_id* is in the routing table.

        In a real implementation this would perform a network round-trip.
        Here we model reachability as presence in the local routing table.
        """
        all_ids = {p["peer_id"] for p in self._routing_table.get_all_peers()}
        reachable = peer_id in all_ids
        _log.debug("ping %s → %s", peer_id[:8], reachable)
        return reachable

    # ------------------------------------------------------------------
    # Introspection
    # ------------------------------------------------------------------

    def peer_count(self) -> int:
        """Current number of known peers."""
        return self._routing_table.peer_count()

    def to_dict(self) -> dict:
        """Serialize for debugging / persistence."""
        return {
            "local_node_id": self._local_node_id,
            "peers": self._routing_table.get_all_peers(),
            "announcements": dict(self._announcements),
        }
