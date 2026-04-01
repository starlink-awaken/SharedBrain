"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Gateway/tests/test_p2p_discovery.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test P2p Discovery ≡ Test
# 内涵 ≝ {Test, P2p, Discovery}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestP2pDiscovery)}
# 功能 ⊢ {Test_P2p, P2p_Discovery, Discovery_Init}
# =============================================================================
import asyncio
import importlib.util
import logging
import unittest
from importlib import import_module
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

_log = logging.getLogger(__name__)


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

try:
    from organs.D_Gateway.organs.p2p_discovery import P2PDiscovery
except ImportError:
    P2PDiscovery = None


class TestP2PDiscovery(unittest.TestCase):
    def setUp(self):
        if P2PDiscovery is None:
            self.skipTest("P2PDiscovery not implemented yet")
        self.discovery = P2PDiscovery(node_id="NODE-TEST", port=9999, interval=0.1)

    def test_discovery_flow(self):
        """验证发现引擎在握手成功后会记录对端节点。"""
        node_a = P2PDiscovery(node_id="NODE-A", port=10001, broadcast_port=10002, interval=0.1)
        node_b = P2PDiscovery(node_id="NODE-B", port=10003, broadcast_port=10002, interval=0.1)
        mock_handshaker = MagicMock()
        mock_handshaker.initiate_handshake = AsyncMock(
            return_value={"capabilities": {"execution": ["parallel_symphony"]}}
        )

        with patch(
            "organs.D_Gateway.organs.p2p_discovery.SoulHandshake",
            return_value=mock_handshaker,
        ):
            asyncio.run(node_a._handle_new_node("NODE-B", "127.0.0.1", 10003))
            asyncio.run(node_b._handle_new_node("NODE-A", "127.0.0.1", 10001))

        # 验证 Node A 发现了 Node B
        self.assertIn("NODE-B", node_a.get_discovered_nodes())
        # 验证 Node B 发现了 Node A
        self.assertIn("NODE-A", node_b.get_discovered_nodes())


if __name__ == "__main__":
    unittest.main()
