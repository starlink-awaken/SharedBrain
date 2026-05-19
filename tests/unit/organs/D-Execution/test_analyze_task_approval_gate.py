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
# Test Analyze Task Approval Gate ≡ Test
# 内涵 ≝ {Test, Analyze, Task, Approval, Gate}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestAnalyzeTaskApprovalGate)}
# 功能 ⊢ {Test_Analyze, Analyze_Task, Task_Init}
# =============================================================================

"""
Unit tests for R2-D02 (extension): requires_approval enforced in analyze_task.

Tests:
  1. analyze_task sets requires_approval=True for CAREFUL strategy
  2. analyze_task sets requires_approval=False for non-CAREFUL strategy
  3. analyze_task raises PermissionError when approval is rejected
  4. analyze_task succeeds when approval is granted (approved=True)
  5. TaskAnalysis.to_dict() includes requires_approval field
  6. analyze_task with empty file list never requires approval
"""


from unittest.mock import MagicMock, patch

import pytest

from organs.D_Execution.organs.nks_task_planner import (
    ExecutionStrategy,
    NKSTaskPlanner,
    TaskAnalysis,
)
from organs.D_Governance.organs.approval_router import ApprovalResult

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_planner() -> NKSTaskPlanner:
    """Return a NKSTaskPlanner with no real DB or LLM."""
    return NKSTaskPlanner(impact_analyzer=None, query_engine=None)


def _mock_approved(request_id: str = "req-ok") -> MagicMock:
    instance = MagicMock()
    instance.request_approval.return_value = ApprovalResult(
        approved=True, reason="auto-approved", request_id=request_id
    )
    return instance


def _mock_rejected(reason: str = "manual approval required") -> MagicMock:
    instance = MagicMock()
    instance.request_approval.return_value = ApprovalResult(
        approved=False, reason=reason, request_id="req-rejected"
    )
    return instance


# ---------------------------------------------------------------------------
# Test 1: CAREFUL strategy → requires_approval=True in TaskAnalysis
# ---------------------------------------------------------------------------


def test_analyze_task_sets_requires_approval_for_careful_strategy():
    """High-risk task results in TaskAnalysis.requires_approval == True."""
    planner = _make_planner()

    approved_router = _mock_approved()

    with patch(
        "organs.D_Governance.organs.approval_router.ApprovalRouter",
        return_value=approved_router,
    ):
        # Directly override determine_execution_strategy to guarantee CAREFUL
        with patch.object(
            planner, "determine_execution_strategy", return_value=ExecutionStrategy.CAREFUL
        ):
            result = planner.analyze_task(
                task_description="delete all prod data",
                modified_files=["organs/D-Memory/critical.py"],
            )

    assert result.requires_approval is True
    assert result.execution_strategy == ExecutionStrategy.CAREFUL.value


# ---------------------------------------------------------------------------
# Test 2: Non-CAREFUL strategy → requires_approval=False in TaskAnalysis
# ---------------------------------------------------------------------------


def test_analyze_task_no_requires_approval_for_parallel_strategy():
    """Low-risk task results in TaskAnalysis.requires_approval == False."""
    planner = _make_planner()

    with patch.object(
        planner, "determine_execution_strategy", return_value=ExecutionStrategy.PARALLEL
    ):
        result = planner.analyze_task(
            task_description="rename variable",
            modified_files=["organs/D-UI/widget.py"],
        )

    assert result.requires_approval is False


# ---------------------------------------------------------------------------
# Test 3: Rejected approval raises PermissionError
# ---------------------------------------------------------------------------


def test_analyze_task_raises_permission_error_on_rejected_approval():
    """When ApprovalRouter returns approved=False, analyze_task must raise PermissionError."""
    planner = _make_planner()

    rejected_router = _mock_rejected("human approval needed")

    with patch(
        "organs.D_Governance.organs.approval_router.ApprovalRouter",
        return_value=rejected_router,
    ):
        with patch.object(
            planner, "determine_execution_strategy", return_value=ExecutionStrategy.CAREFUL
        ):
            with pytest.raises(PermissionError, match="human approval needed"):
                planner.analyze_task(
                    task_description="risky production change",
                    modified_files=["nucleus/critical/core.py"],
                )


# ---------------------------------------------------------------------------
# Test 4: Approved task completes successfully
# ---------------------------------------------------------------------------


def test_analyze_task_succeeds_when_approval_granted():
    """When ApprovalRouter returns approved=True, analyze_task returns TaskAnalysis."""
    planner = _make_planner()

    approved_router = _mock_approved("req-grant")

    with patch(
        "organs.D_Governance.organs.approval_router.ApprovalRouter",
        return_value=approved_router,
    ):
        with patch.object(
            planner, "determine_execution_strategy", return_value=ExecutionStrategy.CAREFUL
        ):
            result = planner.analyze_task(
                task_description="careful migration",
                modified_files=["nucleus/db/schema.py"],
            )

    assert isinstance(result, TaskAnalysis)
    assert result.requires_approval is True
    approved_router.request_approval.assert_called_once()


# ---------------------------------------------------------------------------
# Test 5: TaskAnalysis.to_dict() includes requires_approval
# ---------------------------------------------------------------------------


def test_task_analysis_to_dict_includes_requires_approval():
    """TaskAnalysis.to_dict() must expose requires_approval for downstream consumers."""
    analysis = TaskAnalysis(
        risk_score=0.85,
        execution_strategy=ExecutionStrategy.CAREFUL.value,
        requires_approval=True,
    )
    d = analysis.to_dict()
    assert "requires_approval" in d
    assert d["requires_approval"] is True

    safe = TaskAnalysis(
        risk_score=0.1,
        execution_strategy=ExecutionStrategy.PARALLEL.value,
        requires_approval=False,
    )
    d2 = safe.to_dict()
    assert d2["requires_approval"] is False


# ---------------------------------------------------------------------------
# Test 6: Empty file list → no approval required (risk=0 → PARALLEL)
# ---------------------------------------------------------------------------


def test_analyze_task_empty_files_no_approval():
    """analyze_task with no modified files must not require approval."""
    planner = _make_planner()
    result = planner.analyze_task(
        task_description="noop task",
        modified_files=[],
    )
    assert result.requires_approval is False
    assert result.risk_score == 0.0
