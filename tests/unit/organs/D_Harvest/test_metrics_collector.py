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
# Test Metrics Collector ≡ Test
# 内涵 ≝ {Test, Metrics, Collector}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetricsCollector)}
# 功能 ⊢ {Test_Metrics, Metrics_Collector, Collector_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---

"""
测试 HarvestMetricsCollector 功能

验证指标收集、导出和Prometheus格式的正确性。
"""

import re
import time

import pytest

from organs.D_Harvest.observability.metrics_collector import (
    DEFAULT_DURATION_BUCKETS,
    HarvestMetricsCollector,
    get_global_collector,
    measure_duration,
    reset_global_collector,
    timed,
)


@pytest.fixture
def collector():
    """提供干净的收集器实例"""
    return HarvestMetricsCollector()


class TestHarvestMetricsCollector:
    """测试HarvestMetricsCollector核心功能"""

    def test_init_registers_builtin_metrics(self, collector):
        """初始化应注册所有内置指标"""
        assert len(collector._families) > 10
        assert "harvest_duration_seconds" in collector._families
        assert "harvests_total" in collector._families
        assert "quality_score_avg" in collector._families

    def test_inc_counter(self, collector):
        """inc方法应增加Counter值"""
        collector.inc("harvests_total", 1.0, {"source_id": "test"})
        collector.inc("harvests_total", 2.0, {"source_id": "test"})

        value = collector.get_metric("harvests_total", {"source_id": "test"})
        assert value == 3.0

    def test_set_gauge(self, collector):
        """set方法应设置Gauge值"""
        collector.set("quality_score_avg", 0.75, {"source_id": "test"})
        value = collector.get_metric("quality_score_avg", {"source_id": "test"})
        assert value == 0.75

        # 覆盖设置
        collector.set("quality_score_avg", 0.80, {"source_id": "test"})
        value = collector.get_metric("quality_score_avg", {"source_id": "test"})
        assert value == 0.80

    def test_observe_histogram(self, collector):
        """observe方法应记录Histogram值"""
        labels = {"source_id": "test"}

        # 记录多个观测值
        collector.observe("harvest_duration_seconds", 0.5, labels)
        collector.observe("harvest_duration_seconds", 1.5, labels)
        collector.observe("harvest_duration_seconds", 5.0, labels)

        # 验证count和sum
        count_key = frozenset(labels.items()) | frozenset([("__name__", "_count")])
        sum_key = frozenset(labels.items()) | frozenset([("__name__", "_sum")])

        family = collector._families["harvest_duration_seconds"]
        assert family.samples[count_key] == 3.0
        assert family.samples[sum_key] == 7.0

    def test_export_prometheus_format(self, collector):
        """导出应为有效的Prometheus文本格式"""
        collector.inc("harvests_total", 5.0, {"source_id": "test"})
        collector.set("quality_score_avg", 0.85)

        output = collector.export_prometheus()

        # 验证包含HELP和TYPE
        assert "# HELP d_harvest_harvests_total" in output or "# TYPE d_harvest_harvests_total" in output

        # 验证包含指标值
        assert "d_harvest_harvests_total" in output
        assert "d_harvest_quality_score_avg" in output

    def test_export_counter_with_labels(self, collector):
        """导出带标签的Counter"""
        collector.inc("harvests_total", 10.0, {"source_id": "repo-abc", "source_type": "git"})

        output = collector.export_prometheus()

        # 验证标签格式
        assert 'source_id="repo-abc"' in output
        assert 'source_type="git"' in output

    def test_histogram_buckets(self, collector):
        """Histogram应正确分桶"""
        labels = {"source_id": "test"}

        # 记录不同范围的值
        for value in [0.05, 0.2, 0.8, 2.0, 10.0]:
            collector.observe("harvest_duration_seconds", value, labels)

        family = collector._families["harvest_duration_seconds"]
        buckets = family.histogram_buckets[frozenset(labels.items())]

        # 验证bucket数量
        assert len(buckets) == len(DEFAULT_DURATION_BUCKETS) + 1  # +inf bucket

        # 验证累积计数
        cumulative = 0.0
        for _, count in buckets:
            cumulative += count
        assert cumulative == 5  # 5个观测值


class TestMeasureDuration:
    """测试measure_duration上下文管理器"""

    def test_measures_time(self, collector):
        """应正确测量执行时间"""
        with measure_duration(collector, "test_duration", {"op": "sleep"}):
            time.sleep(0.1)

        # 验证观测值在合理范围内
        family = collector._families.get("test_duration")
        assert family is not None
        assert len(family.samples) > 0


class TestTimedDecorator:
    """测试@timed装饰器"""

    def test_measures_function_time(self, collector):
        """应测量函数执行时间"""
        @timed(collector, "function_duration")
        def slow_function(x: int) -> int:
            time.sleep(0.05)
            return x * 2

        result = slow_function(5)
        assert result == 10

        # 验证记录了指标
        family = collector._families.get("function_duration")
        assert family is not None


class TestGlobalCollector:
    """测试全局收集器"""

    def setup_method(self):
        """每个测试前重置全局收集器"""
        reset_global_collector()

    def test_get_global_collector_returns_singleton(self):
        """应返回单例实例"""
        c1 = get_global_collector()
        c2 = get_global_collector()
        assert c1 is c2

    def test_global_collector_has_builtin_metrics(self):
        """全局收集器应包含内置指标"""
        collector = get_global_collector()
        assert "harvest_duration_seconds" in collector._families
        assert "scheduler_jobs_total" in collector._families


class TestPrometheusFormat:
    """测试Prometheus格式输出"""

    def test_counter_export_format(self, collector):
        """Counter导出格式应符合规范"""
        collector.inc("harvests_total", 42.0, {"source_id": "test"})

        output = collector.export_prometheus()

        # 验证基本格式
        assert re.search(r"# TYPE d_harvest_harvests_total counter", output)
        assert re.search(r'd_harvest_harvests_total\{source_id="test"\} 42', output)

    def test_gauge_export_format(self, collector):
        """Gauge导出格式应符合规范"""
        collector.set("storage_items_total", 1234)

        output = collector.export_prometheus()

        # 验证基本格式
        assert re.search(r"# TYPE d_harvest_storage_items_total gauge", output)
        assert re.search(r"d_harvest_storage_items_total 1234", output)

    def test_histogram_export_format(self, collector):
        """Histogram导出格式应符合规范"""
        collector.observe("harvest_duration_seconds", 1.5, {"source_id": "test"})

        output = collector.export_prometheus()

        # 验证bucket格式
        assert re.search(r"# TYPE d_harvest_harvest_duration_seconds histogram", output)
        assert "d_harvest_harvest_duration_seconds_bucket" in output
        assert "d_harvest_harvest_duration_seconds_sum" in output
        assert "d_harvest_harvest_duration_seconds_count" in output


class TestHarvestSpecificMetrics:
    """测试D-Harvest特定指标"""

    def test_harvest_workflow(self, collector):
        """测试完整的收割工作流指标"""
        source_id = "test-repo"

        # 开始收割
        collector.inc("harvests_started_total", labels={"source_id": source_id})

        # 模拟收割
        with measure_duration(collector, "harvest_duration_seconds", {"source_id": source_id}):
            time.sleep(0.01)

        # 记录结果
        collector.inc("harvests_completed_total", labels={"source_id": source_id})
        collector.inc("items_harvested_total", 100.0, labels={"source_id": source_id})

        # 验证
        assert collector.get_metric("harvests_started_total", {"source_id": source_id}) == 1.0
        assert collector.get_metric("harvests_completed_total", {"source_id": source_id}) == 1.0
        assert collector.get_metric("items_harvested_total", {"source_id": source_id}) == 100.0

    def test_quality_gate_metrics(self, collector):
        """测试质量门控指标"""
        source_id = "test-source"

        # 通过的条目
        for _ in range(80):
            collector.inc("quality_gate_passed_total", labels={"source_id": source_id})

        # 失败的条目（注意：带reason标签）
        for _ in range(20):
            collector.inc("quality_gate_failed_total", labels={"source_id": source_id, "reason": "low_quality"})

        # 计算通过率 - 需要用完整的标签获取
        passed = collector.get_metric("quality_gate_passed_total", {"source_id": source_id}) or 0
        failed = collector.get_metric("quality_gate_failed_total", {"source_id": source_id, "reason": "low_quality"}) or 0
        pass_rate = passed / (passed + failed) if (passed + failed) > 0 else 0

        assert pass_rate == 0.8

    def test_sync_lag_metrics(self, collector):
        """测试同步延迟指标"""
        collector.set("sync_factgraph_lag_items", 1500)
        collector.set("sync_vector_lag_items", 500)

        assert collector.get_metric("sync_factgraph_lag_items") == 1500
        assert collector.get_metric("sync_vector_lag_items") == 500
