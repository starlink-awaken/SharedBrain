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
# Test M9 Tenant ≡ Test
# 内涵 ≝ {Test, M9, Tenant}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM9Tenant)}
# 功能 ⊢ {Test_M9, M9_Tenant, Tenant_Init}
# =============================================================================

"""Tests for Workstream R: Enterprise EU Multi-Tenant Quota System (M9).

Test suite covering:
- Tenant.eu_available() basic math
- TenantManager.create_tenant() success + duplicate raises ValueError
- TenantManager.get_tenant() not-found raises KeyError
- TenantManager.deduct_eu() normal + quota exceeded raises QuotaExceededError
- TenantManager.reserve_eu() + release_reservation()
- TenantManager.reset_tenant_quota()
- TenantManager.update_quota()
- TenantManager.get_status_report() structure
- get_tenant_manager() singleton
- Thread safety (10 threads × 1 EU from 100 quota → used == 10)
- Tenant.utilization_pct() correct percentages
- Auto-reset after billing period
- Tenant.needs_reset() correctness
"""


import threading
import time

import pytest

from nucleus.Z_Spore.interfaces.tenant import (
    QuotaExceededError,
    Tenant,
    TenantManager,
    get_tenant_manager,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _mgr() -> TenantManager:
    """Return a fresh TenantManager for each test."""
    return TenantManager()


# ===========================================================================
# 1. Tenant.eu_available() — basic arithmetic
# ===========================================================================


class TestTenantEuAvailable:
    def test_full_quota_available_initially(self) -> None:
        t = Tenant(tenant_id="t1", name="Alpha", eu_quota=100.0)
        assert t.eu_available() == 100.0

    def test_available_after_partial_use(self) -> None:
        t = Tenant(tenant_id="t1", name="Alpha", eu_quota=100.0, eu_used=40.0)
        assert t.eu_available() == 60.0

    def test_available_never_negative(self) -> None:
        t = Tenant(tenant_id="t1", name="Alpha", eu_quota=10.0, eu_used=15.0)
        assert t.eu_available() == 0.0

    def test_reserved_reduces_available(self) -> None:
        t = Tenant(tenant_id="t1", name="Alpha", eu_quota=100.0, eu_used=10.0, eu_reserved=20.0)
        assert t.eu_available() == 70.0


# ===========================================================================
# 2. Tenant.utilization_pct()
# ===========================================================================


class TestUtilizationPct:
    def test_zero_used_is_zero_pct(self) -> None:
        t = Tenant(tenant_id="t1", name="A", eu_quota=200.0)
        assert t.utilization_pct() == 0.0

    def test_half_quota_is_50_pct(self) -> None:
        t = Tenant(tenant_id="t1", name="A", eu_quota=200.0, eu_used=100.0)
        assert t.utilization_pct() == 50.0

    def test_full_quota_is_100_pct(self) -> None:
        t = Tenant(tenant_id="t1", name="A", eu_quota=50.0, eu_used=50.0)
        assert t.utilization_pct() == 100.0

    def test_zero_quota_returns_zero(self) -> None:
        t = Tenant(tenant_id="t1", name="A", eu_quota=0.0)
        assert t.utilization_pct() == 0.0


# ===========================================================================
# 3. Tenant.needs_reset()
# ===========================================================================


class TestNeedsReset:
    def test_fresh_tenant_does_not_need_reset(self) -> None:
        t = Tenant(tenant_id="t1", name="A", eu_quota=100.0)
        assert t.needs_reset() is False

    def test_needs_reset_after_interval(self) -> None:
        t = Tenant(tenant_id="t1", name="A", eu_quota=100.0, reset_interval_s=0.01)
        time.sleep(0.05)
        assert t.needs_reset() is True


# ===========================================================================
# 4. TenantManager.create_tenant()
# ===========================================================================


class TestCreateTenant:
    def test_create_tenant_success(self) -> None:
        mgr = _mgr()
        tenant = mgr.create_tenant("acme", "ACME Corp", 500.0)
        assert tenant.tenant_id == "acme"
        assert tenant.name == "ACME Corp"
        assert tenant.eu_quota == 500.0
        assert tenant.eu_used == 0.0

    def test_create_duplicate_raises_value_error(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("dup", "Dup Corp", 100.0)
        with pytest.raises(ValueError, match="already exists"):
            mgr.create_tenant("dup", "Dup Corp 2", 200.0)

    def test_create_tenant_with_metadata(self) -> None:
        mgr = _mgr()
        tenant = mgr.create_tenant("meta", "Meta Corp", 100.0, metadata={"tier": "enterprise"})
        assert tenant.metadata == {"tier": "enterprise"}


# ===========================================================================
# 5. TenantManager.get_tenant()
# ===========================================================================


class TestGetTenant:
    def test_get_existing_tenant(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("x", "X Corp", 10.0)
        t = mgr.get_tenant("x")
        assert t.tenant_id == "x"

    def test_get_nonexistent_raises_key_error(self) -> None:
        mgr = _mgr()
        with pytest.raises(KeyError, match="not found"):
            mgr.get_tenant("ghost")


# ===========================================================================
# 6. TenantManager.deduct_eu()
# ===========================================================================


class TestDeductEu:
    def test_deduct_updates_eu_used(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("d1", "D1", 100.0)
        mgr.deduct_eu("d1", 30.0)
        assert mgr.get_tenant("d1").eu_used == pytest.approx(30.0)

    def test_deduct_exceeds_quota_raises(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("d2", "D2", 50.0)
        with pytest.raises(QuotaExceededError):
            mgr.deduct_eu("d2", 60.0)

    def test_deduct_exact_quota_succeeds(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("d3", "D3", 50.0)
        mgr.deduct_eu("d3", 50.0)
        assert mgr.get_tenant("d3").eu_available() == 0.0

    def test_deduct_unknown_tenant_raises_key_error(self) -> None:
        mgr = _mgr()
        with pytest.raises(KeyError):
            mgr.deduct_eu("nobody", 1.0)


# ===========================================================================
# 7. TenantManager.reserve_eu() + release_reservation()
# ===========================================================================


class TestReserveAndRelease:
    def test_reserve_reduces_available(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("r1", "R1", 100.0)
        mgr.reserve_eu("r1", 25.0)
        assert mgr.get_tenant("r1").eu_available() == pytest.approx(75.0)
        assert mgr.get_tenant("r1").eu_reserved == pytest.approx(25.0)

    def test_reserve_over_quota_raises(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("r2", "R2", 10.0)
        with pytest.raises(QuotaExceededError):
            mgr.reserve_eu("r2", 15.0)

    def test_release_full_reservation_no_charge(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("r3", "R3", 100.0)
        mgr.reserve_eu("r3", 20.0)
        mgr.release_reservation("r3", 20.0, consumed=0.0)
        t = mgr.get_tenant("r3")
        assert t.eu_reserved == 0.0
        assert t.eu_used == 0.0

    def test_release_partial_consumed(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("r4", "R4", 100.0)
        mgr.reserve_eu("r4", 20.0)
        mgr.release_reservation("r4", 20.0, consumed=12.5)
        t = mgr.get_tenant("r4")
        assert t.eu_reserved == 0.0
        assert t.eu_used == pytest.approx(12.5)

    def test_release_caps_consumed_at_amount(self) -> None:
        """consumed > amount should still charge at most amount."""
        mgr = _mgr()
        mgr.create_tenant("r5", "R5", 100.0)
        mgr.reserve_eu("r5", 10.0)
        mgr.release_reservation("r5", 10.0, consumed=99.0)
        t = mgr.get_tenant("r5")
        assert t.eu_used == pytest.approx(10.0)


# ===========================================================================
# 8. TenantManager.reset_tenant_quota()
# ===========================================================================


class TestResetTenantQuota:
    def test_reset_clears_used_and_reserved(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("reset1", "Reset1", 100.0)
        mgr.deduct_eu("reset1", 50.0)
        mgr.reserve_eu("reset1", 10.0)
        mgr.reset_tenant_quota("reset1")
        t = mgr.get_tenant("reset1")
        assert t.eu_used == 0.0
        assert t.eu_reserved == 0.0

    def test_reset_unknown_raises_key_error(self) -> None:
        mgr = _mgr()
        with pytest.raises(KeyError):
            mgr.reset_tenant_quota("phantom")


# ===========================================================================
# 9. TenantManager.update_quota()
# ===========================================================================


class TestUpdateQuota:
    def test_update_quota_changes_ceiling(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("uq1", "UQ1", 100.0)
        mgr.update_quota("uq1", 250.0)
        assert mgr.get_tenant("uq1").eu_quota == 250.0

    def test_update_quota_unknown_raises(self) -> None:
        mgr = _mgr()
        with pytest.raises(KeyError):
            mgr.update_quota("nobody", 100.0)


# ===========================================================================
# 10. TenantManager.get_status_report()
# ===========================================================================


class TestGetStatusReport:
    def test_empty_manager_returns_empty_list(self) -> None:
        mgr = _mgr()
        assert mgr.get_status_report() == []

    def test_report_contains_required_keys(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("rep1", "Rep1", 200.0)
        mgr.deduct_eu("rep1", 50.0)
        report = mgr.get_status_report()
        assert len(report) == 1
        row = report[0]
        expected_keys = {
            "tenant_id",
            "name",
            "eu_quota",
            "eu_used",
            "eu_available",
            "utilization_pct",
        }
        assert expected_keys == set(row.keys())

    def test_report_values_are_correct(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("rep2", "Rep2", 400.0)
        mgr.deduct_eu("rep2", 100.0)
        row = mgr.get_status_report()[0]
        assert row["eu_quota"] == 400.0
        assert row["eu_used"] == pytest.approx(100.0)
        assert row["eu_available"] == pytest.approx(300.0)
        assert row["utilization_pct"] == pytest.approx(25.0)


# ===========================================================================
# 11. get_tenant_manager() — singleton
# ===========================================================================


class TestGetTenantManagerSingleton:
    def test_returns_same_instance(self) -> None:
        mgr_a = get_tenant_manager()
        mgr_b = get_tenant_manager()
        assert mgr_a is mgr_b


# ===========================================================================
# 12. Thread safety — 10 threads each deduct 1 EU → eu_used == 10
# ===========================================================================


class TestThreadSafety:
    def test_concurrent_deductions_are_consistent(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("ts1", "TS1", 100.0)
        errors: list[Exception] = []

        def deduct() -> None:
            try:
                mgr.deduct_eu("ts1", 1.0)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=deduct) for _ in range(10)]
        for th in threads:
            th.start()
        for th in threads:
            th.join()

        assert errors == [], f"Unexpected errors: {errors}"
        assert mgr.get_tenant("ts1").eu_used == pytest.approx(10.0)


# ===========================================================================
# 13. Auto-reset after billing period
# ===========================================================================


class TestAutoReset:
    def test_auto_reset_clears_usage_after_interval(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("ar1", "AR1", 100.0, reset_interval_s=0.01)
        mgr.deduct_eu("ar1", 50.0)
        assert mgr.get_tenant("ar1").eu_used == pytest.approx(50.0)
        time.sleep(0.05)
        # next operation triggers auto-reset
        mgr.deduct_eu("ar1", 5.0)
        assert mgr.get_tenant("ar1").eu_used == pytest.approx(5.0)

    def test_auto_reset_allows_full_quota_again(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("ar2", "AR2", 100.0, reset_interval_s=0.01)
        mgr.deduct_eu("ar2", 99.0)
        time.sleep(0.05)
        # after reset the full quota should be available again
        mgr.deduct_eu("ar2", 100.0)
        assert mgr.get_tenant("ar2").eu_used == pytest.approx(100.0)


# ===========================================================================
# 14. list_tenants()
# ===========================================================================


class TestListTenants:
    def test_list_returns_all_tenants(self) -> None:
        mgr = _mgr()
        mgr.create_tenant("lt1", "LT1", 10.0)
        mgr.create_tenant("lt2", "LT2", 20.0)
        tenants = mgr.list_tenants()
        ids = {t.tenant_id for t in tenants}
        assert ids == {"lt1", "lt2"}
