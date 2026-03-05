import unittest
import asyncio
import os
import sys
import json
from pathlib import Path
from aiohttp import web
import socket

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT))

from organs.D_Gateway.organs.api_gateway import APIGateway, HTTPMethod, APIRoute, APIRequest, APIResponse
from organs.D_Gateway.organs.oauth2_server import get_oauth2_server
from organs.D_Gateway.organs.rate_limiter import get_rate_limiter
from organs.D_Gateway.organs.cross_node_router import CrossNodeRouter
from nucleus.Z_Microkernel.organs.node_registry import NodeRegistry

class TestCrossNodeRouting(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        # 使用测试数据库
        self.db_path = "/tmp/test_discovery.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        
        self.registry = NodeRegistry(db_path=self.db_path)
        
        os.environ["BOS_CLUSTER_KEY"] = "test-secret"
        os.environ["BOS_NODE_ID"] = "NODE-A"

    async def test_dispatch_to_remote(self):
        """测试从 A 发送任务到 B"""
        # 启动节点 B 的网关服务器
        gateway_b = APIGateway(oauth2_server=get_oauth2_server(), rate_limiter=get_rate_limiter())
        app = gateway_b.get_app()
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, '127.0.0.1', 19090)
        await site.start()
        
        try:
            # 在 A 的注册表中伪造 B 节点的信息，宣告它有 'remote_capability'
            caps = {"workers": ["remote_capability"]}
            self.registry.register_node("NODE-B", "127.0.0.1", 19090, caps, verified=True)
            
            # A 节点实例化路由
            router = CrossNodeRouter(node_registry=self.registry)
            
            payload = {
                "task_id": "T-100",
                "intent": "Do something on B"
            }
            
            # 派发任务给需要 'remote_capability' 的节点
            result = await router.dispatch_to_remote(payload, "remote_capability")
            
            self.assertIsNotNone(result)
            self.assertEqual(result["status"], "COMPLETED")
            self.assertEqual(result["task_id"], "T-100")
            
            # 测试派发给一个不存在的能力
            result_none = await router.dispatch_to_remote(payload, "non_existent_capability")
            self.assertIsNone(result_none)
            
        finally:
            await runner.cleanup()

if __name__ == "__main__":
    unittest.main()
