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
# Test P2p Discovery Extended ≡ Test
# 内涵 ≝ {Test, P2p, Discovery, Extended}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestP2pDiscoveryExtended)}
# 功能 ⊢ {Test_P2p, P2p_Discovery, Discovery_Init}
# =============================================================================

"""
Extended unit tests for P2PDiscovery — covers node management, get_discovered_nodes,
stop logic, and the _handle_new_node coroutine.
"""
import asyncio
import time
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Gateway.organs.p2p_discovery import _NODE_EXPIRY_SECONDS, P2PDiscovery

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_discovery(node_id="node-A", port=9000):
    return P2PDiscovery(node_id=node_id, port=port, broadcast_port=49200, interval=3.0)


# ---------------------------------------------------------------------------
# Tests: init
# ---------------------------------------------------------------------------


class TestP2PDiscoveryInit:
    def test_init_stores_attributes(self):
        d = _make_discovery("nodeX", 9001)
        assert d.node_id == "nodeX"
        assert d.port == 9001
        assert d.broadcast_port == 49200
        assert d.interval == 3.0
        assert d.running is False
        assert d.discovered_nodes == {}

    def test_node_expiry_constant(self):
        assert _NODE_EXPIRY_SECONDS == 10.0


# ---------------------------------------------------------------------------
# Tests: stop
# ---------------------------------------------------------------------------


class TestP2PDiscoveryStop:
    def test_stop_sets_running_false(self):
        d = _make_discovery()
        d.running = True
        d.stop()
        assert d.running is False

    def test_stop_joins_broadcast_thread(self):
        d = _make_discovery()
        mock_thread = MagicMock()
        d._thread_broadcast = mock_thread
        d.stop()
        mock_thread.join.assert_called_once()


# ---------------------------------------------------------------------------
# Tests: get_discovered_nodes
# ---------------------------------------------------------------------------


class TestGetDiscoveredNodes:
    def test_empty_initially(self):
        d = _make_discovery()
        assert d.get_discovered_nodes() == {}

    def test_active_node_returned(self):
        d = _make_discovery()
        d.discovered_nodes["nodeB"] = {
            "ip": "10.0.0.2",
            "port": 9001,
            "last_seen": time.time(),
            "handshake_status": "COMPLETED",
        }
        nodes = d.get_discovered_nodes()
        assert "nodeB" in nodes

    def test_expired_node_removed(self):
        d = _make_discovery()
        d.discovered_nodes["old-node"] = {
            "ip": "10.0.0.3",
            "port": 9002,
            "last_seen": time.time() - _NODE_EXPIRY_SECONDS - 1,
            "handshake_status": "COMPLETED",
        }
        nodes = d.get_discovered_nodes()
        assert "old-node" not in nodes
        assert "old-node" not in d.discovered_nodes

    def test_mix_of_active_and_expired(self):
        d = _make_discovery()
        d.discovered_nodes["fresh"] = {
            "ip": "10.0.0.4",
            "port": 9003,
            "last_seen": time.time(),
            "handshake_status": "COMPLETED",
        }
        d.discovered_nodes["stale"] = {
            "ip": "10.0.0.5",
            "port": 9004,
            "last_seen": time.time() - 100,
            "handshake_status": "COMPLETED",
        }
        nodes = d.get_discovered_nodes()
        assert "fresh" in nodes
        assert "stale" not in nodes

    def test_thread_safe_access(self):
        """Concurrent reads should not crash."""
        import threading

        d = _make_discovery()
        for i in range(5):
            d.discovered_nodes[f"node{i}"] = {
                "ip": f"10.0.0.{i}",
                "port": 9000 + i,
                "last_seen": time.time(),
                "handshake_status": "COMPLETED",
            }
        errors = []

        def read():
            try:
                d.get_discovered_nodes()
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=read) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert errors == []


# ---------------------------------------------------------------------------
# Tests: _handle_new_node (async)
# ---------------------------------------------------------------------------


class TestHandleNewNode:
    @pytest.mark.asyncio
    async def test_new_node_registered_on_successful_handshake(self):
        d = _make_discovery()
        mock_handshaker = MagicMock()
        mock_handshaker.initiate_handshake = AsyncMock(
            return_value={"capabilities": '{"compute": ["python_exec"]}'}
        )

        with patch(
            "organs.D_Gateway.organs.p2p_discovery.SoulHandshake",
            return_value=mock_handshaker,
        ):
            await d._handle_new_node("nodeB", "10.0.0.2", 9001)

        assert "nodeB" in d.discovered_nodes
        assert d.discovered_nodes["nodeB"]["handshake_status"] == "COMPLETED"

    @pytest.mark.asyncio
    async def test_successful_handshake_does_not_wait_for_acquire_timeout(self):
        d = _make_discovery()
        mock_handshaker = MagicMock()
        mock_handshaker.initiate_handshake = AsyncMock(
            return_value={"capabilities": '{"compute": ["python_exec"]}'}
        )

        with patch(
            "organs.D_Gateway.organs.p2p_discovery.SoulHandshake",
            return_value=mock_handshaker,
        ):
            await asyncio.wait_for(
                d._handle_new_node("nodeFast", "10.0.0.8", 9007),
                timeout=0.5,
            )

        assert "nodeFast" in d.get_discovered_nodes()

    @pytest.mark.asyncio
    async def test_failed_handshake_status_remains_initiated(self):
        d = _make_discovery()
        mock_handshaker = MagicMock()
        mock_handshaker.initiate_handshake = AsyncMock(return_value=None)

        with patch(
            "organs.D_Gateway.organs.p2p_discovery.SoulHandshake",
            return_value=mock_handshaker,
        ):
            await d._handle_new_node("nodeC", "10.0.0.3", 9002)

        assert d.discovered_nodes["nodeC"]["handshake_status"] == "INITIATED"

    @pytest.mark.asyncio
    async def test_already_completed_node_skipped(self):
        d = _make_discovery()
        d.discovered_nodes["nodeD"] = {
            "ip": "10.0.0.4",
            "port": 9003,
            "last_seen": time.time(),
            "handshake_status": "COMPLETED",
        }
        mock_handshaker = MagicMock()
        mock_handshaker.initiate_handshake = AsyncMock()

        with patch(
            "organs.D_Gateway.organs.p2p_discovery.SoulHandshake",
            return_value=mock_handshaker,
        ):
            await d._handle_new_node("nodeD", "10.0.0.4", 9003)

        # Should return early without calling initiate_handshake again
        mock_handshaker.initiate_handshake.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_registry_import_error_handled(self):
        """NodeRegistry import failure should not crash the node discovery."""
        d = _make_discovery()
        mock_handshaker = MagicMock()
        mock_handshaker.initiate_handshake = AsyncMock(return_value={"capabilities": "{}"})

        with patch(
            "organs.D_Gateway.organs.p2p_discovery.SoulHandshake",
            return_value=mock_handshaker,
        ):
            # node_registry not importable
            with patch.dict("sys.modules", {"node_registry": None}):
                await d._handle_new_node("nodeE", "10.0.0.5", 9004)

        # Still COMPLETED despite registry failure
        assert d.discovered_nodes.get("nodeE", {}).get("handshake_status") == "COMPLETED"
