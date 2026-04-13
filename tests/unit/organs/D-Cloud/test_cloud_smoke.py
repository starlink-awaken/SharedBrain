"""Smoke tests for D-Cloud domain."""
from __future__ import annotations


class TestBillingModels:
    def test_resource_type_enum(self):
        from organs.D_Cloud.organs.billing.models import ResourceType

        assert ResourceType.COMPUTE == "compute"
        assert ResourceType.STORAGE == "storage"
        assert ResourceType.API == "api"

    def test_bill_status_enum(self):
        from organs.D_Cloud.organs.billing.models import BillStatus

        assert BillStatus.DRAFT == "draft"
        assert BillStatus.PAID == "paid"

    def test_tier_type_enum(self):
        from organs.D_Cloud.organs.billing.models import TierType

        assert len(list(TierType)) >= 3
        assert TierType.FREE == "free"

    def test_usage_record_creation(self):
        from organs.D_Cloud.organs.billing.models import ResourceType, UsageRecord

        record = UsageRecord(
            tenant_id="t1",
            resource_type=ResourceType.COMPUTE,
            quantity=10.0,
            unit="hours",
        )
        assert record.tenant_id == "t1"
        assert record.quantity == 10.0
        assert record.resource_type == ResourceType.COMPUTE

    def test_pricing_tier_creation(self):
        from decimal import Decimal

        from organs.D_Cloud.organs.billing.models import PricingTier

        tier = PricingTier(
            name="free",
            monthly_cost=Decimal("0"),
            included_compute_hours=10.0,
            included_storage_gb=1.0,
            included_api_calls=1000,
            overage_compute_per_hour=Decimal("0.10"),
            overage_storage_per_gb=Decimal("0.05"),
            overage_api_per_1000=Decimal("0.01"),
        )
        assert tier.name == "free"
        assert tier.monthly_cost == Decimal("0")


class TestTenantModels:
    def test_tenant_tier_enum(self):
        from organs.D_Cloud.organs.tenant.models import TenantTier

        assert hasattr(TenantTier, "FREE")
        assert hasattr(TenantTier, "PRO")
        assert hasattr(TenantTier, "ENTERPRISE")

    def test_resource_quota_creation(self):
        from organs.D_Cloud.organs.tenant.models import ResourceQuota

        q = ResourceQuota()
        assert q is not None
        assert hasattr(q, "max_workers")
        assert hasattr(q, "max_storage_gb")

    def test_resource_quota_for_tier(self):
        from organs.D_Cloud.organs.tenant.models import ResourceQuota, TenantTier

        q = ResourceQuota.for_tier(TenantTier.FREE)
        assert q is not None
        assert isinstance(q, ResourceQuota)

    def test_tenant_creation(self):
        from organs.D_Cloud.organs.tenant.models import ResourceQuota, Tenant, TenantTier

        t = Tenant(
            tenant_id="t1",
            name="Test",
            tier=TenantTier.FREE,
            quota=ResourceQuota.for_tier(TenantTier.FREE),
        )
        assert t.tenant_id == "t1"
        assert t.name == "Test"
        assert t.tier == TenantTier.FREE

    def test_tenant_to_dict(self):
        from organs.D_Cloud.organs.tenant.models import ResourceQuota, Tenant, TenantTier

        t = Tenant(
            tenant_id="t1",
            name="Test",
            tier=TenantTier.FREE,
            quota=ResourceQuota.for_tier(TenantTier.FREE),
        )
        d = t.to_dict()
        assert isinstance(d, dict)
        assert d["tenant_id"] == "t1"
