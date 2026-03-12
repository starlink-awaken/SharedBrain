"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/tests/unit/test_uri_router.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
Unit Tests for URIRouter

测试 URI 路由器的核心功能
"""
import asyncio
import sys
import unittest

# 添加路径
sys.path.insert(0, "organs/D-Execution/organs")
sys.path.insert(0, "nucleus/Z-Microkernel/organs")

from uri_router import URIRouter


class TestURIRouter(unittest.TestCase):
    """URIRouter 单元测试"""

    def setUp(self):
        """测试前准备"""
        self.router = URIRouter()

    def test_initialization(self):
        """测试初始化"""
        self.assertIsNotNone(self.router)
        self.assertIsInstance(self.router.routes, dict)

    def test_list_routes(self):
        """测试列出路由"""
        routes = self.router.list_routes()
        self.assertIsInstance(routes, dict)
        self.assertIn("agent", routes)
        self.assertIn("tool", routes)
        self.assertIn("execution", routes)
        self.assertIn("microkernel", routes)
        print(f"Available routes: {routes}")

    def test_register_and_unregister(self):
        """测试注册和注销路由"""

        # 注册一个测试处理器
        def test_handler(uri, params=None):
            return {"status": "success", "message": "test"}

        self.router.register("test", "resource", test_handler)

        # 验证注册成功
        routes = self.router.list_routes()
        self.assertIn("test", routes)
        self.assertIn("resource", routes["test"])

        # 注销
        result = self.router.unregister("test", "resource")
        self.assertTrue(result)

        # 验证注销成功
        routes = self.router.list_routes()
        if "test" in routes:
            self.assertNotIn("resource", routes["test"])

    def test_resolve_invalid_scheme(self):
        """测试解析无效的 URI scheme"""
        with self.assertRaises(ValueError):
            asyncio.run(self.router.resolve("http://invalid/uri"))

    def test_resolve_invalid_format(self):
        """测试解析无效的 URI 格式"""
        with self.assertRaises(ValueError):
            asyncio.run(self.router.resolve("bos://invalid"))

    def test_resolve_unknown_domain(self):
        """测试解析未知的 domain"""
        with self.assertRaises(KeyError):
            asyncio.run(self.router.resolve("bos://unknown/resource"))

    def test_call_execution_status(self):
        """测试调用 execution status"""
        result = asyncio.run(self.router.call("bos://execution/status"))
        self.assertIsInstance(result, dict)
        # 可能成功或失败，取决于 organs 是否正确加载
        self.assertIn("status", result)


if __name__ == "__main__":
    unittest.main()
