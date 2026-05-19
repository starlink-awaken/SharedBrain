from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Distributed Discovery ≡ Module
# 内涵 ≝ {Distributed, Discovery}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DistributedDiscovery)}
# 功能 ⊢ {Distributed_Discovery, Init_Distributed, Validate_Discovery}
# =============================================================================

"""
---
Type: Engine
Status: Active
Layer: L2
Summary: Distributed service discovery — in-memory DistributedDiscovery + SQLite-backed Discovery alias.
Owner: bos-core
Version: 1.1.0
Authority: nucleus/Z-Spore/dna/mesh-law-v1.md
---
This module provides two discovery implementations:
  - DistributedDiscovery: lightweight in-memory registry (instance-based, used by holographic routing tests)
  - Discovery: SQLite-backed singleton re-exported from mesh.discovery (used by URIRouter and distributed tests)
"""

import logging
import threading
import time

_log = logging.getLogger(__name__)

# Global in-memory registry shared across all DistributedDiscovery instances (in-process)
_GLOBAL_REGISTRY: dict[str, list[dict]] = {}
_REGISTRY_LOCK = threading.RLock()


class DistributedDiscovery:
    """Lightweight in-memory service discovery for unit/integration tests.

    Supports registration of BOS-URI → endpoint mappings and lookup
    across all nodes in the same process. All instances share a single
    global in-memory registry.

    Args:
        node_id: Unique identifier for this node.
        ttl_seconds: Time-to-live for registrations (default: 3600).
    """

    def __init__(self, node_id: str, ttl_seconds: int = 3600) -> None:
        self.node_id = node_id
        self.ttl_seconds = ttl_seconds
        _log.debug(f"[DistributedDiscovery] Node {node_id!r} initialized")

    def register(
        self, bos_uri: str, endpoint: str, capabilities: dict | None = None, load_score: float = 0.0
    ) -> None:
        """Register a service endpoint for a BOS-URI.

        Args:
            bos_uri: The BOS-URI to register (e.g., 'bos://economy/ledger').
            endpoint: The network endpoint (e.g., 'tcp://192.168.1.10:8080').
            capabilities: Optional capability metadata dict.
            load_score: Node load score (lower = preferred).
        """
        with _REGISTRY_LOCK:
            if bos_uri not in _GLOBAL_REGISTRY:
                _GLOBAL_REGISTRY[bos_uri] = []
            _GLOBAL_REGISTRY[bos_uri] = [
                e for e in _GLOBAL_REGISTRY[bos_uri] if e["node_id"] != self.node_id
            ]
            entry = {
                "node_id": self.node_id,
                "endpoint": endpoint,
                "capabilities": capabilities or {},
                "load_score": load_score,
                "registered_at": time.time(),
                "ttl_seconds": self.ttl_seconds,
            }
            _GLOBAL_REGISTRY[bos_uri].append(entry)
            _log.info(f"[DistributedDiscovery] Registered {bos_uri} → {endpoint} on {self.node_id}")

    def lookup(self, bos_uri: str) -> list[dict]:
        """Look up all live registrations for a BOS-URI.

        Returns:
            List of registration dicts. Only non-expired entries.
        """
        now = time.time()
        with _REGISTRY_LOCK:
            entries = _GLOBAL_REGISTRY.get(bos_uri, [])
            live = [e for e in entries if now - e["registered_at"] < e["ttl_seconds"]]
            return list(live)

    def deregister(self, bos_uri: str) -> bool:
        """Remove this node's registration for a BOS-URI."""
        with _REGISTRY_LOCK:
            if bos_uri not in _GLOBAL_REGISTRY:
                return False
            before = len(_GLOBAL_REGISTRY[bos_uri])
            _GLOBAL_REGISTRY[bos_uri] = [
                e for e in _GLOBAL_REGISTRY[bos_uri] if e["node_id"] != self.node_id
            ]
            return (before - len(_GLOBAL_REGISTRY[bos_uri])) > 0

    def list_all(self) -> dict[str, list[dict]]:
        """Return a snapshot of all active registrations."""
        with _REGISTRY_LOCK:
            return {k: list(v) for k, v in _GLOBAL_REGISTRY.items() if v}

    def health_check(self) -> dict:
        """Return operational status of this discovery node."""
        with _REGISTRY_LOCK:
            total_services = len(_GLOBAL_REGISTRY)
            total_endpoints = sum(len(v) for v in _GLOBAL_REGISTRY.values())
        return {
            "status": "healthy",
            "node_id": self.node_id,
            "registered_services": total_services,
            "total_endpoints": total_endpoints,
        }

    @classmethod
    def clear_registry(cls) -> None:
        """Clear the global in-memory registry. Use in test tearDown for isolation."""
        with _REGISTRY_LOCK:
            _GLOBAL_REGISTRY.clear()


# Discovery is the SQLite-backed singleton used by URIRouter.
# Re-exported from mesh so that patches on this name affect the same class object.
try:
    from nucleus.Z_Microkernel.mesh.discovery.distributed_discovery import (  # noqa: E402
        Discovery,
    )
except ImportError:
    _log.warning("[distributed_discovery] mesh Discovery unavailable; using in-memory fallback")
    Discovery = DistributedDiscovery(node_id="local")  # type: ignore[assignment]
