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
# Test Cloud Tenant Billing ≡ Test
# 内涵 ≝ {Test, Cloud, Tenant, Billing}
# 外延 ≝ {e | e ∈ D-Cloud ∧ implements(e, TestCloudTenantBilling)}
# 功能 ⊢ {Test_Cloud, Cloud_Tenant, Tenant_Init}
# =============================================================================

# ---
# domain: D-Cloud
# layer: test
# status: active
# ---
"""Unit tests for D-Cloud tenant management and billing/pricing subsystems."""

import asyncio
from decimal import Decimal

import pytest

from organs.D_Cloud.organs.billing.pricing import PricingModel
from organs.D_Cloud.organs.tenant.models import ResourceQuota, Tenant, TenantTier
from organs.D_Cloud.organs.tenant.quota_enforcer import QuotaEnforcer

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _run(coro):
    return asyncio.run(coro)


# ---------------------------------------------------------------------------
# PricingModel (pure, no I/O)
# ---------------------------------------------------------------------------

class TestPricingModel:
    def test_get_tier_config_free(self):
        cfg = PricingModel.get_tier_config("free")
        assert cfg["monthly_cost"] == Decimal("0")
        assert cfg["included_compute_hours"] == 10

    def test_get_tier_config_pro(self):
        cfg = PricingModel.get_tier_config("pro")
        assert cfg["monthly_cost"] == Decimal("49")

    def test_get_tier_config_enterprise(self):
        cfg = PricingModel.get_tier_config("enterprise")
        assert cfg["monthly_cost"] == Decimal("499")

    def test_get_tier_config_invalid_raises(self):
        with pytest.raises(ValueError, match="Invalid tier"):
            PricingModel.get_tier_config("galaxy")

    def test_get_available_tiers(self):
        tiers = PricingModel.get_available_tiers()
        # returns list of dicts with 'name' key containing TierType
        tier_names = [t["name"].value if hasattr(t["name"], "value") else t["name"] for t in tiers]
        assert "free" in tier_names
        assert "pro" in tier_names
        assert "enterprise" in tier_names

    def test_calculate_cost_within_quota_is_base(self):
        """Usage within included quota → only base monthly cost."""
        from organs.D_Cloud.organs.billing.models import UsageReport
        usage = UsageReport(
            tenant_id="t1",
            period_start="2026-01-01",
            period_end="2026-01-31",
            compute_hours=5,
            storage_gb=0.5,
            api_calls=500,
        )
        bill = PricingModel.calculate_cost("free", usage)
        assert bill.total_cost == Decimal("0")

    def test_calculate_overage_preview_pro(self):
        """Overage preview returns dict."""
        from organs.D_Cloud.organs.billing.models import UsageReport
        usage = UsageReport(
            tenant_id="t2",
            period_start="2026-01-01",
            period_end="2026-01-31",
            compute_hours=200,
            storage_gb=15,
            api_calls=15000,
        )
        preview = PricingModel.calculate_overage_preview("pro", usage)
        assert isinstance(preview, dict)
        assert len(preview) > 0

    def test_recommend_tier_low_usage_free(self):
        from organs.D_Cloud.organs.billing.models import UsageReport
        low = UsageReport(
            tenant_id="t3",
            period_start="2026-01-01",
            period_end="2026-01-31",
            compute_hours=5,
            storage_gb=0.5,
            api_calls=100,
        )
        tier = PricingModel.recommend_tier(low)
        # returns TierType enum; value should be "free"
        tier_val = tier.value if hasattr(tier, "value") else tier
        assert tier_val == "free"


# ---------------------------------------------------------------------------
# Tenant model (data class, pure)
# ---------------------------------------------------------------------------

class TestTenantModel:
    def test_create_tenant_basic(self):
        quota = ResourceQuota.for_tier(TenantTier.FREE)
        t = Tenant(
            tenant_id="ten-001",
            name="TestCorp",
            tier=TenantTier.FREE,
            quota=quota,
        )
        assert t.tenant_id == "ten-001"
        assert t.name == "TestCorp"
        assert t.is_active is True

    def test_tenant_to_dict_roundtrip(self):
        quota = ResourceQuota.for_tier(TenantTier.PRO)
        t = Tenant(
            tenant_id="ten-002",
            name="ProCorp",
            tier=TenantTier.PRO,
            quota=quota,
        )
        d = t.to_dict()
        assert d["tenant_id"] == "ten-002"
        # tier is stored as its string value
        tier_val = d["tier"].value if hasattr(d["tier"], "value") else d["tier"]
        assert tier_val == "pro"

    def test_resource_quota_for_tier_free(self):
        q = ResourceQuota.for_tier(TenantTier.FREE)
        assert q.max_workers > 0
        assert q.max_storage_gb > 0

    def test_resource_quota_for_tier_enterprise_exceeds_free(self):
        free = ResourceQuota.for_tier(TenantTier.FREE)
        ent = ResourceQuota.for_tier(TenantTier.ENTERPRISE)
        assert ent.max_workers > free.max_workers
        assert ent.max_storage_gb > free.max_storage_gb


# ---------------------------------------------------------------------------
# TenantManager (async, uses SQLite — use tmp_path)
# ---------------------------------------------------------------------------

class TestTenantManager:
    def _make_manager(self, tmp_path):
        from organs.D_Cloud.organs.tenant.manager import TenantManager
        return TenantManager(db_path=str(tmp_path / "tenants.db"))

    def test_create_and_get_tenant(self, tmp_path):
        mgr = self._make_manager(tmp_path)

        async def run():
            await mgr.initialize()
            t = await mgr.create_tenant(
                name="Alpha",
                tier=TenantTier.FREE,
            )
            assert t.name == "Alpha"
            fetched = await mgr.get_tenant(t.tenant_id)
            assert fetched is not None
            assert fetched.name == "Alpha"

        _run(run())


class TestQuotaEnforcer:
    def _make_manager(self, tmp_path):
        from organs.D_Cloud.organs.tenant.manager import TenantManager
        return TenantManager(db_path=str(tmp_path / "tenants.db"))

    def test_inactive_tenant_cannot_consume_compute_quota(self, tmp_path):
        manager = self._make_manager(tmp_path)

        async def run():
            await manager.initialize()
            tenant = await manager.create_tenant(name="Suspended", tier=TenantTier.FREE)
            await manager.update_tenant(tenant.tenant_id, is_active=False)

            enforcer = QuotaEnforcer(tenant_manager=manager)

            assert await enforcer.check_compute_quota(tenant.tenant_id, requested=1) is False

        _run(run())

    def test_list_tenants_empty(self, tmp_path):
        mgr = self._make_manager(tmp_path)

        async def run():
            await mgr.initialize()
            tenants = await mgr.list_tenants()
            assert tenants == []

        _run(run())

    def test_delete_tenant(self, tmp_path):
        mgr = self._make_manager(tmp_path)

        async def run():
            await mgr.initialize()
            t = await mgr.create_tenant(name="ToDelete", tier=TenantTier.FREE)
            deleted = await mgr.delete_tenant(t.tenant_id)
            assert deleted is True
            assert await mgr.get_tenant(t.tenant_id) is None

        _run(run())

    def test_exists_after_create(self, tmp_path):
        mgr = self._make_manager(tmp_path)

        async def run():
            await mgr.initialize()
            t = await mgr.create_tenant(name="Exist", tier=TenantTier.PRO)
            assert await mgr.exists(t.tenant_id) is True
            assert await mgr.exists("nonexistent-id") is False

        _run(run())

    def test_count(self, tmp_path):
        mgr = self._make_manager(tmp_path)

        async def run():
            await mgr.initialize()
            await mgr.create_tenant(name="A", tier=TenantTier.FREE)
            await mgr.create_tenant(name="B", tier=TenantTier.FREE)
            total = await mgr.count()
            assert total == 2

        _run(run())
