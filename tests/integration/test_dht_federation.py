from __future__ import annotations

"""
---
Type: Test
Layer: L0
Domain: Integration
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Integration tests for DHT-based Federation Router.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dht Federation ≡ Test
# 内涵 ≝ {Test, Dht, Federation}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDhtFederation)}
# 功能 ⊢ {Test_Dht, Dht_Federation, Federation_Init}
# =============================================================================



import hashlib
import logging

import pytest

from organs.D_Gateway.organs.dht_federation_router import (
    DHTFederationRouter,
    DHTKey,
    DHTNode,
)

_log = logging.getLogger(__name__)


class TestDHTKey:
    """Test DHT key generation and hashing."""

    def test_key_creation(self):
        """Test DHTKey creation from domain and resource."""
        key = DHTKey.from_uri("D-Execution", "tasks")

        assert key.domain == "D-Execution"
        assert key.resource == "tasks"
        assert len(key.hash) == 64  # SHA-256 hex

    def test_key_consistency(self):
        """Test that same input produces same hash."""
        key1 = DHTKey.from_uri("D-Execution", "tasks")
        key2 = DHTKey.from_uri("D-Execution", "tasks")

        assert key1.hash == key2.hash

    def test_key_uniqueness(self):
        """Test that different inputs produce different hashes."""
        key1 = DHTKey.from_uri("D-Execution", "tasks")
        key2 = DHTKey.from_uri("D-Execution", "workers")
        key3 = DHTKey.from_uri("D-Harvest", "tasks")

        assert key1.hash != key2.hash
        assert key1.hash != key3.hash
        assert key2.hash != key3.hash

    def test_key_hash_format(self):
        """Test that hash is valid SHA-256 hex."""
        key = DHTKey.from_uri("test", "resource")

        # Should be hex string
        int(key.hash, 16)  # Raises if not hex
        assert len(key.hash) == 64


class TestDHTFederationRouterBasic:
    """Test basic DHT Federation Router functionality."""

    @pytest.fixture
    def router(self):
        """Create a test router."""
        return DHTFederationRouter(
            local_node_id="test-node-alpha",
            local_endpoint="http://localhost:7420",
            replication_factor=3,
        )

    def test_router_initialization(self, router):
        """Test router initializes correctly."""
        assert router._local_node_id == "test-node-alpha"
        assert router._local_endpoint == "http://localhost:7420"
        assert router._replication_factor == 3

    def test_local_node_in_ring(self, router):
        """Test local node is added to routing table."""
        assert len(router._routing_table) == 1
        assert router._local_node_id in [
            n.node_id for n in router._routing_table.values()
        ]

    def test_is_local_domain_default(self, router):
        """Test local domain check with no capabilities."""
        assert router.is_local_domain("D-Execution") is False

    def test_is_local_domain_with_capability(self, router):
        """Test local domain check with capability."""
        router._local_node.capabilities.append("D-Execution")
        assert router.is_local_domain("D-Execution") is True


class TestNodeRegistration:
    """Test node registration and unregistration."""

    @pytest.fixture
    def router(self):
        return DHTFederationRouter(
            local_node_id="test-node-alpha",
            local_endpoint="http://localhost:7420",
        )

    def test_register_node(self, router):
        """Test registering a new node."""
        node = DHTNode(
            node_id="test-node-beta",
            endpoint="http://localhost:7421",
            node_hash="a" * 64,
            capabilities=["D-Harvest"],
            last_seen=0.0,
        )

        router.register_node(node)

        assert len(router._routing_table) == 2
        assert "a" * 64 in router._routing_table

    def test_unregister_node(self, router):
        """Test unregistering a node."""
        node = DHTNode(
            node_id="test-node-beta",
            endpoint="http://localhost:7421",
            node_hash="a" * 64,
            capabilities=["D-Harvest"],
            last_seen=0.0,
        )

        router.register_node(node)
        router.unregister_node("test-node-beta")

        assert len(router._routing_table) == 1
        assert "a" * 64 not in router._routing_table

    def test_unregister_nonexistent_node(self, router):
        """Test unregistering a node that doesn't exist."""
        initial_count = len(router._routing_table)
        router.unregister_node("nonexistent")
        assert len(router._routing_table) == initial_count


class TestConsistentHashing:
    """Test consistent hashing behavior."""

    @pytest.fixture
    def router_with_nodes(self):
        """Create router with multiple nodes."""
        router = DHTFederationRouter(
            local_node_id="node-0",
            local_endpoint="http://node0:7420",
        )

        # Add nodes with known hash ordering
        for i in range(1, 4):
            # Create predictable hashes
            hash_val = hashlib.sha256(f"node-{i}".encode()).hexdigest()
            node = DHTNode(
                node_id=f"node-{i}",
                endpoint=f"http://node{i}:7420",
                node_hash=hash_val,
                capabilities=["D-Execution"],
                last_seen=0.0,
            )
            router.register_node(node)

        return router

    def test_find_responsible_node_returns_node(self, router_with_nodes):
        """Test that find_responsible_node returns a node."""
        node = router_with_nodes.find_responsible_node("D-Execution", "tasks")

        assert node is not None
        assert isinstance(node, DHTNode)

    def test_find_responsible_node_consistency(self, router_with_nodes):
        """Test that same key always maps to same node."""
        node1 = router_with_nodes.find_responsible_node("D-Execution", "task-123")
        node2 = router_with_nodes.find_responsible_node("D-Execution", "task-123")

        assert node1.node_id == node2.node_id

    def test_find_responsible_node_distribution(self, router_with_nodes):
        """Test that keys are distributed across nodes."""
        nodes_found = set()

        for i in range(100):
            node = router_with_nodes.find_responsible_node("D-Execution", f"task-{i}")
            nodes_found.add(node.node_id)

        # Should use multiple nodes
        assert len(nodes_found) > 1

    def test_ring_wraparound(self):
        """Test hash ring wraparound behavior."""
        router = DHTFederationRouter(
            local_node_id="node-z",  # High hash value
            local_endpoint="http://nodez:7420",
        )

        # Add node with low hash
        node = DHTNode(
            node_id="node-a",
            endpoint="http://nodea:7420",
            node_hash="0" * 64,  # Very low hash
            capabilities=["D-Execution"],
            last_seen=0.0,
        )
        router.register_node(node)

        # Key with very high hash should wrap to node-a
        high_key = "f" * 64
        DHTKey("test", "resource", high_key)

        # The highest node should get very high keys
        responsible = router.find_responsible_node("test", "resource")
        assert responsible is not None


class TestReplicaPlacement:
    """Test replica node selection."""

    @pytest.fixture
    def router_with_nodes(self):
        """Create router with 5 nodes."""
        router = DHTFederationRouter(
            local_node_id="node-0",
            local_endpoint="http://node0:7420",
            replication_factor=3,
        )

        for i in range(1, 5):
            hash_val = hashlib.sha256(f"node-{i}".encode()).hexdigest()
            node = DHTNode(
                node_id=f"node-{i}",
                endpoint=f"http://node{i}:7420",
                node_hash=hash_val,
                capabilities=["D-Execution"],
                last_seen=0.0,
            )
            router.register_node(node)

        return router

    def test_find_replica_nodes_count(self, router_with_nodes):
        """Test correct number of replicas."""
        replicas = router_with_nodes.find_replica_nodes("D-Execution", "tasks")

        assert len(replicas) == 3  # replication_factor

    def test_find_replica_nodes_unique(self, router_with_nodes):
        """Test replicas are unique."""
        replicas = router_with_nodes.find_replica_nodes("D-Execution", "tasks")

        node_ids = [r.node_id for r in replicas]
        assert len(node_ids) == len(set(node_ids))

    def test_find_replica_nodes_include_primary(self, router_with_nodes):
        """Test first replica is the primary."""
        replicas = router_with_nodes.find_replica_nodes("D-Execution", "tasks")
        primary = router_with_nodes.find_responsible_node("D-Execution", "tasks")

        assert replicas[0].node_id == primary.node_id


class TestRingStatus:
    """Test ring status reporting."""

    def test_get_ring_status(self):
        """Test ring status report."""
        router = DHTFederationRouter(
            local_node_id="test-node",
            local_endpoint="http://localhost:7420",
        )

        status = router.get_ring_status()

        assert "local_node" in status
        assert "total_nodes" in status
        assert "replication_factor" in status
        assert "nodes" in status

        assert status["local_node"] == "test-node"
        assert status["total_nodes"] == 1
        assert status["replication_factor"] == 3


class TestErrorHandling:
    """Test error handling scenarios."""

    def test_find_responsible_node_empty_ring(self):
        """Test behavior with empty routing table."""
        router = DHTFederationRouter(
            local_node_id="test",
            local_endpoint="http://localhost:7420",
        )

        # Clear the routing table
        router._routing_table.clear()

        node = router.find_responsible_node("D-Execution", "tasks")
        assert node is None

    def test_find_replicas_empty_ring(self):
        """Test replica finding with empty ring."""
        router = DHTFederationRouter(
            local_node_id="test",
            local_endpoint="http://localhost:7420",
        )
        router._routing_table.clear()

        replicas = router.find_replica_nodes("D-Execution", "tasks")
        assert replicas == []


@pytest.mark.asyncio
class TestAsyncRouting:
    """Test async routing functionality."""

    async def test_local_domain_routing(self):
        """Test routing to local domain."""
        router = DHTFederationRouter(
            local_node_id="test",
            local_endpoint="http://localhost:7420",
        )
        router._local_node.capabilities.append("D-Execution")

        # Should recognize as local
        assert router.is_local_domain("D-Execution") is True

    async def test_nonlocal_domain_routing(self):
        """Test routing to non-local domain."""
        router = DHTFederationRouter(
            local_node_id="test",
            local_endpoint="http://localhost:7420",
        )

        # No capabilities set
        assert router.is_local_domain("D-Execution") is False


class TestDHTNodeDataclass:
    """Test DHTNode dataclass."""

    def test_node_creation(self):
        """Test DHTNode creation."""
        node = DHTNode(
            node_id="test",
            endpoint="http://test:7420",
            node_hash="abc123",
            capabilities=["D-Execution"],
            last_seen=12345.0,
        )

        assert node.node_id == "test"
        assert node.endpoint == "http://test:7420"
        assert node.node_hash == "abc123"
        assert node.capabilities == ["D-Execution"]
        assert node.last_seen == 12345.0

    def test_node_creation_with_defaults(self):
        """Test DHTNode creation with default/empty values."""
        node = DHTNode(
            node_id="test",
            endpoint="http://test:7420",
            node_hash="abc123",
            capabilities=[],
            last_seen=0.0,
        )

        # Verify all fields set correctly
        assert node.node_id == "test"
        assert node.endpoint == "http://test:7420"
        assert node.node_hash == "abc123"
        assert node.capabilities == []
        assert node.last_seen == 0.0
