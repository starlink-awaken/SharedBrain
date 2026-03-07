"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Gateway/tests/test_p2p_handshake.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test P2p Handshake ≡ Test
# 内涵 ≝ {Test, P2p, Handshake}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestP2pHandshake)}
# 功能 ⊢ {Test_P2p, P2p_Handshake, Handshake_Init}
# =============================================================================


import logging
import os
import sys
import unittest
from pathlib import Path

from aiohttp import web

_log = logging.getLogger(__name__)

from organs.D_Gateway.organs.api_gateway import APIGateway, APIRequest, HTTPMethod
from organs.D_Gateway.organs.oauth2_server import get_oauth2_server
from organs.D_Gateway.organs.p2p_discovery import P2PDiscovery
from organs.D_Gateway.organs.rate_limiter import get_rate_limiter

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT))

# Use the symlink-based package paths
# Handle NodeRegistry
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/mesh/discovery"))


class TestP2PHandshake(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        # 使用测试数据库
        self.db_path = "/tmp/test_discovery.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

        # 强制 NodeRegistry 使用测试数据库
        from node_registry import NodeRegistry

        self.registry = NodeRegistry(db_path=self.db_path)

        # We need to monkey-patch the singleton to make sure P2PDiscovery uses the same db
        import node_registry

        node_registry.Registry = self.registry

        # 设置集群密钥
        os.environ["BOS_CLUSTER_KEY"] = "test-secret"
        os.environ["BOS_NODE_ID"] = "NODE-A"

    async def test_handshake_endpoint(self):
        """测试网关的握手接口是否工作"""
        gateway = APIGateway(oauth2_server=get_oauth2_server(), rate_limiter=get_rate_limiter())

        # 模拟请求体
        payload = {
            "node_id": "NODE-B",
            "cluster_key": "test-secret",
            "timestamp": 123456789,
            "capabilities": {"test": True},
        }

        # 创建 mock request
        request = APIRequest(
            method=HTTPMethod.POST, path="/api/v1/handshake", headers={}, body=payload
        )

        response = await gateway.handshake_handler(request)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.body["success"])
        self.assertEqual(response.body["data"]["node_id"], "NODE-A")

    async def test_full_p2p_cycle(self):
        """
        模拟两个节点发现并握手的完整循环。
        """
        # 启动节点 A 的网关服务器
        gateway_a = APIGateway(oauth2_server=get_oauth2_server(), rate_limiter=get_rate_limiter())

        app = gateway_a.get_app()
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 18080)
        await site.start()

        try:
            # 模拟节点 B 发现了节点 A
            discovery_b = P2PDiscovery(node_id="NODE-B", port=18081)

            # 手动触发发现 A 的逻辑 (它是异步的)
            await discovery_b._handle_new_node("NODE-A", "127.0.0.1", 18080)

            # 验证节点 B 的发现列表
            nodes = discovery_b.get_discovered_nodes()
            self.assertIn("NODE-A", nodes)
            self.assertEqual(nodes["NODE-A"]["handshake_status"], "COMPLETED")

            # 验证微内核注册表是否有了节点 A
            # 我们直接使用 self.registry 实例，因为 P2PDiscovery 内部注册到了单例 Registry，
            # 但在我们的测试 setUp 中我们可能需要确保单例被正确覆盖。

            # 检查数据库
            active_nodes = self.registry.get_active_nodes()
            self.assertTrue(any(n["node_id"] == "NODE-A" for n in active_nodes))

        finally:
            await runner.cleanup()


if __name__ == "__main__":
    unittest.main()
