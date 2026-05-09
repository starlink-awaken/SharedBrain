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
# Test Holographic Routing ≡ Test
# 内涵 ≝ {Test, Holographic, Routing}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHolographicRouting)}
# 功能 ⊢ {Test_Holographic, Holographic_Routing, Routing_Init}
# =============================================================================
# test_holographic_routing.py
import importlib.util
import sys
import unittest
from pathlib import Path

import pytest

# From tests/unit/ -> tests/ -> project root
ROOT = Path(__file__).parent.parent.parent  # From tests/unit/ -> tests/ -> project root


@pytest.fixture(autouse=True)
def _set_bos_root(monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(ROOT))


def _load_distributed_discovery():
    distributed_discovery_path = ROOT / "nucleus/Z-Microkernel/mesh/discovery/distributed_discovery.py"
    spec = importlib.util.spec_from_file_location("distributed_discovery", str(distributed_discovery_path))
    module = importlib.util.module_from_spec(spec)
    sys.modules["distributed_discovery"] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module.DistributedDiscovery


class TestHolographicRouting(unittest.TestCase):
    """测试全域寻址与分布式发现"""

    def test_cross_node_lookup(self):
        DistributedDiscovery = _load_distributed_discovery()
        # 模拟节点 A 注册经济服务
        node_a = DistributedDiscovery(node_id="Host-Alpha")
        node_a.register("bos://economy/ledger", "tcp://192.168.1.10:8080")

        # 模拟节点 B 注册执行服务
        node_b = DistributedDiscovery(node_id="Host-Beta")
        node_b.register("bos://execution/coordinator", "tcp://192.168.1.11:9090")

        # 模拟从节点 C 寻找服务
        node_c = DistributedDiscovery(node_id="Host-Gamma")

        # 1. 寻找经济服务
        economy_nodes = node_c.lookup("bos://economy/ledger")
        self.assertEqual(len(economy_nodes), 1)
        self.assertEqual(economy_nodes[0]["node_id"], "Host-Alpha")
        print(f"✅ 发现跨节点服务: {economy_nodes}")

        # 2. 验证多实例负载（模拟 Alpha 也提供执行服务）
        node_a.register("bos://execution/coordinator", "tcp://192.168.1.10:9090")
        exec_nodes = node_c.lookup("bos://execution/coordinator")
        self.assertEqual(len(exec_nodes), 2)
        print(f"✅ 发现多实例执行服务: {[n['node_id'] for n in exec_nodes]}")


if __name__ == "__main__":
    unittest.main()
