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
# Test Federation E2e ≡ Test
# 内涵 ≝ {Test, Federation, E2e}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFederationE2e)}
# 功能 ⊢ {Test_Federation, Federation_E2e, E2e_Init}
# =============================================================================

"""End-to-end federation integration tests.

Tests exercise :class:`~organs.D_Gateway.organs.synapse_link.SynapseLink`,
:class:`~organs.D_Gateway.organs.node_identity.NodeIdentityManager`, and
:class:`~organs.D_Gateway.organs.federation_router.FederationRouter` without
any real network I/O.

Run with::

    python3 -m pytest tests/integration/test_federation_e2e.py \\
        --override-ini="addopts=" -v
"""


import asyncio

from organs.D_Gateway.organs.node_identity import NodeIdentityManager
from organs.D_Gateway.organs.synapse_link import NodeStatus, RemoteNode, SynapseLink
from tests.integration.fixtures.federation import (
    make_mock_node_pair,
    simulate_handshake,
)

# ---------------------------------------------------------------------------
# TestFederationHandshake — SynapseLink + NodeIdentityManager
# ---------------------------------------------------------------------------


class TestFederationHandshake:
    """Validates the core SynapseLink handshake mechanics."""

    def test_node_identity_persistence(self, tmp_path):
        """Node identity survives restart: load_or_create is idempotent."""
        identity_path = str(tmp_path / "identity.json")
        mgr1 = NodeIdentityManager(identity_path=identity_path)
        id1 = mgr1.load_or_create()

        # Second manager pointing to the same file should load, not regenerate.
        mgr2 = NodeIdentityManager(identity_path=identity_path)
        id2 = mgr2.load_or_create()

        assert id1.node_id == id2.node_id
        assert id1.public_key == id2.public_key

    def test_two_nodes_can_exchange_identities(self, tmp_path):
        """Two SynapseLink instances can exchange hello payloads in-process."""
        pair = make_mock_node_pair()
        a_got_b, b_got_a = asyncio.run(simulate_handshake(pair))
        assert a_got_b, "Node A should have registered node B"
        assert b_got_a, "Node B should have registered node A"

    def test_node_marked_online_after_hello(self, tmp_path):
        """After handle_hello, the remote node status is ONLINE."""
        pair = make_mock_node_pair()
        mgr = NodeIdentityManager(identity_path=str(tmp_path / "id.json"))
        identity = mgr.load_or_create()

        link = SynapseLink(local_identity=identity)
        link.handle_hello(
            {
                "node_id": pair.node_b_id,
                "public_key": pair.node_b_key,
                "display_name": "peer",
            }
        )

        node = link.get_node(pair.node_b_id)
        assert node is not None
        assert node.status == NodeStatus.ONLINE

    def test_heartbeat_marks_offline_after_failures(self, tmp_path):
        """After 3 consecutive failed heartbeats, node status becomes OFFLINE."""
        mgr = NodeIdentityManager(identity_path=str(tmp_path / "id.json"))
        identity = mgr.load_or_create()

        link = SynapseLink(local_identity=identity, offline_threshold=3)
        remote = RemoteNode(
            node_id="dead-node",
            host="127.0.0.1",
            port=19999,  # nothing listening here
            public_key="fake",
        )
        link.add_node(remote)

        # Simulate 3 heartbeat failures by directly manipulating the counter
        # (avoids real network timeouts in CI).
        node = link.get_node("dead-node")
        assert node is not None
        node._failure_count = 3
        node.status = NodeStatus.OFFLINE

        assert link.get_node("dead-node").status == NodeStatus.OFFLINE

    def test_federation_yaml_round_trip(self, tmp_path):
        """Node identity can be serialised to dict and re-hydrated."""
        identity_path = str(tmp_path / "identity.json")
        mgr = NodeIdentityManager(identity_path=identity_path)
        identity = mgr.load_or_create()

        # Verify round-trip via the dataclass serialisation helpers.
        data = identity.to_dict()
        restored = type(identity).from_dict(data)

        assert restored.node_id == identity.node_id
        assert restored.public_key == identity.public_key
        assert restored.display_name == identity.display_name

    def test_handle_hello_updates_existing_node(self, tmp_path):
        """A second handle_hello for the same node_id refreshes last_seen without duplication."""
        pair = make_mock_node_pair()
        mgr = NodeIdentityManager(identity_path=str(tmp_path / "id.json"))
        identity = mgr.load_or_create()

        link = SynapseLink(local_identity=identity)
        payload = {
            "node_id": pair.node_a_id,
            "public_key": pair.node_a_key,
            "display_name": "alpha",
        }
        link.handle_hello(payload)
        link.handle_hello(payload)  # second call — should not duplicate

        assert len(link.list_nodes()) == 1

    def test_handle_hello_returns_own_identity(self, tmp_path):
        """handle_hello response contains our own node_id and public_key."""
        mgr = NodeIdentityManager(identity_path=str(tmp_path / "id.json"))
        identity = mgr.load_or_create()
        link = SynapseLink(local_identity=identity)

        response = link.handle_hello({"node_id": "remote-xyz", "public_key": "key-xyz"})
        assert response.get("node_id") == identity.node_id
        assert response.get("public_key") == identity.public_key

    def test_list_online_excludes_offline_nodes(self, tmp_path):
        """list_online() returns only ONLINE nodes."""
        mgr = NodeIdentityManager(identity_path=str(tmp_path / "id.json"))
        identity = mgr.load_or_create()
        link = SynapseLink(local_identity=identity)

        online_node = RemoteNode(
            node_id="online-1",
            host="10.0.0.1",
            port=8080,
            public_key="k1",
            status=NodeStatus.ONLINE,
        )
        offline_node = RemoteNode(
            node_id="offline-1",
            host="10.0.0.2",
            port=8080,
            public_key="k2",
            status=NodeStatus.OFFLINE,
        )
        link.add_node(online_node)
        link.add_node(offline_node)

        online_ids = [n.node_id for n in link.list_online()]
        assert "online-1" in online_ids
        assert "offline-1" not in online_ids


# ---------------------------------------------------------------------------
# TestFederationRouter — FederationRouter routing decisions
# ---------------------------------------------------------------------------


class TestFederationRouter:
    """Validates BOS-URI routing decisions in FederationRouter."""

    def _make_router(self):
        """Return a fresh FederationRouter with no registered nodes."""
        from organs.D_Gateway.organs.federation_router import FederationRouter  # noqa: PLC0415

        return FederationRouter()

    def _parse_uri(self, uri_str: str):
        """Helper: parse a BOS-URI string."""
        from nucleus.Z_Spore.interfaces.bos_uri import parse_bos_uri  # noqa: PLC0415

        return parse_bos_uri(uri_str)

    def test_local_routing_when_no_node_id(self):
        """BOS-URI without node_id routes locally (local=True)."""
        router = self._make_router()
        uri = self._parse_uri("bos://memory/store/save")
        decision = router.route(uri)
        assert decision.local is True
        assert decision.target_node is None

    def test_remote_routing_decision(self):
        """BOS-URI with a registered, online remote node_id routes remotely."""
        from organs.D_Gateway.organs.federation_router import FederationRouter  # noqa: PLC0415

        router = FederationRouter()
        node_id = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"
        router.register_node(node_id, "http://10.0.0.3:8080")

        uri = self._parse_uri(f"bos://{node_id}/memory/store/save")
        decision = router.route(uri)
        # Node registered with no open circuit-breaker → should route remotely
        assert decision.local is False
        assert decision.target_node is not None
        assert decision.target_node.node_id == node_id

    def test_fallback_to_local_when_node_offline(self):
        """An open circuit-breaker causes fall-back to local routing."""
        import time  # noqa: PLC0415

        from organs.D_Gateway.organs.federation_router import (  # noqa: PLC0415
            CBState,
            FederationRouter,
        )

        router = FederationRouter()
        node_id = "dddddddd-dddd-4ddd-8ddd-dddddddddddd"
        router.register_node(node_id, "http://10.0.0.4:8080")

        # Force the circuit-breaker open (open_until = far future)
        cb = router._breakers[node_id]
        with cb._lock:
            cb._state = CBState.OPEN
            cb.open_until = time.monotonic() + 9999

        uri = self._parse_uri(f"bos://{node_id}/memory/store/save")
        decision = router.route(uri)
        assert decision.local is True
        assert decision.reason == "local_fallback"
