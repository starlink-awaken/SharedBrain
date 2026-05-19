from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Gateway
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'DHT-based Federation Router for cross-node bos:// routing.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Dht Federation Router ≡ Router
# 内涵 ≝ {Dht, Federation, Router}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DhtFederationRouter)}
# 功能 ⊢ {Dht_Federation, Federation_Router, Router_Init}
# =============================================================================



import hashlib
import logging
from dataclasses import dataclass
from types import TracebackType
from typing import Any

from nucleus.Z_Microkernel.constants import DHTDefaults
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

# Optional httpx import - connection pool only available if installed
try:
    import httpx
    _HAS_HTTPX = True
except ImportError:
    _HAS_HTTPX = False
    httpx = None


@dataclass(frozen=True)
class DHTKey:
    """DHT key for routing decisions.

    Attributes:
        domain: Target domain (e.g., "D-Execution", "D-Harvest").
        resource: Resource identifier.
        hash: Computed hash for DHT routing.
    """

    domain: str
    resource: str
    hash: str

    @classmethod
    def from_uri(cls, domain: str, resource: str) -> DHTKey:
        """Create a DHT key from domain and resource.

        Args:
            domain: Target domain.
            resource: Resource identifier.

        Returns:
            DHTKey with computed hash.
        """
        key_string = f"{domain}/{resource}"
        hash_value = hashlib.sha256(key_string.encode()).hexdigest()
        return cls(domain=domain, resource=resource, hash=hash_value)


@dataclass
class DHTNode:
    """DHT node in the federation ring.

    Attributes:
        node_id: Unique node identifier.
        endpoint: HTTP/WebSocket endpoint.
        node_hash: Position in the DHT ring.
        capabilities: List of supported domains.
        last_seen: Timestamp of last heartbeat.
    """

    node_id: str
    endpoint: str
    node_hash: str
    capabilities: list[str]
    last_seen: float


class DHTFederationRouter(BaseMembrane):
    """DHT-based router for cross-node bos:// calls.

    This router extends the base FederationRouter with DHT-based node
discovery and routing. It enables:
    1. Distributed routing table
    2. Consistent hashing for load balancing
    3. Automatic failover to next nearest node
    4. Cross-node bos:// call execution

    Attributes:
        _local_node: This node's DHT identifier.
        _routing_table: DHT ring of known nodes.
        _replication_factor: Number of replicas for each key.
    """

    def __init__(
        self,
        local_node_id: str,
        local_endpoint: str,
        replication_factor: int = 3,
    ) -> None:
        """Initialize DHT Federation Router.

        Args:
            local_node_id: Unique identifier for this node.
            local_endpoint: This node's endpoint URL.
            replication_factor: Number of replicas per key.
        """
        super().__init__(metadata_path="organs/D-Gateway/organs/dht_federation_router.py")

        self._local_node_id = local_node_id
        self._local_endpoint = local_endpoint
        self._replication_factor = replication_factor
        self._routing_table: dict[str, DHTNode] = {}

        # Compute local node hash
        local_hash = hashlib.sha256(local_node_id.encode()).hexdigest()
        self._local_node = DHTNode(
            node_id=local_node_id,
            endpoint=local_endpoint,
            node_hash=local_hash,
            capabilities=[],
            last_seen=0.0,
        )

        # Add self to routing table
        self._routing_table[local_hash] = self._local_node

        # Create persistent HTTP client with connection pooling
        if _HAS_HTTPX:
            limits = httpx.Limits(
                max_keepalive_connections=DHTDefaults.HTTP_KEEPALIVE_CONNECTIONS,
                max_connections=DHTDefaults.HTTP_MAX_CONNECTIONS,
            )
            self._http_client = httpx.AsyncClient(
                timeout=httpx.Timeout(DHTDefaults.HTTP_TIMEOUT_SECONDS),
                limits=limits,
            )
            _log.debug("[DHTFederationRouter] HTTP connection pool initialized")
        else:
            self._http_client = None

        _log.info(
            f"[DHTFederationRouter] Initialized node={local_node_id}, "
            f"hash={local_hash[:DHTDefaults.HASH_PREFIX_LENGTH]}..., replication={replication_factor}"
        )

    def is_local_domain(self, domain: str) -> bool:
        """Check if domain is handled by this node.

        Args:
            domain: Domain to check.

        Returns:
            True if this node handles the domain.
        """
        return domain in self._local_node.capabilities

    def _validate_domain_resource(self, domain: str, resource: str) -> None:
        """Validate domain and resource inputs.

        Raises:
            ValueError: If inputs are invalid.
        """
        if not domain or not isinstance(domain, str):
            raise ValueError(f"Invalid domain: must be non-empty string, got {type(domain).__name__}")
        if len(domain) > DHTDefaults.MAX_DOMAIN_LENGTH:
            raise ValueError(f"Invalid domain: exceeds max length {DHTDefaults.MAX_DOMAIN_LENGTH}, got {len(domain)}")
        if not resource or not isinstance(resource, str):
            raise ValueError(f"Invalid resource: must be non-empty string, got {type(resource).__name__}")
        if len(resource) > DHTDefaults.MAX_RESOURCE_LENGTH:
            raise ValueError(f"Invalid resource: exceeds max length {DHTDefaults.MAX_RESOURCE_LENGTH}, got {len(resource)}")

    def find_responsible_node(self, domain: str, resource: str) -> DHTNode | None:
        """Find the node responsible for a given domain/resource.

        Uses consistent hashing to determine the responsible node.

        Args:
            domain: Target domain.
            resource: Resource identifier.

        Returns:
            Responsible DHTNode or None if no nodes available.

        Raises:
            ValueError: If inputs are invalid.
        """
        self._validate_domain_resource(domain, resource)

        if not self._routing_table:
            return None

        key = DHTKey.from_uri(domain, resource)

        # Find the first node with hash >= key hash
        sorted_nodes = sorted(self._routing_table.values(), key=lambda n: n.node_hash)

        for node in sorted_nodes:
            if node.node_hash >= key.hash:
                _log.debug(
                    f"[DHTFederationRouter] Key {key.hash[:16]}... -> "
                    f"Node {node.node_id} ({node.node_hash[:DHTDefaults.HASH_PREFIX_LENGTH]}...)"
                )
                return node

        # Wrap around to first node (consistent hashing ring)
        return sorted_nodes[0] if sorted_nodes else None

    def find_replica_nodes(self, domain: str, resource: str) -> list[DHTNode]:
        """Find replica nodes for a given key.

        Args:
            domain: Target domain.
            resource: Resource identifier.

        Returns:
            List of replica nodes (up to replication_factor).

        Raises:
            ValueError: If inputs are invalid.
        """
        self._validate_domain_resource(domain, resource)

        key = DHTKey.from_uri(domain, resource)
        sorted_nodes = sorted(self._routing_table.values(), key=lambda n: n.node_hash)

        if not sorted_nodes:
            return []

        # Find primary node index
        primary_idx = 0
        for i, node in enumerate(sorted_nodes):
            if node.node_hash >= key.hash:
                primary_idx = i
                break

        # Get next N nodes as replicas
        replicas = []
        for i in range(self._replication_factor):
            idx = (primary_idx + i) % len(sorted_nodes)
            replicas.append(sorted_nodes[idx])

        return replicas

    async def route(
        self,
        domain: str,
        resource: str,
        action: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Route a bos:// call to the appropriate node.

        Args:
            domain: Target domain.
            resource: Resource identifier.
            action: Action to perform.
            payload: Request payload.

        Returns:
            Response from the target node.

        Raises:
            RuntimeError: If routing fails.
            ValueError: If inputs are invalid.
        """
        # Validate inputs
        self._validate_domain_resource(domain, resource)
        if not action or not isinstance(action, str):
            raise ValueError(f"Invalid action: must be non-empty string, got {type(action).__name__}")
        if len(action) > DHTDefaults.MAX_ACTION_LENGTH:
            raise ValueError(f"Invalid action: exceeds max length {DHTDefaults.MAX_ACTION_LENGTH}, got {len(action)}")
        if not isinstance(payload, dict):
            raise ValueError(f"Invalid payload: must be dict, got {type(payload).__name__}")

        # Check if local
        if self.is_local_domain(domain):
            _log.debug(f"[DHTFederationRouter] Local routing: {domain}/{resource}")
            return await self._execute_local(domain, resource, action, payload)

        # Find responsible node
        node = self.find_responsible_node(domain, resource)
        if not node:
            raise RuntimeError(f"No available node for {domain}/{resource}")

        # Check if this is the responsible node
        if node.node_id == self._local_node_id:
            return await self._execute_local(domain, resource, action, payload)

        # Forward to remote node
        _log.info(
            f"[DHTFederationRouter] Forwarding {domain}/{resource} to {node.node_id}"
        )
        return await self._forward_to_node(node, domain, resource, action, payload)

    async def _execute_local(
        self,
        domain: str,
        resource: str,
        action: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Execute a request locally.

        Args:
            domain: Target domain.
            resource: Resource identifier.
            action: Action to perform.
            payload: Request payload.

        Returns:
            Local execution result.
        """
        # Import here to avoid circular dependencies
        from nucleus.Z_Microkernel.organs.uri_router import Router

        uri = f"bos://{domain}/{resource}/{action}"
        return await Router.call(uri, payload)

    async def _forward_to_node(
        self,
        node: DHTNode,
        domain: str,
        resource: str,
        action: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Forward request to a remote node.

        Args:
            node: Target DHT node.
            domain: Target domain.
            resource: Resource identifier.
            action: Action to perform.
            payload: Request payload.

        Returns:
            Remote execution result.
        """
        if not _HAS_HTTPX:
            raise RuntimeError("httpx is required for federation routing")

        url = f"{node.endpoint}/api/v1/federation/route"
        request_payload = {
            "domain": domain,
            "resource": resource,
            "action": action,
            "payload": payload,
            "origin": self._local_node_id,
        }

        try:
            # Use persistent client with connection pooling
            response = await self._http_client.post(url, json=request_payload)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            _log.error(f"[DHTFederationRouter] Forward failed: {e}")
            raise RuntimeError(f"Failed to forward to {node.node_id}: {e}") from e

    async def close(self) -> None:
        """Close HTTP client and cleanup resources."""
        if self._http_client is not None:
            await self._http_client.aclose()
            _log.info("[DHTFederationRouter] HTTP client closed")

    async def __aenter__(self) -> DHTFederationRouter:
        """Async context manager entry."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Async context manager exit."""
        await self.close()

    def register_node(self, node: DHTNode) -> None:
        """Register a new node in the DHT ring.

        Args:
            node: Node to register.
        """
        self._routing_table[node.node_hash] = node
        _log.info(f"[DHTFederationRouter] Registered node {node.node_id}")

    def unregister_node(self, node_id: str) -> None:
        """Remove a node from the DHT ring.

        Args:
            node_id: Node identifier to remove.
        """
        for hash_key, node in list(self._routing_table.items()):
            if node.node_id == node_id:
                del self._routing_table[hash_key]
                _log.info(f"[DHTFederationRouter] Unregistered node {node_id}")
                return

    def get_ring_status(self) -> dict[str, Any]:
        """Get current DHT ring status.

        Returns:
            Dictionary with ring statistics.
        """
        return {
            "local_node": self._local_node_id,
            "total_nodes": len(self._routing_table),
            "replication_factor": self._replication_factor,
            "nodes": [
                {
                    "node_id": n.node_id,
                    "endpoint": n.endpoint,
                    "hash_prefix": n.node_hash[:DHTDefaults.HASH_PREFIX_LENGTH],
                    "capabilities": n.capabilities,
                }
                for n in self._routing_table.values()
            ],
        }
