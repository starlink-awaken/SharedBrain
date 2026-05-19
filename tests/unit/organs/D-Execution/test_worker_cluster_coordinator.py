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
# Test Worker Cluster Coordinator ≡ Test
# 内涵 ≝ {Test, Worker, Cluster, Coordinator}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestWorkerClusterCoordinator)}
# 功能 ⊢ {Test_Worker, Worker_Cluster, Cluster_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from unittest.mock import MagicMock

from organs.D_Execution.organs.engine.worker_cluster_coordinator import (
    WorkerClusterCoordinator,
)


class _FakeConnectivity:
    def __init__(self) -> None:
        self.transitions: list[str] = []

    def transition(self, state: str) -> None:
        self.transitions.append(state)

    def get_status_dict(self) -> dict[str, object]:
        return {"state": self.transitions[-1] if self.transitions else "offline"}


class _FakeConnectivityState:
    STANDALONE = "standalone"
    CONNECTING = "connecting"
    ONLINE = "online"


def test_initialize_cluster_without_bootstrap_enters_standalone() -> None:
    coordinator = WorkerClusterCoordinator(
        load_connectivity=lambda: (_FakeConnectivity, _FakeConnectivityState),
    )
    logger = MagicMock()

    result = coordinator.initialize_cluster(bootstrap_nodes=None, logger=logger)

    assert result is True
    assert coordinator.bootstrap_nodes == []
    assert coordinator.nodes == {}
    assert coordinator.connectivity is not None
    assert coordinator.connectivity.transitions == ["standalone"]


def test_initialize_cluster_with_valid_bootstrap_transitions_online() -> None:
    coordinator = WorkerClusterCoordinator(
        load_connectivity=lambda: (_FakeConnectivity, _FakeConnectivityState),
        time_fn=lambda: 123.0,
    )
    logger = MagicMock()

    result = coordinator.initialize_cluster(
        bootstrap_nodes=["node1:8080", "invalid", "node2:9090"],
        logger=logger,
    )

    assert result is True
    assert coordinator.connectivity is not None
    assert coordinator.connectivity.transitions == ["connecting", "online"]
    assert sorted(coordinator.nodes) == ["node1:8080", "node2:9090"]
    assert coordinator.nodes["node1:8080"]["last_seen"] == 123.0


def test_initialize_cluster_with_no_discovered_peers_falls_back_to_standalone() -> None:
    coordinator = WorkerClusterCoordinator(
        load_connectivity=lambda: (_FakeConnectivity, _FakeConnectivityState),
    )
    logger = MagicMock()

    result = coordinator.initialize_cluster(bootstrap_nodes=["invalid"], logger=logger)

    assert result is False
    assert coordinator.connectivity is not None
    assert coordinator.connectivity.transitions == ["connecting", "standalone"]


def test_sync_state_updates_known_node_timestamp() -> None:
    coordinator = WorkerClusterCoordinator(time_fn=lambda: 456.0)
    coordinator.nodes["node1:8080"] = {"status": "reachable"}
    logger = MagicMock()

    result = coordinator.sync_state("node1:8080", logger=logger)

    assert result is True
    assert coordinator.nodes["node1:8080"]["last_sync"] == 456.0


def test_get_cluster_status_includes_connectivity_nodes_and_worker_count() -> None:
    coordinator = WorkerClusterCoordinator()
    coordinator.connectivity = _FakeConnectivity()
    coordinator.connectivity.transition("online")
    coordinator.nodes["node1:8080"] = {"status": "reachable"}
    coordinator.bootstrap_nodes.extend(["node1:8080"])

    status = coordinator.get_cluster_status(active_worker_count=3)

    assert status == {
        "connectivity": {"state": "online"},
        "nodes": {"node1:8080": {"status": "reachable"}},
        "bootstrap_nodes": ["node1:8080"],
        "active_workers": 3,
    }
