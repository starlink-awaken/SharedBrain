# ---
# domain: D-Gateway
# layer: test
# status: active
# ---
from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: L3
Summary: "Unit tests for discovery.DHTRoutingTable and discovery.PeerDiscovery (13+ tests)."
Authority: organs/D-Gateway/AGENTS.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test DHT Routing (discovery) ≡ Test
# 内涵 ≝ {TestDHTRoutingTable, TestPeerDiscovery}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, discovery)}
# 功能 ⊢ {routing, xor_distance, peer_count, announcements, ping}
# =============================================================================
import importlib.util
from importlib import import_module
from pathlib import Path

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()


from organs.D_Gateway.organs.discovery.dht_routing import DHTRoutingTable, xor_distance
from organs.D_Gateway.organs.discovery.peer_discovery import PeerDiscovery

# ===========================================================================
# Helpers
# ===========================================================================

def _make_table(node_id: str = "local-node", k: int = 20) -> DHTRoutingTable:
    return DHTRoutingTable(node_id=node_id, k=k)


def _fill_table(table: DHTRoutingTable, n: int) -> list[str]:
    """Add *n* peers to *table* and return their peer_ids."""
    ids = []
    for i in range(n):
        pid = f"peer-{i:04d}"
        table.add_peer(pid, f"10.0.0.{i % 254 + 1}", 4000 + i)
        ids.append(pid)
    return ids


# ===========================================================================
# DHTRoutingTable tests
# ===========================================================================

class TestDHTRoutingTable:

    def test_initialises_empty(self):
        """A new routing table contains no peers."""
        rt = _make_table()
        assert rt.peer_count() == 0
        assert rt.get_all_peers() == []

    def test_add_peer_stores_correctly(self):
        """add_peer stores address and port for later retrieval."""
        rt = _make_table()
        rt.add_peer("alice", "192.168.1.10", 9000)
        peers = rt.get_all_peers()
        assert len(peers) == 1
        p = peers[0]
        assert p["peer_id"] == "alice"
        assert p["address"] == "192.168.1.10"
        assert p["port"] == 9000

    def test_add_peer_does_not_add_self(self):
        """The local node_id is never stored in the table."""
        rt = _make_table(node_id="me")
        rt.add_peer("me", "127.0.0.1", 1234)
        assert rt.peer_count() == 0

    def test_peer_count_increments_on_add(self):
        """peer_count increases by one for each unique peer added."""
        rt = _make_table()
        assert rt.peer_count() == 0
        rt.add_peer("p1", "1.1.1.1", 100)
        assert rt.peer_count() == 1
        rt.add_peer("p2", "2.2.2.2", 200)
        assert rt.peer_count() == 2

    def test_peer_count_decrements_on_remove(self):
        """peer_count decreases after a successful remove_peer."""
        rt = _make_table()
        rt.add_peer("p1", "1.1.1.1", 100)
        rt.add_peer("p2", "2.2.2.2", 200)
        assert rt.peer_count() == 2
        rt.remove_peer("p1")
        assert rt.peer_count() == 1

    def test_remove_peer_returns_true_for_known(self):
        """remove_peer returns True when the peer exists."""
        rt = _make_table()
        rt.add_peer("alpha", "10.0.0.1", 5000)
        assert rt.remove_peer("alpha") is True

    def test_remove_peer_returns_false_for_unknown(self):
        """remove_peer returns False for a peer that was never added."""
        rt = _make_table()
        assert rt.remove_peer("nobody") is False

    def test_get_all_peers_returns_all_added(self):
        """get_all_peers returns every peer that was added."""
        rt = _make_table()
        ids = _fill_table(rt, 5)
        returned = {p["peer_id"] for p in rt.get_all_peers()}
        assert returned == set(ids)

    def test_find_closest_returns_at_most_count(self):
        """find_closest never returns more peers than requested."""
        rt = _make_table()
        _fill_table(rt, 10)
        result = rt.find_closest("some-target", count=3)
        assert len(result) <= 3

    def test_find_closest_sorted_by_distance(self):
        """find_closest results are sorted ascending by XOR distance."""
        rt = _make_table()
        _fill_table(rt, 8)
        result = rt.find_closest("query-node", count=5)
        distances = [r["distance"] for r in result]
        assert distances == sorted(distances)

    def test_find_closest_result_has_required_keys(self):
        """Each dict in find_closest contains peer_id, address, port, distance."""
        rt = _make_table()
        rt.add_peer("beta", "10.0.0.2", 7000)
        result = rt.find_closest("beta", count=1)
        assert len(result) == 1
        for key in ("peer_id", "address", "port", "distance"):
            assert key in result[0], f"missing key: {key}"

    def test_xor_distance_symmetric(self):
        """xor_distance(a, b) == xor_distance(b, a) for any a, b."""
        assert xor_distance("node-alpha", "node-beta") == xor_distance("node-beta", "node-alpha")

    def test_xor_distance_self_is_zero(self):
        """xor_distance(a, a) == 0 for any a."""
        assert xor_distance("same-node", "same-node") == 0

    def test_xor_distance_distinct_nodes_nonzero(self):
        """xor_distance of two different IDs is > 0."""
        assert xor_distance("node-a", "node-b") > 0


# ===========================================================================
# PeerDiscovery tests
# ===========================================================================

class TestPeerDiscovery:

    def _make_pd(self, node_id: str = "local") -> PeerDiscovery:
        return PeerDiscovery(local_node_id=node_id)

    def _seed_peers(self, n: int = 3) -> list[dict]:
        return [
            {"peer_id": f"seed-{i}", "address": f"10.1.0.{i}", "port": 6000 + i}
            for i in range(n)
        ]

    def test_bootstrap_adds_peers(self):
        """bootstrap returns the count of peers actually added."""
        pd = self._make_pd()
        count = pd.bootstrap(self._seed_peers(3))
        assert count == 3

    def test_bootstrap_empty_list(self):
        """bootstrap with an empty list returns 0."""
        pd = self._make_pd()
        assert pd.bootstrap([]) == 0

    def test_discover_peers_returns_list(self):
        """discover_peers always returns a list (possibly empty)."""
        pd = self._make_pd()
        pd.bootstrap(self._seed_peers(3))
        result = pd.discover_peers("some-target")
        assert isinstance(result, list)

    def test_discover_peers_returns_at_most_3(self):
        """discover_peers returns at most 3 peers by default."""
        pd = self._make_pd()
        pd.bootstrap(self._seed_peers(10))
        result = pd.discover_peers("target-id")
        assert len(result) <= 3

    def test_announce_returns_announcement_id(self):
        """announce returns a non-empty string announcement_id."""
        pd = self._make_pd()
        aid = pd.announce("my-service", {"host": "localhost"})
        assert isinstance(aid, str) and len(aid) > 0

    def test_announce_get_announcements_round_trip(self):
        """An announcement stored via announce is retrievable via get_announcements."""
        pd = self._make_pd()
        aid = pd.announce("storage", {"version": "2"})
        results = pd.get_announcements("storage")
        assert len(results) == 1
        assert results[0]["announcement_id"] == aid
        assert results[0]["service_name"] == "storage"

    def test_get_announcements_empty_for_unknown_service(self):
        """get_announcements returns [] for a service with no announcements."""
        pd = self._make_pd()
        assert pd.get_announcements("nonexistent") == []

    def test_multiple_announces_accumulate(self):
        """Multiple announce calls accumulate under the same service name."""
        pd = self._make_pd()
        pd.announce("svc", {"v": "1"})
        pd.announce("svc", {"v": "2"})
        assert len(pd.get_announcements("svc")) == 2

    def test_ping_returns_true_for_known_peer(self, monkeypatch):
        """ping_sync falls back to routing-table reachability when no live P2P instance exists."""
        monkeypatch.setattr("organs.D_Gateway.organs.p2p_discovery.get_p2p", lambda: None)
        pd = self._make_pd()
        pd.bootstrap([{"peer_id": "known-peer", "address": "1.2.3.4", "port": 9999}])
        assert pd.ping_sync("known-peer") is True

    def test_ping_returns_false_for_unknown_peer(self):
        """ping_sync returns False for a peer that was never added."""
        pd = self._make_pd()
        assert pd.ping_sync("ghost-peer") is False
