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
# Test Careful Strategy Approval Gate ≡ Test
# 内涵 ≝ {Test, Careful, Strategy, Approval, Gate}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestCarefulStrategyApprovalGate)}
# 功能 ⊢ {Test_Careful, Careful_Strategy, Strategy_Init}
# =============================================================================

"""
Unit tests for R2-D02: requires_approval gate wired in NKSTaskPlanner.

Tests:
  1. CAREFUL strategy (high risk) triggers ApprovalRouter.request_approval
  2. Non-CAREFUL strategy does NOT trigger approval gate
  3. Rejected approval (BOS_AUTO_APPROVE=false) sets plan status to 'rejected'
  4. ApprovalRouter.request_approval returns approved=True when auto-approved
  5. ApprovalRouter.request_approval returns approved=False when BOS_AUTO_APPROVE=false
"""


from unittest.mock import MagicMock, patch

from organs.D_Execution.organs.nks_task_planner import ExecutionStrategy, NKSTaskPlanner
from organs.D_Governance.organs.approval_router import ApprovalResult, ApprovalRouter

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_planner() -> NKSTaskPlanner:
    """Return a minimal NKSTaskPlanner (no real DB, no LLM)."""
    return NKSTaskPlanner(
        impact_analyzer=None,
        query_engine=None,
    )


# ---------------------------------------------------------------------------
# Test 1: CAREFUL strategy triggers approval gate
# ---------------------------------------------------------------------------


def test_careful_strategy_triggers_approval_gate():
    """When risk_score ≥ 0.7, strategy=CAREFUL → request_approval MUST be called."""
    planner = _make_planner()

    mock_approval_result = ApprovalResult(
        approved=True, reason="auto-approved", request_id="req-123"
    )
    mock_router_instance = MagicMock()
    mock_router_instance.request_approval.return_value = mock_approval_result

    # The import is a local `from organs.D_Governance.organs.approval_router import ApprovalRouter`
    # followed by `ApprovalRouter()` — patch the class in its home module.
    with patch(
        "organs.D_Governance.organs.approval_router.ApprovalRouter",
        return_value=mock_router_instance,
    ):
        # risk_score=0.9, affected=5 → CAREFUL
        result = planner._handle_determine_strategy(
            {
                "risk_score": 0.9,
                "affected_files_count": 5,
                "task_id": "task-abc",
                "agent_id": "agent-42",
            }
        )

    assert result["requires_approval"] is True
    assert result["strategy"] == ExecutionStrategy.CAREFUL.value
    mock_router_instance.request_approval.assert_called_once()
    call_kwargs = mock_router_instance.request_approval.call_args
    # request_approval(task_id=..., plan=..., requester=...)
    assert call_kwargs.kwargs.get("task_id") == "task-abc" or (
        len(call_kwargs.args) > 0 and call_kwargs.args[0] == "task-abc"
    )


# ---------------------------------------------------------------------------
# Test 2: Non-CAREFUL strategy does NOT trigger approval gate
# ---------------------------------------------------------------------------


def test_non_careful_strategy_skips_approval_gate():
    """Low risk_score → SEQUENTIAL or PARALLEL → no approval gate called."""
    planner = _make_planner()

    mock_router = MagicMock(spec=ApprovalRouter)

    with patch(
        "organs.D_Governance.organs.approval_router.ApprovalRouter",
        return_value=mock_router,
    ):
        # risk_score=0.1 → PARALLEL (< 0.3)
        result = planner._handle_determine_strategy(
            {
                "risk_score": 0.1,
                "affected_files_count": 1,
                "task_id": "task-low",
            }
        )

    assert result["requires_approval"] is False
    mock_router.request_approval.assert_not_called()


# ---------------------------------------------------------------------------
# Test 3: Rejected approval marks plan status as 'rejected'
# ---------------------------------------------------------------------------


def test_careful_strategy_rejected_sets_status():
    """When ApprovalRouter returns approved=False, plan status becomes 'rejected'."""
    planner = _make_planner()

    rejected_result = ApprovalResult(
        approved=False,
        reason="manual approval required",
        request_id="req-999",
    )
    mock_router = MagicMock(spec=ApprovalRouter)
    mock_router.request_approval.return_value = rejected_result

    with patch(
        "organs.D_Governance.organs.approval_router.ApprovalRouter",
        return_value=mock_router,
    ):
        result = planner._handle_determine_strategy(
            {
                "risk_score": 0.95,
                "affected_files_count": 10,
                "task_id": "task-risky",
            }
        )

    assert result["approval_status"] == "rejected"
    assert result["status"] == "rejected"
    assert "manual approval required" in result["approval_reason"]


# ---------------------------------------------------------------------------
# Test 4: ApprovalRouter.request_approval auto-approves by default
# ---------------------------------------------------------------------------


def test_approval_router_auto_approves_by_default(monkeypatch):
    """BOS_AUTO_APPROVE defaults to true → ApprovalResult.approved is True."""
    monkeypatch.delenv("BOS_AUTO_APPROVE", raising=False)

    router = ApprovalRouter()
    result = router.request_approval(
        task_id="task-123",
        plan={"strategy": "careful", "requires_approval": True},
        requester="test",
    )

    assert result.approved is True
    assert "auto-approved" in result.reason
    assert result.request_id != ""


# ---------------------------------------------------------------------------
# Test 5: ApprovalRouter.request_approval respects BOS_AUTO_APPROVE=false
# ---------------------------------------------------------------------------


def test_approval_router_manual_gate_returns_rejected(monkeypatch):
    """BOS_AUTO_APPROVE=false → ApprovalResult.approved is False."""
    monkeypatch.setenv("BOS_AUTO_APPROVE", "false")

    router = ApprovalRouter()
    result = router.request_approval(
        task_id="task-456",
        plan={"strategy": "careful", "requires_approval": True},
        requester="test",
    )

    assert result.approved is False
    assert result.request_id != ""
