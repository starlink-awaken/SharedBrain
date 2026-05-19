"""
---
Type: TestBilling
Layer: L3
Domain: D-Cloud
Status: ACTIVE
Updated: "2026-03-31"
Authority: 2
Compiled-From: []
Keywords: [test, billing, unit-test, pytest]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Billing ≡ Test
# 内涵 ≝ {Test, Billing}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBilling)}
# 功能 ⊢ {Test_Billing, Init_Test, Validate_Billing}
# =============================================================================

"""计费系统单元测试

测试使用量追踪、定价模型、账单生成功能
"""


# 确保能导入 billing 模块
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from organs.D_Cloud.organs.billing.bill_generator import BillGenerator
from organs.D_Cloud.organs.billing.models import BillStatus, ResourceType, TierType, UsageReport
from organs.D_Cloud.organs.billing.pricing import PricingModel
from organs.D_Cloud.organs.billing.usage_tracker import UsageTracker


class TestUsageTracker:
    """使用量追踪器测试"""

    @pytest.fixture
    async def tracker(self, tmp_path):
        """创建临时使用量追踪器"""
        db_path = tmp_path / "test_usage.db"
        tracker = UsageTracker(str(db_path))
        yield tracker
        tracker.close()

    @pytest.mark.asyncio
    async def test_track_compute_time(self, tmp_path):
        """测试计算时间追踪"""
        db_path = tmp_path / "test_usage.db"
        tracker = UsageTracker(str(db_path))

        record = await tracker.track_compute_time(
            tenant_id="tenant_001",
            duration_ms=3600000,  # 1小时
            worker_type="gpu"
        )

        assert record.tenant_id == "tenant_001"
        assert record.resource_type == ResourceType.COMPUTE
        assert record.quantity == 1.0  # 1小时
        assert record.unit == "hours"
        assert record.metadata["worker_type"] == "gpu"
        assert record.metadata["duration_ms"] == 3600000

        tracker.close()

    @pytest.mark.asyncio
    async def test_track_storage(self, tmp_path):
        """测试存储使用追踪"""
        db_path = tmp_path / "test_usage.db"
        tracker = UsageTracker(str(db_path))

        record = await tracker.track_storage(
            tenant_id="tenant_001",
            bytes_used=1073741824,  # 1GB
            storage_type="premium"
        )

        assert record.tenant_id == "tenant_001"
        assert record.resource_type == ResourceType.STORAGE
        assert record.quantity == 1.0  # 1GB
        assert record.unit == "gb"
        assert record.metadata["storage_type"] == "premium"

        tracker.close()

    @pytest.mark.asyncio
    async def test_track_api_calls(self, tmp_path):
        """测试API调用追踪"""
        db_path = tmp_path / "test_usage.db"
        tracker = UsageTracker(str(db_path))

        record = await tracker.track_api_calls(
            tenant_id="tenant_001",
            endpoint="/api/v1/agents",
            count=100
        )

        assert record.tenant_id == "tenant_001"
        assert record.resource_type == ResourceType.API
        assert record.quantity == 100.0
        assert record.unit == "calls"
        assert record.metadata["endpoint"] == "/api/v1/agents"
        assert record.metadata["count"] == 100

        tracker.close()

    @pytest.mark.asyncio
    async def test_get_usage_report(self, tmp_path):
        """测试使用报告获取"""
        db_path = tmp_path / "test_usage.db"
        tracker = UsageTracker(str(db_path))

        # 记录一些使用数据
        await tracker.track_compute_time("tenant_002", 7200000)  # 2小时
        await tracker.track_storage("tenant_002", 2147483648)    # 2GB
        await tracker.track_api_calls("tenant_002", "/api/v1/tasks", 500)

        # 获取报告
        start_date = datetime.now(UTC) - timedelta(days=1)
        end_date = datetime.now(UTC) + timedelta(days=1)

        report = await tracker.get_usage_report(
            tenant_id="tenant_002",
            start_date=start_date,
            end_date=end_date
        )

        assert report.tenant_id == "tenant_002"
        assert report.compute_hours == 2.0
        assert report.storage_gb == 2.0
        assert report.api_calls == 500
        assert len(report.breakdown) == 3

        tracker.close()

    @pytest.mark.asyncio
    async def test_get_usage_summary(self, tmp_path):
        """测试使用摘要获取"""
        db_path = tmp_path / "test_usage.db"
        tracker = UsageTracker(str(db_path))

        await tracker.track_compute_time("tenant_003", 3600000)

        summary = await tracker.get_usage_summary("tenant_003", days=30)

        assert summary["tenant_id"] == "tenant_003"
        assert summary["compute_hours"] == 1.0
        assert summary["period_days"] == 30

        tracker.close()


class TestPricingModel:
    """定价模型测试"""

    def test_get_tier_config(self):
        """测试获取套餐配置"""
        config = PricingModel.get_tier_config(TierType.FREE)

        assert config["monthly_cost"] == Decimal("0")
        assert config["included_compute_hours"] == 10
        assert config["included_storage_gb"] == 1

        config = PricingModel.get_tier_config(TierType.PRO)
        assert config["monthly_cost"] == Decimal("49")

    def test_get_tier_config_invalid(self):
        """测试无效套餐类型"""
        with pytest.raises(ValueError):
            PricingModel.get_tier_config("invalid_tier")

    def test_calculate_cost_free_tier_no_overage(self):
        """测试免费套餐无超额"""
        usage = UsageReport(
            tenant_id="tenant_001",
            period_start=datetime(2026, 3, 1),
            period_end=datetime(2026, 3, 31),
            compute_hours=5.0,
            storage_gb=0.5,
            api_calls=500
        )

        bill = PricingModel.calculate_cost(TierType.FREE, usage)

        assert bill.tier == TierType.FREE
        assert bill.base_cost == Decimal("0")
        assert bill.overage_cost == Decimal("0")
        assert bill.total_cost == Decimal("0")

    def test_calculate_cost_free_tier_with_overage(self):
        """测试免费套餐有超额"""
        usage = UsageReport(
            tenant_id="tenant_001",
            period_start=datetime(2026, 3, 1),
            period_end=datetime(2026, 3, 31),
            compute_hours=15.0,  # 超额 5 小时
            storage_gb=2.0,      # 超额 1 GB
            api_calls=1500       # 超额 500 次
        )

        bill = PricingModel.calculate_cost(TierType.FREE, usage)

        # 计算超额费用
        # 计算: 5 * 0.50 = 2.50
        # 存储: 1 * 0.10 = 0.10
        # API: 0.5 * 0.50 = 0.25
        # 总计: 2.50 + 0.10 + 0.25 = 2.85

        assert bill.base_cost == Decimal("0")
        assert bill.overage_cost == Decimal("2.85")
        assert bill.total_cost == Decimal("2.85")

    def test_calculate_cost_pro_tier(self):
        """测试专业套餐"""
        usage = UsageReport(
            tenant_id="tenant_001",
            period_start=datetime(2026, 3, 1),
            period_end=datetime(2026, 3, 31),
            compute_hours=120.0,  # 超额 20 小时
            storage_gb=15.0,      # 超额 5 GB
            api_calls=12000       # 超额 2000 次
        )

        bill = PricingModel.calculate_cost(TierType.PRO, usage)

        assert bill.base_cost == Decimal("49")
        # 计算: 20 * 0.30 = 6.00
        # 存储: 5 * 0.08 = 0.40
        # API: 2 * 0.30 = 0.60
        # 超额总计: 6.00 + 0.40 + 0.60 = 7.00
        assert bill.overage_cost == Decimal("7.00")
        assert bill.total_cost == Decimal("56.00")

    def test_calculate_overage_preview(self):
        """测试超额费用预览"""
        usage = UsageReport(
            tenant_id="tenant_001",
            period_start=datetime(2026, 3, 1),
            period_end=datetime(2026, 3, 31),
            compute_hours=20.0,
            storage_gb=5.0,
            api_calls=5000
        )

        preview = PricingModel.calculate_overage_preview(TierType.FREE, usage)

        assert preview["tier"] == TierType.FREE
        assert preview["compute"]["overage"] == 10.0
        assert preview["storage"]["overage"] == 4.0
        assert preview["api"]["overage"] == 4000

    def test_get_available_tiers(self):
        """测试获取所有套餐"""
        tiers = PricingModel.get_available_tiers()

        assert len(tiers) == 3
        tier_names = [t["name"] for t in tiers]
        assert TierType.FREE in tier_names
        assert TierType.PRO in tier_names
        assert TierType.ENTERPRISE in tier_names

    def test_recommend_tier(self):
        """测试套餐推荐"""
        # 低使用量 - 推荐免费
        low_usage = UsageReport(
            tenant_id="t1",
            period_start=datetime(2026, 3, 1),
            period_end=datetime(2026, 3, 31),
            compute_hours=5,
            storage_gb=0.5,
            api_calls=500
        )
        assert PricingModel.recommend_tier(low_usage) == TierType.FREE

        # 中等使用量 - 推荐Pro
        mid_usage = UsageReport(
            tenant_id="t1",
            period_start=datetime(2026, 3, 1),
            period_end=datetime(2026, 3, 31),
            compute_hours=50,
            storage_gb=5,
            api_calls=5000
        )
        assert PricingModel.recommend_tier(mid_usage) == TierType.PRO

        # 高使用量 - 推荐Enterprise
        high_usage = UsageReport(
            tenant_id="t1",
            period_start=datetime(2026, 3, 1),
            period_end=datetime(2026, 3, 31),
            compute_hours=500,
            storage_gb=50,
            api_calls=50000
        )
        assert PricingModel.recommend_tier(high_usage) == TierType.ENTERPRISE


class TestBillGenerator:
    """账单生成器测试"""

    @pytest.mark.asyncio
    async def test_generate_monthly_bill(self, tmp_path):
        """测试生成月度账单"""
        db_path = tmp_path / "test_bills.db"
        usage_db_path = tmp_path / "test_usage.db"

        tracker = UsageTracker(str(usage_db_path))
        generator = BillGenerator(str(db_path), tracker)
        billing_timestamp = datetime(2026, 3, 15, 12, 0, 0)

        # 记录一些使用数据
        await tracker.track_compute_time(
            "tenant_004",
            3600000 * 20,
            timestamp=billing_timestamp,
        )  # 20小时
        await tracker.track_storage(
            "tenant_004",
            1073741824 * 5,
            timestamp=billing_timestamp,
        )  # 5GB
        await tracker.track_api_calls(
            "tenant_004",
            "/api/v1/test",
            5000,
            timestamp=billing_timestamp,
        )

        # 设置租户订阅为Pro
        await generator.update_tenant_subscription("tenant_004", TierType.PRO)

        # 生成账单
        bill = await generator.generate_monthly_bill(
            tenant_id="tenant_004",
            year=2026,
            month=3
        )

        assert bill.tenant_id == "tenant_004"
        assert bill.tier == TierType.PRO
        assert bill.base_cost == Decimal("49")
        assert bill.status == BillStatus.DRAFT
        assert len(bill.line_items) > 0

        tracker.close()
        generator.close()

    @pytest.mark.asyncio
    async def test_get_bill(self, tmp_path):
        """测试获取账单"""
        db_path = tmp_path / "test_bills.db"
        usage_db_path = tmp_path / "test_usage.db"

        tracker = UsageTracker(str(usage_db_path))
        generator = BillGenerator(str(db_path), tracker)

        await generator.update_tenant_subscription("tenant_005", TierType.FREE)

        bill = await generator.generate_monthly_bill(
            tenant_id="tenant_005",
            year=2026,
            month=3
        )

        # 获取账单
        retrieved = await generator.get_bill(bill.bill_id)

        assert retrieved is not None
        assert retrieved.bill_id == bill.bill_id
        assert retrieved.tenant_id == "tenant_005"

        tracker.close()
        generator.close()

    @pytest.mark.asyncio
    async def test_get_bill_details(self, tmp_path):
        """测试获取账单详情"""
        db_path = tmp_path / "test_bills.db"
        usage_db_path = tmp_path / "test_usage.db"

        tracker = UsageTracker(str(usage_db_path))
        generator = BillGenerator(str(db_path), tracker)
        billing_timestamp = datetime(2026, 3, 15, 12, 0, 0)

        await tracker.track_compute_time(
            "tenant_006",
            3600000,
            timestamp=billing_timestamp,
        )
        await generator.update_tenant_subscription("tenant_006", TierType.FREE)

        bill = await generator.generate_monthly_bill(
            tenant_id="tenant_006",
            year=2026,
            month=3
        )

        details = await generator.get_bill_details(bill.bill_id)

        assert details is not None
        assert details.bill.bill_id == bill.bill_id
        assert details.usage_report is not None
        assert details.tier_info is not None
        assert details.usage_report.compute_hours == 1.0

        tracker.close()
        generator.close()

    @pytest.mark.asyncio
    async def test_export_bill_pdf(self, tmp_path):
        """测试导出PDF账单"""
        db_path = tmp_path / "test_bills.db"
        usage_db_path = tmp_path / "test_usage.db"

        tracker = UsageTracker(str(usage_db_path))
        generator = BillGenerator(str(db_path), tracker)

        await generator.update_tenant_subscription("tenant_007", TierType.PRO)

        bill = await generator.generate_monthly_bill(
            tenant_id="tenant_007",
            year=2026,
            month=3
        )

        pdf_content = await generator.export_bill_pdf(bill.bill_id)

        assert pdf_content is not None
        assert len(pdf_content) > 0
        assert b"B-OS Cloud" in pdf_content
        assert bill.bill_id.encode() in pdf_content

        tracker.close()
        generator.close()

    @pytest.mark.asyncio
    async def test_mark_bill_paid(self, tmp_path):
        """测试标记账单已支付"""
        db_path = tmp_path / "test_bills.db"
        usage_db_path = tmp_path / "test_usage.db"

        tracker = UsageTracker(str(usage_db_path))
        generator = BillGenerator(str(db_path), tracker)

        await generator.update_tenant_subscription("tenant_008", TierType.FREE)

        bill = await generator.generate_monthly_bill(
            tenant_id="tenant_008",
            year=2026,
            month=3
        )

        assert bill.status == BillStatus.DRAFT

        updated = await generator.mark_bill_paid(bill.bill_id)

        assert updated.status == BillStatus.PAID
        assert updated.paid_at is not None

        tracker.close()
        generator.close()

    @pytest.mark.asyncio
    async def test_tenant_subscription_management(self, tmp_path):
        """测试租户订阅管理"""
        db_path = tmp_path / "test_bills.db"
        generator = BillGenerator(str(db_path))

        # 创建订阅
        sub = await generator.update_tenant_subscription(
            tenant_id="tenant_009",
            tier=TierType.ENTERPRISE,
            billing_day=15,
            auto_renew=True
        )

        assert sub.tenant_id == "tenant_009"
        assert sub.tier == TierType.ENTERPRISE
        assert sub.billing_day == 15
        assert sub.auto_renew is True

        # 获取订阅
        retrieved = await generator.get_tenant_subscription("tenant_009")
        assert retrieved is not None
        assert retrieved.tier == TierType.ENTERPRISE

        generator.close()


class TestIntegration:
    """集成测试"""

    @pytest.mark.asyncio
    async def test_full_billing_workflow(self, tmp_path):
        """测试完整计费流程"""
        db_path = tmp_path / "test_bills.db"
        usage_db_path = tmp_path / "test_usage.db"

        tracker = UsageTracker(str(usage_db_path))
        generator = BillGenerator(str(db_path), tracker)

        tenant_id = "tenant_integration"
        billing_timestamp = datetime(2026, 3, 15, 12, 0, 0)

        # 1. 记录各种使用
        await tracker.track_compute_time(
            tenant_id,
            3600000 * 50,
            "gpu",
            timestamp=billing_timestamp,
        )  # 50小时GPU
        await tracker.track_storage(
            tenant_id,
            1073741824 * 8,
            "standard",
            timestamp=billing_timestamp,
        )  # 8GB存储
        await tracker.track_api_calls(
            tenant_id,
            "/api/v1/agents",
            8000,
            timestamp=billing_timestamp,
        )  # 8000次API调用

        # 2. 设置Pro套餐
        await generator.update_tenant_subscription(tenant_id, TierType.PRO)

        # 3. 生成账单
        bill = await generator.generate_monthly_bill(
            tenant_id=tenant_id,
            year=2026,
            month=3
        )

        # 验证账单
        assert bill.tier == TierType.PRO
        assert bill.base_cost == Decimal("49")
        # 计算超额: 50小时(0), 8GB存储(0), 8000API(0) - 都在Pro套餐范围内
        assert bill.overage_cost == Decimal("0")
        assert bill.total_cost == Decimal("49")

        # 4. 获取账单详情
        details = await generator.get_bill_details(bill.bill_id)
        assert details is not None
        assert details.usage_report.compute_hours == 50.0

        # 5. 导出PDF
        pdf = await generator.export_bill_pdf(bill.bill_id)
        assert len(pdf) > 0

        # 6. 标记支付
        paid_bill = await generator.mark_bill_paid(bill.bill_id)
        assert paid_bill.status == BillStatus.PAID

        tracker.close()
        generator.close()

    @pytest.mark.asyncio
    async def test_overage_calculation_accuracy(self, tmp_path):
        """测试超额计算准确性"""
        db_path = tmp_path / "test_bills.db"
        usage_db_path = tmp_path / "test_usage.db"

        tracker = UsageTracker(str(usage_db_path))
        generator = BillGenerator(str(db_path), tracker)

        tenant_id = "tenant_overage"
        billing_timestamp = datetime(2026, 3, 15, 12, 0, 0)

        # Pro套餐: 100小时计算, 10GB存储, 10000 API
        # 使用: 150小时计算, 20GB存储, 15000 API
        # 超额: 50小时, 10GB, 5000 API

        await tracker.track_compute_time(
            tenant_id,
            3600000 * 150,
            timestamp=billing_timestamp,
        )
        await tracker.track_storage(
            tenant_id,
            1073741824 * 20,
            timestamp=billing_timestamp,
        )
        await tracker.track_api_calls(
            tenant_id,
            "/api/test",
            15000,
            timestamp=billing_timestamp,
        )

        await generator.update_tenant_subscription(tenant_id, TierType.PRO)

        bill = await generator.generate_monthly_bill(
            tenant_id=tenant_id,
            year=2026,
            month=3
        )

        # 验证超额计算
        # 基础: $49
        # 计算超额: 50 * $0.30 = $15.00
        # 存储超额: 10 * $0.08 = $0.80
        # API超额: 5 * $0.30 = $1.50
        # 超额总计: $17.30
        # 总计: $49 + $17.30 = $66.30

        assert bill.base_cost == Decimal("49")
        assert bill.overage_cost == Decimal("17.30")
        assert bill.total_cost == Decimal("66.30")

        tracker.close()
        generator.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
