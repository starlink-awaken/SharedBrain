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
# Test Eu Preflight Gate ≡ Test
# 内涵 ≝ {Test, Eu, Preflight, Gate}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestEuPreflightGate)}
# 功能 ⊢ {Test_Eu, Eu_Preflight, Preflight_Init}
# =============================================================================

from unittest.mock import MagicMock

from organs.D_Execution.organs.engine.cost_aware_dispatcher import CostAwareDispatcher
from organs.D_Execution.organs.engine.task_store import TaskRecord


def _make_task(task_id="t-1", role_id="role-executor", estimated_eu=50.0):
    return TaskRecord(
        task_id=task_id,
        intent="{}",
        role_id=role_id,
        task_type="code.write",
        estimated_eu=estimated_eu
    )

def test_dispatch_rejects_starved_worker():
    # Setup mock economy
    eco = MagicMock()
    # Sufficient role budget
    eco.get_budget_status.return_value = {"remaining": 1000.0}
    # Worker is cheapest
    eco.get_cheapest_worker.return_value = "Starved-Worker"
    # BUT worker has 0 balance (new check we want to implement)
    eco.get_worker_balance.return_value = 0.0

    dispatcher = CostAwareDispatcher(economy=eco)
    task = _make_task()

    # Execution
    result = dispatcher.dispatch(task, ["Starved-Worker"])

    # Verification: Should be None because worker is starved
    assert result is None
    eco.charge_task.assert_not_called()

def test_dispatch_accepts_fueled_worker():
    # Setup mock economy
    eco = MagicMock()
    eco.get_budget_status.return_value = {"remaining": 1000.0}
    eco.get_cheapest_worker.return_value = "Fueled-Worker"
    eco.get_worker_balance.return_value = 100.0
    eco.charge_task.return_value = True

    dispatcher = CostAwareDispatcher(economy=eco)
    task = _make_task(estimated_eu=50.0)

    # Execution
    result = dispatcher.dispatch(task, ["Fueled-Worker"])

    # Verification
    assert result == "Fueled-Worker"
    eco.charge_task.assert_called_once()
