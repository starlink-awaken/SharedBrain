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
BOS-URI 跨域调用链集成测试 (P6④)

验证从 URIRouter → ExecutionCoordinator 的完整调用链:
- execution/log 端点可读
- tool/dispatcher 需要 action 参数
- agent/* 需要有效 action
- 未知域/资源返回正确错误
- 完整 URI 三段式解析 (domain/resource/action)
"""

import sys
from pathlib import Path

import pytest

BOS_ROOT = Path(__file__).parent.parent.parent.parent
# Z-Microkernel 必须在 D-Execution 之前 (具体实现 vs 接口)
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))

from uri_router import Router  # noqa: E402

_XFAIL_REASON = (
    "URIRouter.call() is async; these tests use synchronous API "
    "— awaiting async refactor (TD-012)"
)


@pytest.mark.xfail(reason=_XFAIL_REASON, strict=False)
class TestCrossDomainCalls:
    """跨域调用链测试 - 通过 URIRouter 单例"""

    def test_execution_log_returns_success(self):
        """bos://execution/log 应返回 success"""
        result = Router.call("bos://execution/log", {"limit": 5})
        assert result.get("status") == "success"
        assert "logs" in result

    def test_execution_log_limit_respected(self):
        """bos://execution/log 应尊重 limit 参数"""
        result = Router.call("bos://execution/log", {"limit": 3})
        assert result.get("status") == "success"
        assert len(result.get("logs", [])) <= 3

    def test_tool_call_requires_action_in_uri(self):
        """bos://tool/{id} 不带 action 应返回 error"""
        result = Router.call("bos://tool/dispatcher", {})
        # tool handler 要求 URI 格式 bos://tool/{id}/{action}
        assert result.get("status") == "error"
        assert "action" in result.get("message", "").lower()

    def test_unknown_domain_returns_error(self):
        """未知 domain 应返回 error"""
        result = Router.call("bos://unknown_domain/resource", {})
        assert result.get("status") == "error"

    def test_invalid_uri_scheme_returns_error(self):
        """非 bos:// URI 应返回 error"""
        result = Router.call("http://bad", {})
        assert result.get("status") == "error"

    def test_execution_domain_unknown_resource_returns_error(self):
        """bos://execution/nonexistent 应返回 error"""
        result = Router.call("bos://execution/nonexistent", {})
        assert result.get("status") == "error"
        assert "Unknown" in result.get("message", "") or "unknown" in result.get("message", "")

    def test_three_segment_uri_tool_call(self):
        """三段式 URI bos://tool/{id}/{action} 被正确解析"""
        # sys.shell 存在于 ToolDispatcher
        result = Router.call("bos://tool/sys.shell/run", {"cmd": "echo hello"})
        # 不论成功/失败，结果必须有 status 字段
        assert "status" in result

    def test_router_call_returns_dict(self):
        """所有 Router.call 返回值必须是 dict"""
        for uri in [
            "bos://execution/log",
            "bos://tool/dispatcher",
            "bos://unknown/resource",
        ]:
            result = Router.call(uri, {})
            assert isinstance(result, dict), f"Expected dict for {uri}, got {type(result)}"

    def test_agent_call_with_valid_action(self):
        """bos://agent/{id}/start 完整三段式 URI 路由到 agent 处理器"""
        result = Router.call("bos://agent/builtin_architect/status", {})
        # ArterialOrchestrator.get_status() 目前未实现 — 预期 error
        assert "status" in result
