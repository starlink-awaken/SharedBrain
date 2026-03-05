# test_async_routing.py
import unittest
import asyncio
import os
from nucleus.Z_Microkernel.organs.uri_router import Router

class TestAsyncRouting(unittest.TestCase):
    """验证核心微内核链路的异步化连通性"""

    def test_async_call_chain(self):
        async def run_test():
            print("\n📡 [Async] 发起异步路由请求...")
            # 调用执行协调器的状态接口
            result = await Router.call("bos://execution/status")
            return result

        loop = asyncio.get_event_loop()
        result = loop.run_until_complete(run_test())
        
        print(f"DEBUG: Result = {result}")
        print(f"✅ [Async] 响应成功: Status={result.get('status')}")
        self.assertEqual(result.get("status"), "success")
        self.assertIn("agents", result)
        self.assertIn("tools", result)

if __name__ == "__main__":
    unittest.main()
