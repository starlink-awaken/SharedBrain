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
# Worker Cluster Coordinator ≡ Worker
# 内涵 ≝ {Worker, Cluster, Coordinator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, WorkerClusterCoordinator)}
# 功能 ⊢ {Worker_Cluster, Cluster_Coordinator, Coordinator_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import logging
import time
from collections.abc import Callable
from typing import Any


def _default_load_connectivity() -> tuple[type[Any], Any]:
    from nucleus.Z_Microkernel.orchestrator.connectivity_state import (  # noqa: PLC0415
        ConnectivityManager,
        ConnectivityState,
    )

    return ConnectivityManager, ConnectivityState


class WorkerClusterCoordinator:
    """Own lightweight cluster/bootstrap orchestration for swarm lifecycle."""

    def __init__(
        self,
        *,
        load_connectivity: Callable[[], tuple[type[Any], Any]] | None = None,
        time_fn: Callable[[], float] | None = None,
    ) -> None:
        self._load_connectivity = load_connectivity or _default_load_connectivity
        self._time = time_fn or time.time
        self.connectivity: Any | None = None
        self.nodes: dict[str, dict[str, Any]] = {}
        self.bootstrap_nodes: list[str] = []

    def initialize_cluster(
        self,
        *,
        bootstrap_nodes: list[str] | None,
        logger: logging.Logger,
    ) -> bool:
        """Initialize connectivity state and bootstrap peer discovery."""
        try:
            connectivity_cls, connectivity_state = self._load_connectivity()
            self.connectivity = connectivity_cls()
        except ImportError:
            logger.warning("[SwarmLifecycleManager] ConnectivityManager not available")
            self.connectivity = None
            connectivity_state = None

        self.nodes = {}
        self.bootstrap_nodes = list(bootstrap_nodes or [])

        if not self.bootstrap_nodes:
            logger.info("[SwarmLifecycleManager] Starting in STANDALONE mode (no bootstrap nodes)")
            if self.connectivity is not None and connectivity_state is not None:
                self.connectivity.transition(connectivity_state.STANDALONE)
            return True

        if self.connectivity is not None and connectivity_state is not None:
            self.connectivity.transition(connectivity_state.CONNECTING)

        discovered = self.discover_peers(logger=logger)
        if discovered:
            if self.connectivity is not None and connectivity_state is not None:
                self.connectivity.transition(connectivity_state.ONLINE)
            logger.info(f"[SwarmLifecycleManager] Cluster initialized with {len(discovered)} peers")
            return True

        if self.connectivity is not None and connectivity_state is not None:
            self.connectivity.transition(connectivity_state.STANDALONE)
        logger.warning("[SwarmLifecycleManager] No peers discovered, falling back to STANDALONE")
        return False

    def discover_peers(self, *, logger: logging.Logger) -> list[str]:
        """Discover peers from configured bootstrap nodes."""
        logger.info("Peer discovery using bootstrap probing (DHT not yet integrated)")
        discovered: list[str] = []

        for node_addr in self.bootstrap_nodes:
            try:
                logger.debug(f"[SwarmLifecycleManager] Probing bootstrap node: {node_addr}")
                if ":" in node_addr:
                    discovered.append(node_addr)
                    self.nodes[node_addr] = {
                        "status": "reachable",
                        "last_seen": self._time(),
                    }
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(f"[SwarmLifecycleManager] Failed to probe {node_addr}: {exc}")

        logger.info(f"[SwarmLifecycleManager] Discovered {len(discovered)} peers")
        return discovered

    def sync_state(self, node_id: str, *, logger: logging.Logger) -> bool:
        """Synchronize local state with a known node placeholder."""
        if node_id not in self.nodes:
            logger.warning(f"[SwarmLifecycleManager] Unknown node: {node_id}")
            return False

        try:
            logger.info("State sync using direct transfer (CRDT integration pending)")
            logger.debug(f"[SwarmLifecycleManager] Syncing state with {node_id}")
            self.nodes[node_id]["last_sync"] = self._time()
            return True
        except (TypeError, ValueError, AttributeError) as exc:
            logger.error(f"[SwarmLifecycleManager] State sync failed with {node_id}: {exc}")
            return False

    def get_cluster_status(self, *, active_worker_count: int) -> dict[str, Any]:
        """Return cluster status snapshot."""
        return {
            "connectivity": (
                self.connectivity.get_status_dict() if self.connectivity is not None else None
            ),
            "nodes": dict(self.nodes),
            "bootstrap_nodes": list(self.bootstrap_nodes),
            "active_workers": active_worker_count,
        }
