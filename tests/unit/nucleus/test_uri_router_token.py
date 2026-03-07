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
# Test Uri Router Token ≡ Test
# 内涵 ≝ {Test, Uri, Router, Token}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUriRouterToken)}
# 功能 ⊢ {Test_Uri, Uri_Router, Router_Init}
# =============================================================================

import unittest
from unittest.mock import patch

from nucleus.Z_Microkernel.organs.uri_router import URIRouter


class TestURIRouterToken(unittest.IsolatedAsyncioTestCase):
    async def test_call_with_soul_token(self):
        """验证带有 Soul Token 的外部调用是否能被路由识别并注入鉴权标志"""
        router = URIRouter()

        # 1. 注册一个测试处理器
        patch("nucleus.Z_Microkernel.organs.uri_router.Router.resolve") # No, let's just register a real function

        async def dummy_handler(uri, params):
            return {"status": "success", "echo_auth": params.get("_auth_soul")}

        router.register("test", "token_action", dummy_handler)

        # 2. 发起带有 token 的调用
        uri = "bos://test/token_action"
        token = "SOUL-SECRET-12345"

        print(f"📡 发起带有 Token 的调用: {uri}")
        result = await router.call(uri, params={"foo": "bar"}, _token=token)

        # 3. 验证结果中包含了鉴权标志
        self.assertEqual(result["echo_auth"], "verified")
        print("✅ URIRouter Soul Token authentication verified.")

if __name__ == "__main__":
    unittest.main()
