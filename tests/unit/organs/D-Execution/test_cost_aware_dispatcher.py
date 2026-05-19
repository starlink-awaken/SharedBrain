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
# Test Cost Aware Dispatcher ≡ Test
# 内涵 ≝ {Test, Cost, Aware, Dispatcher}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestCostAwareDispatcher)}
# 功能 ⊢ {Test_Cost, Cost_Aware, Aware_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from unittest.mock import MagicMock

from organs.D_Execution.organs.engine.cost_aware_dispatcher import (
    CostAwareDispatcher,
)
from organs.D_Execution.organs.engine.task_store import TaskRecord


def _make_task(
    task_id: str = "t-1",
    role_id: str = "role-analyst",
    task_type: str = "shell",
    estimated_eu: float = 2.0,
) -> TaskRecord:
    return TaskRecord(
        task_id=task_id,
        intent='{"type": "shell"}',
        role_id=role_id,
        task_type=task_type,
        estimated_eu=estimated_eu,
    )


def _mock_economy(
    remaining: float = 100.0,
    cheapest: str | None = "w-B",
    charge_ok: bool = True,
) -> MagicMock:
    eco = MagicMock()
    eco.get_budget_status.return_value = {
        "allocated": remaining,
        "spent": 0.0,
        "remaining": remaining,
        "reputation_score": 1.0,
    }
    eco.get_cheapest_worker.return_value = cheapest
    eco.charge_task.return_value = charge_ok
    return eco


class TestDispatchSelectsCheapest:
    """3 workers at different costs — cheapest wins."""

    def test_selects_cheapest(self) -> None:
        eco = _mock_economy(remaining=100.0, cheapest="w-B")
        dispatcher = CostAwareDispatcher(economy=eco)
        task = _make_task()

        result = dispatcher.dispatch(task, ["w-A", "w-B", "w-C"])

        assert result == "w-B"
        eco.get_cheapest_worker.assert_called_once_with("shell", ["w-A", "w-B", "w-C"])


class TestDispatchBudgetCheck:
    """Reject dispatch when role budget is insufficient."""

    def test_insufficient_budget_returns_none(self) -> None:
        eco = _mock_economy(remaining=0.5)
        dispatcher = CostAwareDispatcher(economy=eco)
        task = _make_task(estimated_eu=2.0)

        result = dispatcher.dispatch(task, ["w-A"])

        assert result is None
        eco.charge_task.assert_not_called()

    def test_exact_budget_allows_dispatch(self) -> None:
        eco = _mock_economy(remaining=2.0, cheapest="w-A")
        dispatcher = CostAwareDispatcher(economy=eco)
        task = _make_task(estimated_eu=2.0)

        result = dispatcher.dispatch(task, ["w-A"])

        assert result == "w-A"


class TestDispatchChargesEU:
    """Verify EU is deducted after dispatch."""

    def test_charge_called_with_correct_args(self) -> None:
        eco = _mock_economy(remaining=10.0, cheapest="w-X")
        dispatcher = CostAwareDispatcher(economy=eco)
        task = _make_task(task_id="t-42", role_id="role-eng", estimated_eu=3.5)

        result = dispatcher.dispatch(task, ["w-X", "w-Y"])

        assert result == "w-X"
        eco.charge_task.assert_called_once_with("role-eng", "t-42", 3.5)

    def test_charge_failure_returns_none(self) -> None:
        eco = _mock_economy(remaining=10.0, cheapest="w-X", charge_ok=False)
        dispatcher = CostAwareDispatcher(economy=eco)
        task = _make_task()

        result = dispatcher.dispatch(task, ["w-X"])

        assert result is None


class TestReportOutcomeUpdatesReputation:
    """Verify reputation updates on success and failure."""

    def test_success_outcome(self) -> None:
        eco = _mock_economy()
        dispatcher = CostAwareDispatcher(economy=eco)
        task = _make_task()

        dispatcher.report_outcome(task, "w-A", success=True, actual_eu=1.5)

        eco.record_task_outcome.assert_called_once_with("w-A", True, 1.5)

    def test_failure_outcome(self) -> None:
        eco = _mock_economy()
        dispatcher = CostAwareDispatcher(economy=eco)
        task = _make_task()

        dispatcher.report_outcome(task, "w-A", success=False, actual_eu=0.5)

        eco.record_task_outcome.assert_called_once_with("w-A", False, 0.5)


class TestDispatchNoEconomy:
    """Graceful degradation when economy is None — round-robin."""

    def test_round_robin_without_economy(self) -> None:
        dispatcher = CostAwareDispatcher(economy=None)
        task = _make_task()
        candidates = ["w-A", "w-B", "w-C"]

        results = [dispatcher.dispatch(task, candidates) for _ in range(6)]

        assert results == ["w-A", "w-B", "w-C", "w-A", "w-B", "w-C"]

    def test_empty_candidates_returns_none(self) -> None:
        dispatcher = CostAwareDispatcher(economy=None)
        task = _make_task()

        assert dispatcher.dispatch(task, []) is None

    def test_report_outcome_no_economy_is_noop(self) -> None:
        dispatcher = CostAwareDispatcher(economy=None)
        task = _make_task()
        # Should not raise
        dispatcher.report_outcome(task, "w-A", success=True, actual_eu=1.0)
