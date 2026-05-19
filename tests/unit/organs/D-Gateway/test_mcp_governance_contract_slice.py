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
# Test Mcp Governance Contract Slice ≡ Test
# 内涵 ≝ {Test, Mcp, Governance, Contract, Slice}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestMcpGovernanceContractSlice)}
# 功能 ⊢ {Test_Mcp, Mcp_Governance, Governance_Init}
# =============================================================================


import builtins
import sys
import threading
import types
from types import SimpleNamespace

import pytest

from organs.D_Gateway.organs import mcp_tools


def test_governance_submit_request_returns_router_decision_when_available(monkeypatch) -> None:
    class _FakeRouter:
        def submit_request(self, request_type: str, payload: dict, requester: str):  # noqa: ANN001
            assert request_type == "high_risk_action"
            assert payload["domain"] == "D-Execution"
            assert requester == "mcp-client"
            return SimpleNamespace(id="REQ-123", status="pending", type=request_type)

    fake_module = types.ModuleType("approval_router")
    fake_module.ApprovalRouter = _FakeRouter
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Governance.organs.approval_router",
        fake_module,
    )

    result = mcp_tools.tool_governance_submit_request(
        {
            "request_type": "high_risk_action",
            "payload": {"domain": "D-Execution", "action": "deploy"},
        },
        mcp_tools.ToolContext(data_dir=".", start_time=0.0, file_lock=threading.Lock()),
    )

    assert result == {"request_id": "REQ-123", "status": "pending", "type": "high_risk_action"}


def test_governance_submit_request_fails_closed_for_risky_action_when_router_unavailable(
    monkeypatch,
) -> None:
    real_import = builtins.__import__

    def _blocked_import(name: str, *args, **kwargs):  # noqa: ANN001
        if name == "organs.D_Governance.organs.approval_router":
            raise ImportError("approval router unavailable")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", _blocked_import)

    result = mcp_tools.tool_governance_submit_request(
        {"request_type": "high_risk_action", "payload": {"action": "delete_cluster"}},
        mcp_tools.ToolContext(data_dir=".", start_time=0.0, file_lock=threading.Lock()),
    )

    assert result["status"] == "failed"
    assert "request_id" not in result
    assert "error" in result


@pytest.mark.parametrize(
    ("request_type", "expected_type"),
    [
        ("  HIGH_RISK_ACTION  ", "high_risk_action"),
        ("High Risk Action", "high_risk_action"),
        ("high-risk-action", "high_risk_action"),
        ("high__risk__action", "high_risk_action"),
        ("HIGH---RISK___ACTION", "high_risk_action"),
        ("  DeStruCtive Action ", "destructive_action"),
        ("PRIVILEGED-ACTION", "privileged_action"),
    ],
)
def test_governance_submit_request_fails_closed_for_normalized_risky_variants_when_router_unavailable(
    monkeypatch,
    request_type: str,
    expected_type: str,
) -> None:
    real_import = builtins.__import__

    def _blocked_import(name: str, *args, **kwargs):  # noqa: ANN001
        if name == "organs.D_Governance.organs.approval_router":
            raise ImportError("approval router unavailable")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", _blocked_import)

    result = mcp_tools.tool_governance_submit_request(
        {"request_type": request_type, "payload": {"action": "delete_cluster"}},
        mcp_tools.ToolContext(data_dir=".", start_time=0.0, file_lock=threading.Lock()),
    )

    assert result["status"] == "failed"
    assert result["type"] == expected_type
    assert "request_id" not in result
    assert "error" in result


def test_governance_submit_request_keeps_pending_fallback_for_non_risky_request_when_router_unavailable(
    monkeypatch,
) -> None:
    real_import = builtins.__import__

    def _blocked_import(name: str, *args, **kwargs):  # noqa: ANN001
        if name == "organs.D_Governance.organs.approval_router":
            raise ImportError("approval router unavailable")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", _blocked_import)

    result = mcp_tools.tool_governance_submit_request(
        {"request_type": "general", "payload": {"action": "read_status"}},
        mcp_tools.ToolContext(data_dir=".", start_time=0.0, file_lock=threading.Lock()),
    )

    assert result["status"] == "pending"
    assert result["type"] == "general"
    assert "request_id" in result


def test_governance_submit_request_returns_failed_when_router_raises(monkeypatch) -> None:
    class _FakeRouter:
        def submit_request(self, request_type: str, payload: dict, requester: str):  # noqa: ANN001
            raise RuntimeError("approval storage unavailable")

    fake_module = types.ModuleType("approval_router")
    fake_module.ApprovalRouter = _FakeRouter
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Governance.organs.approval_router",
        fake_module,
    )

    result = mcp_tools.tool_governance_submit_request(
        {"request_type": "high_risk_action", "payload": {"action": "delete_cluster"}},
        mcp_tools.ToolContext(data_dir=".", start_time=0.0, file_lock=threading.Lock()),
    )

    assert result["status"] == "failed"
    assert "request_id" not in result
    assert "approval storage unavailable" in result["error"]


def test_governance_submit_request_rejects_non_string_request_type() -> None:
    result = mcp_tools.tool_governance_submit_request(
        {"request_type": {"type": "high_risk_action"}, "payload": {"action": "delete_cluster"}},
        mcp_tools.ToolContext(data_dir=".", start_time=0.0, file_lock=threading.Lock()),
    )

    assert result["status"] == "failed"
    assert result["type"] == "invalid"
    assert "request_type" in result["error"]
    assert "request_id" not in result


def test_governance_submit_request_rejects_non_object_payload() -> None:
    result = mcp_tools.tool_governance_submit_request(
        {"request_type": "high_risk_action", "payload": "not-an-object"},
        mcp_tools.ToolContext(data_dir=".", start_time=0.0, file_lock=threading.Lock()),
    )

    assert result["status"] == "failed"
    assert result["type"] == "high_risk_action"
    assert "payload must be an object" in result["error"]
    assert "request_id" not in result


def test_governance_submit_request_rejects_non_object_params() -> None:
    result = mcp_tools.tool_governance_submit_request(
        ["not-an-object"],  # type: ignore[arg-type]
        mcp_tools.ToolContext(data_dir=".", start_time=0.0, file_lock=threading.Lock()),
    )

    assert result["status"] == "failed"
    assert result["type"] == "invalid"
    assert "params must be an object" in result["error"]
    assert "request_id" not in result


def test_governance_submit_request_rejects_non_json_serializable_payload() -> None:
    result = mcp_tools.tool_governance_submit_request(
        {
            "request_type": "high_risk_action",
            "payload": {"callback": lambda: None},
        },
        mcp_tools.ToolContext(data_dir=".", start_time=0.0, file_lock=threading.Lock()),
    )

    assert result["status"] == "failed"
    assert result["type"] == "high_risk_action"
    assert "JSON-serializable" in result["error"]
    assert "request_id" not in result
