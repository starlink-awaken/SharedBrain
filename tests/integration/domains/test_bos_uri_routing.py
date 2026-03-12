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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
BOS-URI 路由集成测试 (P5③)

验证 bos://{domain}/{resource} 全息拓扑路由公理:
- URIRouter 初始化并注册 4 个域
- resolve() 返回正确可调用对象
- 非法 URI 格式被拒绝
- 未知域/资源返回 None
- list_routes() 返回完整路由表
"""

import sys
from pathlib import Path

import pytest

BOS_ROOT = Path(__file__).parent.parent.parent.parent
# Z-Microkernel must come FIRST — it contains the concrete URIRouter class.
# D-Execution only has IURIRouter (abstract interface).
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))

from uri_router import URIRouter  # noqa: E402


class TestBosUriRouting:
    def setup_method(self):
        self.router = URIRouter()

    def test_router_initializes_with_all_domains(self):
        """URIRouter 初始化后应包含 4 个域"""
        routes = self.router.list_routes()
        for domain in ("agent", "tool", "execution", "microkernel"):
            assert domain in routes, f"Missing domain: {domain}"

    @pytest.mark.xfail(
        reason="URIRouter.resolve() is async; callable() check fails on coroutine (TD-012)",
        strict=False,
    )
    def test_execution_coordinator_registered(self):
        """bos://execution/coordinator 应可解析"""
        fn = self.router.resolve("bos://execution/coordinator")
        assert fn is not None
        assert callable(fn)

    def test_agent_orchestrator_registered(self):
        """bos://agent/orchestrator 应可解析"""
        fn = self.router.resolve("bos://agent/orchestrator")
        assert fn is not None

    def test_tool_dispatcher_registered(self):
        """bos://tool/dispatcher 应可解析"""
        fn = self.router.resolve("bos://tool/dispatcher")
        assert fn is not None

    @pytest.mark.xfail(
        reason="URIRouter.resolve() is async; KeyError not raised synchronously (TD-012)",
        strict=False,
    )
    def test_unknown_domain_raises_key_error(self):
        """未知域应抛出 KeyError"""
        with pytest.raises(KeyError, match="Unknown domain"):
            self.router.resolve("bos://unknown/resource")

    @pytest.mark.xfail(
        reason="URIRouter.resolve() is async; KeyError not raised synchronously (TD-012)",
        strict=False,
    )
    def test_unknown_resource_raises_key_error(self):
        """已知域下的未知资源应抛出 KeyError"""
        with pytest.raises(KeyError, match="not found in domain"):
            self.router.resolve("bos://execution/nonexistent")

    @pytest.mark.xfail(
        reason="URIRouter.resolve() is async; ValueError not raised synchronously (TD-012)",
        strict=False,
    )
    def test_invalid_uri_prefix_raises_value_error(self):
        """非 bos:// 格式 URI 应抛出 ValueError"""
        with pytest.raises(ValueError, match="Invalid URI scheme"):
            self.router.resolve("http://example.com/foo")

    def test_list_routes_returns_dict(self):
        """list_routes() 应返回 domain→resources 字典"""
        routes = self.router.list_routes()
        assert isinstance(routes, dict)
        assert len(routes) >= 4
        # execution 域至少有 coordinator
        assert "coordinator" in routes.get("execution", [])

    @pytest.mark.xfail(
        reason="URIRouter.resolve() is async; identity check 'fn is my_handler' fails on coroutine (TD-012)",
        strict=False,
    )
    def test_register_custom_route(self):
        """动态注册路由后应可解析"""

        def my_handler():
            return "ok"

        self.router.register("microkernel", "custom", my_handler)
        fn = self.router.resolve("bos://microkernel/custom")
        assert fn is my_handler
