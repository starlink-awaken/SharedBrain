"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: L3
Summary: "Unit tests for DHTNode, KBucket, DHTRoutingTable and PeerDiscovery (15+ tests)."
Authority: organs/D-Gateway/AGENTS.md
---
"""
from __future__ import annotations

import importlib.util

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test DHT Routing Table ≡ Test
# 内涵 ≝ {TestDHTNode, TestKBucket, TestDHTRoutingTable, TestPeerDiscovery}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestDHTRoutingTable)}
# 功能 ⊢ {Test_XOR, Test_KBucket, Test_RoutingTable, Test_Discovery}
# =============================================================================
import time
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


from organs.D_Gateway.organs.dht_routing_table import DHTNode, DHTRoutingTable, KBucket
from organs.D_Gateway.organs.peer_discovery import PeerDiscovery

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ID_A = "a" * 40   # 160-bit hex all-a
ID_B = "b" * 40
ID_C = "0" * 40   # all zeros
LOCAL_ID = "f" * 40


def _node(node_id: str, host: str = "127.0.0.1", port: int = 4000) -> DHTNode:
    return DHTNode(node_id=node_id, host=host, port=port)


# ===========================================================================
# DHTNode tests
# ===========================================================================


class TestDHTNode:

    def test_xor_distance_same_id_is_zero(self):
        n = _node(ID_A)
        assert n.xor_distance(ID_A) == 0

    def test_xor_distance_is_symmetric(self):
        n1 = _node(ID_A)
        n2 = _node(ID_B)
        assert n1.xor_distance(ID_B) == n2.xor_distance(ID_A)

    def test_xor_distance_nonzero_for_different_ids(self):
        n = _node(ID_A)
        assert n.xor_distance(ID_B) > 0

    def test_touch_updates_last_seen(self):
        n = _node(ID_A)
        before = n.last_seen
        time.sleep(0.01)
        n.touch()
        assert n.last_seen > before

    def test_to_dict_roundtrip(self):
        n = _node(ID_A, port=9999)
        d = n.to_dict()
        n2 = DHTNode.from_dict(d)
        assert n2.node_id == n.node_id
        assert n2.host == n.host
        assert n2.port == n.port


# ===========================================================================
# KBucket tests
# ===========================================================================


class TestKBucket:

    def test_add_single_node(self):
        kb = KBucket()
        assert kb.add(_node(ID_A)) is True
        assert len(kb) == 1

    def test_add_up_to_k_nodes_succeeds(self):
        kb = KBucket()
        for i in range(KBucket.K):
            hex_id = format(i, "040x")
            assert kb.add(_node(hex_id)) is True
        assert len(kb) == KBucket.K

    def test_add_beyond_k_evicts_oldest(self):
        kb = KBucket()
        ids = [format(i, "040x") for i in range(KBucket.K + 1)]
        for hex_id in ids:
            kb.add(_node(hex_id))
        # Total must stay at K.
        assert len(kb) == KBucket.K
        # The very first entry (index 0 = oldest) must have been evicted.
        remaining_ids = {nd.node_id for nd in kb.nodes}
        assert ids[0] not in remaining_ids

    def test_add_duplicate_refreshes_and_moves_to_tail(self):
        kb = KBucket()
        kb.add(_node(ID_A))
        kb.add(_node(ID_B))
        kb.add(_node(ID_A))  # refresh
        assert len(kb) == 2
        assert kb.nodes[-1].node_id == ID_A  # moved to tail

    def test_remove_existing_node(self):
        kb = KBucket()
        kb.add(_node(ID_A))
        assert kb.remove(ID_A) is True
        assert len(kb) == 0

    def test_remove_absent_returns_false(self):
        kb = KBucket()
        assert kb.remove(ID_A) is False

    def test_get_closest_returns_sorted_by_xor(self):
        kb = KBucket()
        # Add three distinct nodes; check order relative to target = ID_C (all zeros)
        kb.add(_node(ID_A))  # distance to 0…0 == int('a'*40, 16)
        kb.add(_node(ID_B))  # distance to 0…0 == int('b'*40, 16)
        kb.add(_node(ID_C))  # distance to 0…0 == 0  → closest
        closest = kb.get_closest(ID_C, 3)
        distances = [nd.xor_distance(ID_C) for nd in closest]
        assert distances == sorted(distances)

    def test_get_closest_respects_n_limit(self):
        kb = KBucket()
        for i in range(10):
            kb.add(_node(format(i, "040x")))
        assert len(kb.get_closest(ID_A, 3)) == 3

    def test_get_closest_returns_all_when_fewer_than_n(self):
        kb = KBucket()
        kb.add(_node(ID_A))
        kb.add(_node(ID_B))
        result = kb.get_closest(ID_C, 5)
        assert len(result) == 2


# ===========================================================================
# DHTRoutingTable tests
# ===========================================================================


class TestDHTRoutingTable:

    def test_add_node_persists(self):
        rt = DHTRoutingTable(LOCAL_ID)
        rt.add_node(_node(ID_A))
        assert rt.size() == 1

    def test_add_local_node_is_ignored(self):
        rt = DHTRoutingTable(LOCAL_ID)
        rt.add_node(_node(LOCAL_ID))
        assert rt.size() == 0

    def test_remove_node(self):
        rt = DHTRoutingTable(LOCAL_ID)
        rt.add_node(_node(ID_A))
        rt.remove_node(ID_A)
        assert rt.size() == 0

    def test_find_closest_returns_correct_count(self):
        rt = DHTRoutingTable(LOCAL_ID)
        for i in range(10):
            rt.add_node(_node(format(i, "040x")))
        result = rt.find_closest(ID_C, 3)
        assert len(result) == 3

    def test_find_closest_returns_all_when_fewer(self):
        rt = DHTRoutingTable(LOCAL_ID)
        rt.add_node(_node(ID_A))
        result = rt.find_closest(ID_C, 5)
        assert len(result) == 1

    def test_size_correct(self):
        rt = DHTRoutingTable(LOCAL_ID)
        assert rt.size() == 0
        rt.add_node(_node(ID_A))
        rt.add_node(_node(ID_B))
        assert rt.size() == 2

    def test_all_nodes_returns_list(self):
        rt = DHTRoutingTable(LOCAL_ID)
        rt.add_node(_node(ID_A))
        nodes = rt.all_nodes()
        assert isinstance(nodes, list)
        assert nodes[0].node_id == ID_A

    def test_to_dict_contains_local_id(self):
        rt = DHTRoutingTable(LOCAL_ID)
        d = rt.to_dict()
        assert d["local_node_id"] == LOCAL_ID


# ===========================================================================
# PeerDiscovery tests
# ===========================================================================


class TestPeerDiscovery:

    def test_bootstrap_adds_nodes(self):
        pd = PeerDiscovery(LOCAL_ID, bootstrap_nodes=[("10.0.0.1", 4001), ("10.0.0.2", 4002)])
        count = pd.bootstrap()
        assert count == 2
        assert pd.peer_count() == 2

    def test_bootstrap_empty_list(self):
        pd = PeerDiscovery(LOCAL_ID)
        assert pd.bootstrap() == 0
        assert pd.peer_count() == 0

    def test_add_peer_increments_count(self):
        pd = PeerDiscovery(LOCAL_ID)
        pd.add_peer(ID_A, "192.168.1.1", 5000)
        assert pd.peer_count() == 1

    def test_find_peers_returns_lte_count(self):
        pd = PeerDiscovery(LOCAL_ID)
        for i in range(5):
            pd.add_peer(format(i, "040x"), "127.0.0.1", 5000 + i)
        result = pd.find_peers(ID_C, count=3)
        assert len(result) <= 3

    def test_find_peers_returns_dht_nodes(self):
        pd = PeerDiscovery(LOCAL_ID)
        pd.add_peer(ID_A, "127.0.0.1", 5000)
        result = pd.find_peers(ID_A, count=1)
        assert len(result) == 1
        assert isinstance(result[0], DHTNode)

    def test_evict_stale_removes_old_nodes(self):
        pd = PeerDiscovery(LOCAL_ID)
        # Manually insert a node with an ancient last_seen
        old_node = DHTNode(node_id=ID_A, host="10.0.0.9", port=9, last_seen=0.0)
        pd._routing_table.add_node(old_node)
        # Add a fresh node
        pd.add_peer(ID_B, "10.0.0.10", 10)
        assert pd.peer_count() == 2
        evicted = pd.evict_stale(max_age_seconds=1.0)
        assert evicted == 1
        assert pd.peer_count() == 1

    def test_evict_stale_returns_zero_when_all_fresh(self):
        pd = PeerDiscovery(LOCAL_ID)
        pd.add_peer(ID_A, "127.0.0.1", 5000)
        evicted = pd.evict_stale(max_age_seconds=300.0)
        assert evicted == 0

    def test_peer_count_matches_adds(self):
        pd = PeerDiscovery(LOCAL_ID)
        for i in range(7):
            pd.add_peer(format(i, "040x"), "127.0.0.1", 6000 + i)
        assert pd.peer_count() == 7

    def test_to_dict_structure(self):
        pd = PeerDiscovery(LOCAL_ID, bootstrap_nodes=[("h", 1)])
        d = pd.to_dict()
        assert "local_node_id" in d
        assert "bootstrap_nodes" in d
        assert "routing_table" in d
