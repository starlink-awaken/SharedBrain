"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Soul Handshake Federation ≡ Test
# 内涵 ≝ {Test, Soul, Handshake, Federation}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestSoulHandshakeFederation)}
# 功能 ⊢ {Test_Soul, Soul_Handshake, Handshake_Init}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Layer: L3-Gateway
Version: 1.0.0
Owner: '@Kiro'
Authority: organs/D-Gateway/AGENTS.md
Created: 2026-03-07
Updated: 2026-03-07
Summary: Unit tests for SoulHandshake P2P federation — ClusterRegistry, node lifecycle, task routing, cluster status
Tags:
  - test
  - soul-handshake
  - p2p
  - federation
  - cluster
  - distributed
---

Unit tests for SoulHandshake P2P federation extensions:
  - ClusterRegistry (register, TTL expiry, heartbeat, deregister, size)
  - SoulHandshake.leave_cluster()
  - SoulHandshake.route_task()
  - SoulHandshake.get_cluster_status()
  - SoulHandshake.sync_state() (HTTP mocked)
"""
import importlib.util
import time
import unittest.mock as mock
from importlib import import_module
from pathlib import Path

import pytest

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

import organs.D_Gateway.organs.soul_handshake as soul_handshake_module
from organs.D_Gateway.organs.soul_handshake import ClusterRegistry, SoulHandshake

# ---------------------------------------------------------------------------
# ClusterRegistry tests
# ---------------------------------------------------------------------------


class TestClusterRegistry:
    def test_register_and_get_alive_nodes(self):
        reg = ClusterRegistry(node_ttl=30.0)
        reg.register("node-1", {"ip": "10.0.0.1", "port": 8080})
        nodes = reg.get_alive_nodes()
        assert len(nodes) == 1
        assert nodes[0]["ip"] == "10.0.0.1"

    def test_register_updates_existing_node(self):
        reg = ClusterRegistry(node_ttl=30.0)
        reg.register("node-1", {"ip": "10.0.0.1", "port": 8080})
        reg.register("node-1", {"ip": "10.0.0.2", "port": 9090})
        nodes = reg.get_alive_nodes()
        assert len(nodes) == 1
        assert nodes[0]["ip"] == "10.0.0.2"

    def test_ttl_expiry_excludes_stale_nodes(self, monkeypatch):
        reg = ClusterRegistry(node_ttl=5.0)
        reg.register("node-1", {"ip": "10.0.0.1"})

        # Shift time.time() forward so node appears stale
        future = time.time() + 10.0
        monkeypatch.setattr(soul_handshake_module.time, "time", lambda: future)

        assert reg.get_alive_nodes() == []
        assert reg.size() == 0

    def test_alive_nodes_within_ttl(self, monkeypatch):
        reg = ClusterRegistry(node_ttl=30.0)
        reg.register("node-1", {"ip": "10.0.0.1"})

        # Only 1 second later — still alive
        slightly_later = time.time() + 1.0
        monkeypatch.setattr(soul_handshake_module.time, "time", lambda: slightly_later)

        assert len(reg.get_alive_nodes()) == 1

    def test_deregister_removes_node(self):
        reg = ClusterRegistry(node_ttl=30.0)
        reg.register("node-1", {"ip": "10.0.0.1"})
        reg.deregister("node-1")
        assert reg.get_alive_nodes() == []

    def test_deregister_nonexistent_is_noop(self):
        reg = ClusterRegistry(node_ttl=30.0)
        reg.deregister("ghost-node")  # Should not raise

    def test_heartbeat_refreshes_node(self, monkeypatch):
        reg = ClusterRegistry(node_ttl=10.0)
        reg.register("node-1", {"ip": "10.0.0.1"})

        # Fast-forward 8 seconds (within TTL)
        t8 = time.time() + 8.0
        monkeypatch.setattr(soul_handshake_module.time, "time", lambda: t8)

        # Heartbeat at t=8 (resets registered_at to t8)
        # We need to actually set the registered_at, so we call heartbeat
        # via non-mocked path first
        monkeypatch.undo()
        reg.heartbeat("node-1")

        # Now move 8 seconds past the heartbeat — still within TTL
        t_check = time.time() + 8.0
        monkeypatch.setattr(soul_handshake_module.time, "time", lambda: t_check)
        assert len(reg.get_alive_nodes()) == 1

    def test_get_node_returns_none_for_unknown(self):
        reg = ClusterRegistry()
        assert reg.get_node("no-such-node") is None

    def test_get_node_returns_copy(self):
        reg = ClusterRegistry()
        reg.register("node-1", {"ip": "10.0.0.1"})
        info = reg.get_node("node-1")
        assert info is not None
        assert info["ip"] == "10.0.0.1"

    def test_size_counts_alive_nodes(self):
        reg = ClusterRegistry(node_ttl=30.0)
        assert reg.size() == 0
        reg.register("n1", {"ip": "10.0.0.1"})
        reg.register("n2", {"ip": "10.0.0.2"})
        assert reg.size() == 2


# ---------------------------------------------------------------------------
# SoulHandshake.leave_cluster()
# ---------------------------------------------------------------------------


class TestLeaveCluster:
    def test_leave_cluster_clears_peer_nodes(self):
        hs = SoulHandshake(node_id="node-A", cluster_key="secret")
        # Manually populate state
        hs._peer_nodes["node-B"] = {"ip": "10.0.0.2", "port": 9000}
        hs.registry.register("node-A", {"ip": "10.0.0.1"})

        hs.leave_cluster()

        assert hs._peer_nodes == {}
        assert hs.registry.get_node("node-A") is None

    def test_leave_cluster_on_empty_state_is_safe(self):
        hs = SoulHandshake(node_id="node-A", cluster_key="secret")
        hs.leave_cluster()  # Should not raise


# ---------------------------------------------------------------------------
# SoulHandshake.route_task()
# ---------------------------------------------------------------------------


class TestRouteTask:
    def _handshake_with_peer(self, hs: SoulHandshake, peer_id: str, capabilities: dict):
        """Helper to inject a verified peer into handshake state."""
        hs._peer_nodes[peer_id] = {
            "node_id": peer_id,
            "ip": "10.0.0.99",
            "port": 7000,
            "capabilities": capabilities,
        }

    def test_route_task_matches_capability(self):
        hs = SoulHandshake(node_id="node-A", cluster_key="secret")
        self._handshake_with_peer(hs, "node-B", {"execution": ["parallel_symphony", "gpu_worker"]})
        result = hs.route_task({}, "gpu_worker")
        assert result["status"] == "ROUTED"
        assert result["routed_to"] == "node-B"
        assert result["peer_ip"] == "10.0.0.99"
        assert result["peer_port"] == 7000
        assert result["capability_hint"] == "gpu_worker"

    def test_route_task_case_insensitive_match(self):
        hs = SoulHandshake(node_id="node-A", cluster_key="secret")
        self._handshake_with_peer(hs, "node-C", {"workers": ["Internal_LLM"]})
        result = hs.route_task({}, "internal_llm")
        assert result["status"] == "ROUTED"
        assert result["routed_to"] == "node-C"

    def test_route_task_no_match_returns_no_suitable_node(self):
        hs = SoulHandshake(node_id="node-A", cluster_key="secret")
        self._handshake_with_peer(hs, "node-B", {"execution": ["basic_worker"]})
        result = hs.route_task({}, "quantum_compute")
        assert result["status"] == "NO_SUITABLE_NODE"
        assert result["routed_to"] is None
        assert result["capability_hint"] == "quantum_compute"

    def test_route_task_empty_peers_returns_no_suitable_node(self):
        hs = SoulHandshake(node_id="node-A", cluster_key="secret")
        result = hs.route_task({"action": "do_thing"}, "anything")
        assert result["status"] == "NO_SUITABLE_NODE"

    def test_route_task_partial_substring_match(self):
        """capability_hint as substring of a capability value."""
        hs = SoulHandshake(node_id="node-A", cluster_key="secret")
        self._handshake_with_peer(hs, "node-D", {"memory": ["vector_index_large"]})
        result = hs.route_task({}, "vector_index")
        assert result["status"] == "ROUTED"


# ---------------------------------------------------------------------------
# SoulHandshake.get_cluster_status()
# ---------------------------------------------------------------------------


class TestGetClusterStatus:
    def test_get_cluster_status_shape(self):
        hs = SoulHandshake(node_id="node-X", cluster_key="secret")
        hs._peer_nodes["node-Y"] = {"ip": "10.0.0.5", "port": 8000}
        hs.registry.register("node-Y", {"ip": "10.0.0.5", "port": 8000})

        status = hs.get_cluster_status()

        assert status["my_node_id"] == "node-X"
        assert isinstance(status["alive_nodes"], list)
        assert status["peer_count"] == 1
        assert isinstance(status["capabilities"], dict)
        assert "execution" in status["capabilities"]

    def test_get_cluster_status_empty_cluster(self):
        hs = SoulHandshake(node_id="solo-node", cluster_key="secret")
        status = hs.get_cluster_status()
        assert status["peer_count"] == 0
        assert status["alive_nodes"] == []


# ---------------------------------------------------------------------------
# SoulHandshake.sync_state() — HTTP calls mocked
# ---------------------------------------------------------------------------


class TestSyncState:
    def _setup_hs_with_peer(self) -> SoulHandshake:
        hs = SoulHandshake(node_id="node-A", cluster_key="secret")
        hs.registry.register("node-B", {"node_id": "node-B", "ip": "10.0.0.2", "port": 9000})
        return hs

    def test_sync_state_returns_correct_shape(self):
        hs = self._setup_hs_with_peer()
        with mock.patch(f"{soul_handshake_module.__name__}.httpx.post") as mock_post:
            mock_post.return_value = mock.MagicMock(status_code=200)
            result = hs.sync_state({"key": "value"})

        assert "synced_peers" in result
        assert "failed_peers" in result
        assert "state_version" in result
        assert isinstance(result["state_version"], str)

    def test_sync_state_success_adds_to_synced(self):
        hs = self._setup_hs_with_peer()
        with mock.patch(f"{soul_handshake_module.__name__}.httpx.post") as mock_post:
            mock_post.return_value = mock.MagicMock(status_code=200)
            result = hs.sync_state({"tick": 1})

        assert "node-B" in result["synced_peers"]
        assert result["failed_peers"] == []

    def test_sync_state_http_error_adds_to_failed(self):
        hs = self._setup_hs_with_peer()
        with mock.patch(
            f"{soul_handshake_module.__name__}.httpx.post",
            side_effect=httpx_connect_error(),
        ):
            result = hs.sync_state({"tick": 1})

        assert result["synced_peers"] == []
        assert "node-B" in result["failed_peers"]

    def test_sync_state_timeout_adds_to_failed(self):
        hs = self._setup_hs_with_peer()
        import httpx as _httpx

        with mock.patch(
            f"{soul_handshake_module.__name__}.httpx.post",
            side_effect=_httpx.TimeoutException("timeout"),
        ):
            result = hs.sync_state({"tick": 1})

        assert result["synced_peers"] == []
        assert "node-B" in result["failed_peers"]

    def test_sync_state_posts_correct_payload(self):
        hs = self._setup_hs_with_peer()
        captured = {}

        def fake_post(url, json=None, timeout=None):
            captured["url"] = url
            captured["json"] = json
            captured["timeout"] = timeout
            return mock.MagicMock(status_code=200)

        with mock.patch(f"{soul_handshake_module.__name__}.httpx.post", side_effect=fake_post):
            hs.sync_state({"foo": "bar"})

        assert captured["url"] == "http://10.0.0.2:9000/api/v1/state_sync"
        assert captured["json"]["node_id"] == "node-A"
        assert captured["json"]["state"] == {"foo": "bar"}
        assert captured["timeout"] == pytest.approx(3.0)

    def test_sync_state_uses_https_when_configured(self):
        hs = SoulHandshake(node_id="node-A", cluster_key="secret", peer_scheme="https")
        hs.registry.register("node-B", {"node_id": "node-B", "ip": "10.0.0.2", "port": 9000})
        captured = {}

        def fake_post(url, json=None, timeout=None, verify=None):
            captured["url"] = url
            captured["verify"] = verify
            return mock.MagicMock(status_code=200)

        with mock.patch(f"{soul_handshake_module.__name__}.httpx.post", side_effect=fake_post):
            hs.sync_state({"foo": "bar"})

        assert captured["url"] == "https://10.0.0.2:9000/api/v1/state_sync"
        assert captured["verify"] is True

    def test_sync_state_no_peers_is_noop(self):
        hs = SoulHandshake(node_id="node-A", cluster_key="secret")
        result = hs.sync_state({"x": 1})
        assert result["synced_peers"] == []
        assert result["failed_peers"] == []

    def test_sync_state_skips_nodes_missing_ip(self):
        """Nodes without ip/port should land in failed_peers, not raise."""
        hs = SoulHandshake(node_id="node-A", cluster_key="secret")
        hs.registry.register("ghost", {"node_id": "ghost"})  # no ip/port
        result = hs.sync_state({})
        assert "ghost" in result["failed_peers"]


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def httpx_connect_error():
    import httpx as _httpx

    return _httpx.ConnectError("connection refused")
