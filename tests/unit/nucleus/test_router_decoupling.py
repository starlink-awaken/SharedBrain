"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: Tests for URIRouter decoupling — ensures domains can register routes dynamically.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Router Decoupling ≡ Test
# 内涵 ≝ {Test, Router, Decoupling}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRouterDecoupling)}
# 功能 ⊢ {Test_Router, Router_Decoupling, Decoupling_Init}
# =============================================================================


import pytest

from nucleus.Z_Microkernel.organs.uri_router import URIRouter


class TestRouterDecoupling:
    @pytest.mark.asyncio
    async def test_router_resolves_dynamic_routes(self):
        """验证 Router 能够解析动态注册的路由（模拟解耦后的行为）。"""
        router = URIRouter()

        # 模拟一个动态注册的处理器
        async def mock_handler(uri, params=None):
            return {"status": "ok", "source": "dynamic"}

        router.register("test_domain", "action", mock_handler)

        handler = await router.resolve("bos://test_domain/action")
        assert handler == mock_handler

        result = await router.call("bos://test_domain/action")
        assert result["source"] == "dynamic"

    def test_router_static_imports_cleanliness(self):
        """[Decoupling Check] 验证 uri_router.py 源码中不包含具体的 domain 静态导入。"""
        import re

        router_path = "nucleus/Z-Microkernel/organs/uri_router.py"
        with open(router_path, encoding="utf-8") as f:
            content = f.read()

        # 查找静态导入：^from organs.D_... 或 ^import organs.D_...
        static_import_patterns = [
            r"^from\s+organs\.D_Immunity",
            r"^import\s+organs\.D_Immunity",
            r"^from\s+organs\.D_Economy",
            r"^import\s+organs\.D_Economy",
            r"^from\s+organs\.D_Genesis",
            r"^import\s+organs\.D_Genesis",
        ]

        found = []
        for pattern in static_import_patterns:
            if re.search(pattern, content, re.MULTILINE):
                found.append(pattern)

        if found:
            pytest.fail(f"Decoupling failed: Found static coupled imports {found}")
        else:
            print("\n[Success] No static domain imports found in uri_router.py")
