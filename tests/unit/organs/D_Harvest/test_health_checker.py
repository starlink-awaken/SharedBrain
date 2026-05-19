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
# Test Health Checker ≡ Test
# 内涵 ≝ {Test, Health, Checker}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHealthChecker)}
# 功能 ⊢ {Test_Health, Health_Checker, Checker_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
"""
索引健康检查器测试

测试索引健康监控和修复功能。
"""

from unittest.mock import AsyncMock, MagicMock

import pytest

from organs.D_Harvest.index.health_checker import (
    HealthReport,
    IndexHealthChecker,
    check_index_health,
    repair_indexes,
)


class TestHealthReport:
    """测试健康报告"""

    def test_create_healthy_report(self):
        """测试创建健康报告"""
        report = HealthReport(
            is_healthy=True,
            freshness_score=100.0,
            corruption_detected=False,
            issues=[],
            recommendations=[],
        )

        assert report.is_healthy is True
        assert report.freshness_score == 100.0
        assert report.corruption_detected is False

    def test_to_dict(self):
        """测试转换为字典"""
        report = HealthReport(
            is_healthy=True,
            freshness_score=80.0,
            corruption_detected=False,
        )

        d = report.to_dict()

        assert d["is_healthy"] is True
        assert d["freshness_score"] == 80.0
        assert d["corruption_detected"] is False


class TestIndexHealthChecker:
    """测试索引健康检查器"""

    @pytest.fixture
    def fake_store(self):
        """假的存储"""
        store = MagicMock()
        store.get_stats = AsyncMock(return_value={"total_items": 100})
        return store

    @pytest.fixture
    def fake_manager(self):
        """假的管理器"""
        manager = MagicMock()

        # BM25更新器
        bm25_updater = MagicMock()
        bm25_updater.get_stats = MagicMock(
            return_value={
                "total_docs": 100,
                "last_updated": "2024-01-01T00:00:00+00:00",
            }
        )
        manager._bm25_updater = bm25_updater

        # 向量更新器
        vector_updater = MagicMock()
        vector_updater.get_stats = MagicMock(return_value={"total_vectors": 100})
        manager._vector_updater = vector_updater

        return manager

    @pytest.fixture
    def checker(self, fake_store, fake_manager):
        """健康检查器实例"""
        return IndexHealthChecker(fake_store, fake_manager)

    def test_init(self):
        """测试初始化"""
        checker = IndexHealthChecker()
        assert checker._stale_threshold == 3600

    @pytest.mark.asyncio
    async def test_check_freshness_healthy(self, checker):
        """测试检查新鲜度 - 健康"""
        # 模拟最近更新的索引
        from datetime import UTC, datetime, timedelta

        recent_time = (datetime.now(UTC) - timedelta(seconds=30)).isoformat()
        checker._manager._bm25_updater.get_stats = MagicMock(
            return_value={"last_updated": recent_time}
        )

        score = await checker.check_freshness()

        assert score == 100.0

    @pytest.mark.asyncio
    async def test_check_freshness_stale(self, checker):
        """测试检查新鲜度 - 过期"""
        from datetime import UTC, datetime, timedelta

        old_time = (datetime.now(UTC) - timedelta(hours=2)).isoformat()
        checker._manager._bm25_updater.get_stats = MagicMock(
            return_value={"last_updated": old_time}
        )

        score = await checker.check_freshness()

        assert score == 0.0

    @pytest.mark.asyncio
    async def test_check_corruption_none(self, checker):
        """测试检查损坏 - 无损坏"""
        is_corrupted, issues = await checker.check_corruption()

        assert is_corrupted is False
        assert len(issues) == 0

    @pytest.mark.asyncio
    async def test_check_corruption_detected(self, checker, fake_store):
        """测试检查损坏 - 检测到损坏"""
        # 模拟索引数量不匹配
        fake_store.get_stats = AsyncMock(return_value={"total_items": 100})
        checker._manager._bm25_updater.get_stats = MagicMock(return_value={"total_docs": 50})

        is_corrupted, issues = await checker.check_corruption()

        assert is_corrupted is True
        assert len(issues) > 0
        assert "BM25索引数量不匹配" in issues[0]

    @pytest.mark.asyncio
    async def test_check_performance(self, checker):
        """测试检查性能"""
        metrics = await checker.check_performance()

        assert "bm25_search_latency_ms" in metrics
        assert "vector_search_latency_ms" in metrics

    @pytest.mark.asyncio
    async def test_generate_report_healthy(self, checker):
        """测试生成健康报告 - 健康"""
        from datetime import UTC, datetime, timedelta

        recent_time = (datetime.now(UTC) - timedelta(seconds=30)).isoformat()
        checker._manager._bm25_updater.get_stats = MagicMock(
            return_value={"last_updated": recent_time}
        )

        report = await checker.generate_report()

        assert report.is_healthy is True
        assert report.freshness_score == 100.0
        assert report.corruption_detected is False

    @pytest.mark.asyncio
    async def test_generate_report_unhealthy(self, checker):
        """测试生成健康报告 - 不健康"""
        from datetime import UTC, datetime, timedelta

        old_time = (datetime.now(UTC) - timedelta(hours=2)).isoformat()
        checker._manager._bm25_updater.get_stats = MagicMock(
            return_value={"last_updated": old_time}
        )
        checker._manager._bm25_updater.get_stats = MagicMock(return_value={"total_docs": 50})

        report = await checker.generate_report()

        assert report.is_healthy is False
        assert report.freshness_score == 0.0
        assert len(report.recommendations) > 0

    @pytest.mark.asyncio
    async def test_repair(self, checker):
        """测试修复"""
        # Mock修复方法
        checker._manager.sync_index = AsyncMock(return_value={"bm25_synced": 10})

        results = await checker.repair()

        assert "actions_taken" in results
        assert "timestamp" in results

    @pytest.mark.asyncio
    async def test_get_health_summary(self, checker):
        """测试获取健康摘要"""
        summary = await checker.get_health_summary()

        assert "health" in summary
        assert "performance" in summary
        assert "manager_stats" in summary


class TestConvenienceFunctions:
    """测试便捷函数"""

    @pytest.mark.asyncio
    async def test_check_index_health(self):
        """测试检查索引健康"""
        report = await check_index_health()

        assert report is not None
        assert isinstance(report, HealthReport)

    @pytest.mark.asyncio
    async def test_repair_indexes(self):
        """测试修复索引"""
        results = await repair_indexes()

        assert "actions_taken" in results
        assert "timestamp" in results


class TestIntegration:
    """集成测试"""

    @pytest.mark.asyncio
    async def test_full_check_cycle(self):
        """测试完整检查周期"""
        checker = IndexHealthChecker()

        # 生成报告
        report = await checker.generate_report()

        # 验证报告结构
        assert hasattr(report, "is_healthy")
        assert hasattr(report, "freshness_score")
        assert hasattr(report, "corruption_detected")

        # 转换为字典
        d = report.to_dict()
        assert "is_healthy" in d


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
