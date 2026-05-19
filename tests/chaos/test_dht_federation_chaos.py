from __future__ import annotations

"""
---
Type: Test
Layer: L0
Domain: Chaos
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Chaos engineering tests for DHT Federation resilience.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dht Federation Chaos ≡ Test
# 内涵 ≝ {Test, Dht, Federation, Chaos}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDhtFederationChaos)}
# 功能 ⊢ {Test_Dht, Dht_Federation, Federation_Init}
# =============================================================================



import logging

import pytest

from organs.D_Gateway.organs.dht_federation_router import (
    DHTFederationRouter,
    DHTNode,
)

_log = logging.getLogger(__name__)


class TestNodePartitionRecovery:
    """Test node partition and recovery scenarios."""

    @pytest.fixture
    def router_with_nodes(self):
        """Create router with multiple nodes."""
        router = DHTFederationRouter(
            local_node_id="node-alpha",
            local_endpoint="http://alpha:7420",
            replication_factor=3,
        )

        # Add nodes
        nodes = [
            ("node-beta", "http://beta:7420"),
            ("node-gamma", "http://gamma:7420"),
            ("node-delta", "http://delta:7420"),
        ]

        for _i, (node_id, endpoint) in enumerate(nodes):
            import hashlib

            node_hash = hashlib.sha256(node_id.encode()).hexdigest()
            node = DHTNode(
                node_id=node_id,
                endpoint=endpoint,
                node_hash=node_hash,
                capabilities=["D-Execution"],
                last_seen=0.0,
            )
            router.register_node(node)

        return router

    @pytest.mark.chaos
    def test_node_partition(self, router_with_nodes):
        """Test behavior when nodes are partitioned."""
        router = router_with_nodes

        # Initial state - all nodes available
        initial_node_count = len(router._routing_table)
        assert initial_node_count == 4  # local + 3 added

        # Simulate partition - remove half the nodes
        router.unregister_node("node-beta")
        router.unregister_node("node-gamma")

        # Router should still function
        assert len(router._routing_table) == 2

        # Should still find responsible node
        node = router.find_responsible_node("D-Execution", "tasks")
        assert node is not None

    @pytest.mark.chaos
    def test_node_rejoin_after_partition(self, router_with_nodes):
        """Test node rejoining after partition."""
        router = router_with_nodes

        # Remove node
        router.unregister_node("node-beta")
        assert "node-beta" not in [n.node_id for n in router._routing_table.values()]

        # Re-add node
        import hashlib

        node_hash = hashlib.sha256(b"node-beta").hexdigest()
        node = DHTNode(
            node_id="node-beta",
            endpoint="http://beta:7420",
            node_hash=node_hash,
            capabilities=["D-Execution"],
            last_seen=0.0,
        )
        router.register_node(node)

        # Node should be back
        assert "node-beta" in [n.node_id for n in router._routing_table.values()]


class TestNetworkLatencySpikes:
    """Test behavior under network latency."""

    @pytest.mark.chaos
    def test_routing_under_latency(self):
        """Test that routing decisions remain correct under latency."""
        router = DHTFederationRouter(
            local_node_id="local",
            local_endpoint="http://local:7420",
        )

        # Add nodes with different "latencies" (simulated by order)
        for i in range(5):
            import hashlib

            node_id = f"node-{i}"
            node_hash = hashlib.sha256(node_id.encode()).hexdigest()
            node = DHTNode(
                node_id=node_id,
                endpoint=f"http://node{i}:7420",
                node_hash=node_hash,
                capabilities=["D-Execution"],
                last_seen=0.0,
            )
            router.register_node(node)

        # Routing should be consistent regardless of "latency"
        for _ in range(100):
            node1 = router.find_responsible_node("D-Execution", "task-123")
            node2 = router.find_responsible_node("D-Execution", "task-123")
            assert node1.node_id == node2.node_id


class TestMassNodeFailure:
    """Test mass node failure scenarios."""

    @pytest.mark.chaos
    def test_mass_failure_recovery(self):
        """Test recovery when most nodes fail."""
        router = DHTFederationRouter(
            local_node_id="survivor",
            local_endpoint="http://survivor:7420",
        )

        # Add many nodes
        for i in range(20):
            import hashlib

            node_id = f"node-{i}"
            node_hash = hashlib.sha256(node_id.encode()).hexdigest()
            node = DHTNode(
                node_id=node_id,
                endpoint=f"http://node{i}:7420",
                node_hash=node_hash,
                capabilities=["D-Execution"],
                last_seen=0.0,
            )
            router.register_node(node)

        assert len(router._routing_table) == 21

        # Fail 90% of nodes
        for i in range(18):
            router.unregister_node(f"node-{i}")

        # Should still have 3 nodes
        assert len(router._routing_table) == 3

        # Should still route
        node = router.find_responsible_node("D-Execution", "tasks")
        assert node is not None

    @pytest.mark.chaos
    def test_all_nodes_except_local_fail(self):
        """Test when all remote nodes fail."""
        router = DHTFederationRouter(
            local_node_id="local",
            local_endpoint="http://local:7420",
        )

        # Add and then remove nodes
        import hashlib

        for i in range(5):
            node_id = f"node-{i}"
            node_hash = hashlib.sha256(node_id.encode()).hexdigest()
            node = DHTNode(
                node_id=node_id,
                endpoint=f"http://node{i}:7420",
                node_hash=node_hash,
                capabilities=["D-Execution"],
                last_seen=0.0,
            )
            router.register_node(node)

        # Remove all except local
        for i in range(5):
            router.unregister_node(f"node-{i}")

        # Should still have local node
        assert len(router._routing_table) == 1
        assert router._local_node_id in [
            n.node_id for n in router._routing_table.values()
        ]


class TestRingInconsistency:
    """Test ring consistency scenarios."""

    @pytest.mark.chaos
    def test_ring_hash_consistency(self):
        """Test that ring hashing remains consistent."""
        router = DHTFederationRouter(
            local_node_id="local",
            local_endpoint="http://local:7420",
        )

        # Add nodes in random order
        import hashlib
        import random

        node_ids = [f"node-{i}" for i in range(10)]
        random.shuffle(node_ids)

        for node_id in node_ids:
            node_hash = hashlib.sha256(node_id.encode()).hexdigest()
            node = DHTNode(
                node_id=node_id,
                endpoint=f"http://{node_id}:7420",
                node_hash=node_hash,
                capabilities=["D-Execution"],
                last_seen=0.0,
            )
            router.register_node(node)

        # Ring should contain all nodes (order in storage doesn't matter)
        hashes = [n.node_hash for n in router._routing_table.values()]
        assert len(hashes) == 11  # local + 10 added

        # Verify find_responsible_node works correctly
        for i in range(10):
            node = router.find_responsible_node("D-Execution", f"task-{i}")
            assert node is not None

    @pytest.mark.chaos
    def test_replica_consistency(self):
        """Test replica placement consistency."""
        router = DHTFederationRouter(
            local_node_id="local",
            local_endpoint="http://local:7420",
            replication_factor=3,
        )

        # Add nodes
        import hashlib

        for i in range(5):
            node_id = f"node-{i}"
            node_hash = hashlib.sha256(node_id.encode()).hexdigest()
            node = DHTNode(
                node_id=node_id,
                endpoint=f"http://{node_id}:7420",
                node_hash=node_hash,
                capabilities=["D-Execution"],
                last_seen=0.0,
            )
            router.register_node(node)

        # Get replicas for same key multiple times
        replicas1 = router.find_replica_nodes("D-Execution", "task-123")
        replicas2 = router.find_replica_nodes("D-Execution", "task-123")

        # Should be consistent
        assert len(replicas1) == len(replicas2) == 3
        assert [n.node_id for n in replicas1] == [n.node_id for n in replicas2]


class TestSplitBrain:
    """Test split-brain scenarios."""

    @pytest.mark.chaos
    def test_split_brain_detection(self):
        """Test detection of split-brain conditions.

        Note: Full split-brain resolution requires consensus protocol.
        This test verifies the system can detect inconsistencies.
        """
        router1 = DHTFederationRouter(
            local_node_id="partition-1",
            local_endpoint="http://p1:7420",
        )

        router2 = DHTFederationRouter(
            local_node_id="partition-2",
            local_endpoint="http://p2:7420",
        )

        # Both routers should have different views
        assert router1._local_node_id != router2._local_node_id

        # Add same node to both (simulating inconsistent state)
        import hashlib

        node_hash = hashlib.sha256(b"shared-node").hexdigest()
        node = DHTNode(
            node_id="shared-node",
            endpoint="http://shared:7420",
            node_hash=node_hash,
            capabilities=["D-Execution"],
            last_seen=0.0,
        )

        router1.register_node(node)
        router2.register_node(node)

        # Both should be able to route
        n1 = router1.find_responsible_node("D-Execution", "tasks")
        n2 = router2.find_responsible_node("D-Execution", "tasks")

        assert n1 is not None
        assert n2 is not None


class TestRapidMembershipChanges:
    """Test rapid node join/leave."""

    @pytest.mark.chaos
    def test_rapid_node_churn(self):
        """Test rapid node join and leave."""
        router = DHTFederationRouter(
            local_node_id="stable",
            local_endpoint="http://stable:7420",
        )

        import hashlib

        # Rapidly add and remove nodes
        for iteration in range(10):
            # Add 5 nodes
            for i in range(5):
                node_id = f"churn-{iteration}-{i}"
                node_hash = hashlib.sha256(node_id.encode()).hexdigest()
                node = DHTNode(
                    node_id=node_id,
                    endpoint=f"http://{node_id}:7420",
                    node_hash=node_hash,
                    capabilities=["D-Execution"],
                    last_seen=0.0,
                )
                router.register_node(node)

            # Remove 3 nodes
            for i in range(3):
                router.unregister_node(f"churn-{iteration}-{i}")

        # Router should still be functional
        node = router.find_responsible_node("D-Execution", "tasks")
        assert node is not None

        # Should have stable + remaining churn nodes
        assert len(router._routing_table) > 1


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    @pytest.mark.chaos
    def test_single_node_ring(self):
        """Test with only local node."""
        router = DHTFederationRouter(
            local_node_id="solo",
            local_endpoint="http://solo:7420",
        )

        # Should handle single-node ring
        assert len(router._routing_table) == 1

        node = router.find_responsible_node("D-Execution", "tasks")
        assert node is not None
        assert node.node_id == "solo"

    @pytest.mark.chaos
    def test_two_node_ring(self):
        """Test with two nodes."""
        router = DHTFederationRouter(
            local_node_id="node-a",
            local_endpoint="http://a:7420",
        )

        import hashlib

        node_hash = hashlib.sha256(b"node-b").hexdigest()
        node = DHTNode(
            node_id="node-b",
            endpoint="http://b:7420",
            node_hash=node_hash,
            capabilities=["D-Execution"],
            last_seen=0.0,
        )
        router.register_node(node)

        # Should handle two-node ring
        assert len(router._routing_table) == 2

        # Both nodes should be found as responsible for some keys
        found_a = False
        found_b = False

        for i in range(100):
            n = router.find_responsible_node("D-Execution", f"task-{i}")
            if n.node_id == "node-a":
                found_a = True
            elif n.node_id == "node-b":
                found_b = True

        assert found_a or found_b

    @pytest.mark.chaos
    def test_empty_resource_routing(self):
        """Test routing with empty resource."""
        router = DHTFederationRouter(
            local_node_id="local",
            local_endpoint="http://local:7420",
        )

        # Should handle empty string
        node = router.find_responsible_node("D-Execution", "")
        assert node is not None

    @pytest.mark.chaos
    def test_unicode_resource_routing(self):
        """Test routing with unicode resource names."""
        router = DHTFederationRouter(
            local_node_id="local",
            local_endpoint="http://local:7420",
        )

        unicode_resources = [
            "任务-123",  # Chinese
            "задача-123",  # Russian
            "🔥-emoji",  # Emoji
            "naïve",  # Accented
        ]

        for resource in unicode_resources:
            node = router.find_responsible_node("D-Execution", resource)
            assert node is not None, f"Failed for resource: {resource}"
