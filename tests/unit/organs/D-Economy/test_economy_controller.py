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
# Test Economy Controller ≡ Test
# 内涵 ≝ {Test, Economy, Controller}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestEconomyController)}
# 功能 ⊢ {Test_Economy, Economy_Controller, Controller_Init}
# =============================================================================

# ---
# domain: D-Economy
# layer: organ
# status: active
# ---
"""Tests for EconomyController resource pool manager."""


import pytest

from organs.D_Economy.organs.economy_controller import EconomyController


@pytest.fixture
def ctrl():
    """Fresh in-memory EconomyController per test."""
    c = EconomyController(db_path=":memory:")
    yield c
    c.close()


# ------------------------------------------------------------------
# Budget allocation
# ------------------------------------------------------------------


class TestAllocateBudget:
    def test_allocate_budget(self, ctrl: EconomyController):
        """Allocate 100 EU, verify balance."""
        assert ctrl.allocate_budget("role-a", 100.0) is True
        status = ctrl.get_budget_status("role-a")
        assert status["allocated"] == 100.0
        assert status["remaining"] == 100.0

    def test_allocate_budget_incremental(self, ctrl: EconomyController):
        """Multiple allocations accumulate."""
        ctrl.allocate_budget("role-a", 50.0)
        ctrl.allocate_budget("role-a", 30.0)
        status = ctrl.get_budget_status("role-a")
        assert status["allocated"] == 80.0

    def test_allocate_budget_zero_rejected(self, ctrl: EconomyController):
        assert ctrl.allocate_budget("role-a", 0.0) is False

    def test_allocate_budget_negative_rejected(self, ctrl: EconomyController):
        assert ctrl.allocate_budget("role-a", -10.0) is False


# ------------------------------------------------------------------
# Task charging
# ------------------------------------------------------------------


class TestChargeTask:
    def test_charge_task(self, ctrl: EconomyController):
        """Charge 20 EU, remaining = 80."""
        ctrl.allocate_budget("role-a", 100.0)
        assert ctrl.charge_task("role-a", "task-1", 20.0) is True
        status = ctrl.get_budget_status("role-a")
        assert status["spent"] == 20.0
        assert status["remaining"] == 80.0

    def test_overdraft_prevention(self, ctrl: EconomyController):
        """Try to charge more than balance → rejected."""
        ctrl.allocate_budget("role-a", 50.0)
        assert ctrl.charge_task("role-a", "task-big", 60.0) is False
        status = ctrl.get_budget_status("role-a")
        assert status["remaining"] == 50.0

    def test_charge_unknown_role(self, ctrl: EconomyController):
        """Charging a role with no budget fails."""
        assert ctrl.charge_task("role-ghost", "task-x", 10.0) is False

    def test_charge_zero_rejected(self, ctrl: EconomyController):
        ctrl.allocate_budget("role-a", 100.0)
        assert ctrl.charge_task("role-a", "task-z", 0.0) is False


# ------------------------------------------------------------------
# Cheapest worker selection
# ------------------------------------------------------------------


class TestCheapestWorker:
    def test_cheapest_worker(self, ctrl: EconomyController):
        """3 workers with different costs → select cheapest."""
        ctrl.set_worker_cost("w-alpha", 5.0)
        ctrl.set_worker_cost("w-beta", 2.0)
        ctrl.set_worker_cost("w-gamma", 8.0)
        result = ctrl.get_cheapest_worker("code-review", ["w-alpha", "w-beta", "w-gamma"])
        assert result == "w-beta"

    def test_cheapest_worker_empty_candidates(self, ctrl: EconomyController):
        assert ctrl.get_cheapest_worker("code-review", []) is None

    def test_cheapest_worker_unregistered_default_cost(self, ctrl: EconomyController):
        """Unknown workers default to cost 1.0."""
        ctrl.set_worker_cost("w-expensive", 5.0)
        result = ctrl.get_cheapest_worker("build", ["w-expensive", "w-unknown"])
        assert result == "w-unknown"


# ------------------------------------------------------------------
# Reputation updates
# ------------------------------------------------------------------


class TestReputationUpdate:
    def test_reputation_update(self, ctrl: EconomyController):
        """Success increases score, failure decreases."""
        ctrl.record_task_outcome("worker-1", success=True, eu_spent=10.0)
        score_after_success = ctrl.get_budget_status("worker-1")["reputation_score"]

        ctrl.record_task_outcome("worker-1", success=False, eu_spent=5.0)
        score_after_failure = ctrl.get_budget_status("worker-1")["reputation_score"]

        assert score_after_failure < score_after_success


# ------------------------------------------------------------------
# Budget status
# ------------------------------------------------------------------


class TestBudgetStatus:
    def test_budget_status(self, ctrl: EconomyController):
        """Verify full status dict keys and values."""
        ctrl.allocate_budget("role-b", 200.0)
        ctrl.charge_task("role-b", "t-1", 50.0)
        status = ctrl.get_budget_status("role-b")
        assert set(status.keys()) == {
            "allocated",
            "spent",
            "remaining",
            "reputation_score",
        }
        assert status["allocated"] == 200.0
        assert status["spent"] == 50.0
        assert status["remaining"] == 150.0
        assert isinstance(status["reputation_score"], float)

    def test_budget_status_unknown_role(self, ctrl: EconomyController):
        """Unknown role returns zeroed budget with default reputation."""
        status = ctrl.get_budget_status("role-unknown")
        assert status["allocated"] == 0.0
        assert status["remaining"] == 0.0
        assert status["reputation_score"] == 0.5  # default


# ------------------------------------------------------------------
# Health check
# ------------------------------------------------------------------


class TestHealthCheck:
    def test_health_check(self, ctrl: EconomyController):
        """Returns valid health status."""
        h = ctrl.health_check()
        assert h["status"] in ("healthy", "degraded")
        assert "energy_ledger" in h
        assert "reputation_ledger" in h
        assert "global_balance" in h
        assert isinstance(h["timestamp"], float)
        assert h["energy_ledger"] is True
        assert h["reputation_ledger"] is True

    def test_validate_internal_state(self, ctrl: EconomyController):
        assert ctrl.validate_internal_state() is True
