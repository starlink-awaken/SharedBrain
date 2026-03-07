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
# Test Async Routing ≡ Test
# 内涵 ≝ {Test, Async, Routing}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAsyncRouting)}
# 功能 ⊢ {Test_Async, Async_Routing, Routing_Init}
# =============================================================================

# test_async_routing.py
import asyncio
import unittest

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
