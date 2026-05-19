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
# Test Distributed Routing ≡ Test
# 内涵 ≝ {Test, Distributed, Routing}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDistributedRouting)}
# 功能 ⊢ {Test_Distributed, Distributed_Routing, Routing_Init}
# =============================================================================
import asyncio
import os
import shutil
import unittest
from unittest.mock import patch

from nucleus.Z_Microkernel.mesh.discovery.distributed_discovery import Discovery
from nucleus.Z_Microkernel.organs.uri_router import URIRouter


class TestDistributedRouting(unittest.TestCase):
    """测试跨节点的分布式路由分发"""

    def setUp(self):
        self.test_root = "tmp_dist_test"
        os.makedirs(self.test_root, exist_ok=True)
        os.environ["BOS_ROOT"] = os.path.abspath(self.test_root)

        # 重新初始化路由器
        self.router = URIRouter()
        self.router._route_cache.clear()

        # 强制 Discovery 使用新的 DB 路径
        Discovery.db_path = os.path.join(os.environ["BOS_ROOT"], Discovery.REGISTRY_DB)
        Discovery._init_db()

    def tearDown(self):
        if os.path.exists(self.test_root):
            shutil.rmtree(self.test_root)

    @patch("nucleus.Z_Microkernel.mesh.protocols.http_rpc_relay.HttpRPCRelay.call_remote")
    def test_remote_routing_logic(self, mock_relay):
        async def run_test():
            # 1. 在 Discovery 注册一个虚假的远端服务
            target_uri = "bos://remote-organ/action"
            remote_endpoint = "http://192.168.1.100:8080"

            print(f"📡 模拟远端服务注册: {target_uri} -> {remote_endpoint}")
            Discovery.register(
                target_uri, remote_endpoint, capabilities={"arch": "gpu"}, load_score=0.1
            )

            # 2. 设置 Mock 响应
            mock_relay.return_value = {"status": "success", "data": "remote_result"}

            # 3. 发起调用
            print(f"📡 发起跨节点调用: {target_uri}")
            result = await self.router.call(target_uri, {"key": "val"})

            # 4. 验证是否调用了中继器
            mock_relay.assert_called_once_with(remote_endpoint, target_uri, {"key": "val"})
            self.assertEqual(result["data"], "remote_result")
            print("✅ 成功验证分布式路由中继逻辑。")

        asyncio.run(run_test())


if __name__ == "__main__":
    unittest.main()
