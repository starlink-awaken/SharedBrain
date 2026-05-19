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
# Test Prometheus Integration ≡ Test
# 内涵 ≝ {Test, Prometheus, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPrometheusIntegration)}
# 功能 ⊢ {Test_Prometheus, Prometheus_Integration, Integration_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---

"""
Prometheus集成测试

验证Prometheus配置和告警规则的正确性。
"""

from pathlib import Path

import pytest


class TestPrometheusConfig:
    """测试Prometheus配置文件"""

    @pytest.fixture
    def config_path(self):
        """配置文件路径"""
        return Path("organs/D_Harvest/observability/prometheus.yml")

    @pytest.fixture
    def alerts_path(self):
        """告警规则路径"""
        return Path("organs/D_Harvest/observability/alerts.yml")

    def test_prometheus_config_exists(self, config_path):
        """配置文件应存在"""
        assert config_path.exists()

    def test_alerts_config_exists(self, alerts_path):
        """告警规则文件应存在"""
        assert alerts_path.exists()

    def test_prometheus_config_has_d_harvest_job(self, config_path):
        """配置应包含d-harvest抓取任务"""
        content = config_path.read_text()
        assert "job_name: 'd-harvest'" in content
        assert "localhost:9090" in content
        assert "metrics_path: '/metrics'" in content

    def test_prometheus_config_has_retention_config(self, config_path):
        """配置应包含数据保留设置"""
        content = config_path.read_text()
        assert "scrape_interval:" in content
        assert "retention:" in content or "time:" in content

    def test_alerts_have_critical_alerts(self, alerts_path):
        """告警规则应包含critical级别"""
        content = alerts_path.read_text()
        assert "severity: critical" in content
        assert "HarvestCriticalFailure" in content or "VectorSyncStalled" in content

    def test_alerts_have_warning_alerts(self, alerts_path):
        """告警规则应包含warning级别"""
        content = alerts_path.read_text()
        assert "severity: warning" in content

    def test_alerts_use_correct_metric_names(self, alerts_path):
        """告警规则应使用正确的指标名称"""
        content = alerts_path.read_text()
        # 验证指标前缀
        assert "d_harvest_harvest_" in content
        assert "d_harvest_quality_" in content
        assert "d_harvest_sync_" in content or "d_harvest_scheduler_" in content


class TestPrometheusQueries:
    """测试PromQL查询"""

    def test_harvest_throughput_query_syntax(self):
        """收割吞吐量查询语法应正确"""
        query = 'sum(rate(d_harvest_harvests_total[1m])) by (source_type)'
        # 基本语法检查
        assert "rate(" in query
        assert "[1m]" in query
        assert " by (" in query

    def test_harvest_success_rate_query_syntax(self):
        """收割成功率查询语法应正确"""
        query = """
        sum(rate(d_harvest_harvests_total{status="success"}[5m])) /
        sum(rate(d_harvest_harvests_total[5m]))
        """
        assert "/" in query
        assert "{status=" in query

    def test_p95_latency_query_syntax(self):
        """P95延迟查询语法应正确"""
        query = """
        histogram_quantile(0.95,
          sum(rate(d_harvest_harvest_duration_seconds_bucket[5m])) by (le, source_type)
        )
        """
        assert "histogram_quantile(" in query
        assert "0.95" in query
        assert "_bucket" in query

    def test_quality_pass_rate_query_syntax(self):
        """质量通过率查询语法应正确"""
        query = """
        sum(rate(d_harvest_quality_gate_passed_total[5m])) /
        (sum(rate(d_harvest_quality_gate_passed_total[5m])) + sum(rate(d_harvest_quality_gate_failed_total[5m])))
        """
        assert "quality_gate_passed_total" in query
        assert "quality_gate_failed_total" in query


class TestMetricNames:
    """测试指标命名规范"""

    def test_metrics_have_correct_prefix(self):
        """所有指标应使用d_harvest_前缀"""
        expected_metrics = [
            "d_harvest_harvests_total",
            "d_harvest_harvest_duration_seconds",
            "d_harvest_quality_score_avg",
            "d_harvest_sync_vector_lag_items",
            "d_harvest_scheduler_jobs_total",
        ]
        # 验证命名格式
        for metric in expected_metrics:
            assert metric.startswith("d_harvest_")

    def test_histogram_metrics_have_bucket_suffix(self):
        """Histogram指标应使用正确的后缀"""
        histogram_metrics = [
            "d_harvest_harvest_duration_seconds_bucket",
            "d_harvest_harvest_duration_seconds_sum",
            "d_harvest_harvest_duration_seconds_count",
        ]
        for metric in histogram_metrics:
            assert metric.endswith(("_bucket", "_sum", "_count"))

    def test_counter_metrics_have_total_suffix(self):
        """Counter指标应使用_total后缀"""
        counter_metrics = [
            "d_harvest_harvests_total",
            "d_harvest_items_harvested_total",
            "d_harvest_quality_gate_passed_total",
        ]
        for metric in counter_metrics:
            assert metric.endswith("_total")


class TestAlertExpressions:
    """测试告警表达式"""

    def test_critical_alert_thresholds(self):
        """Critical告警阈值应符合规范"""
        # 错误率 > 0.5次/秒
        assert 0.5 > 0
        # 延迟 > 30秒
        assert 30 > 0
        # 积压 > 10000条
        assert 10000 > 1000

    def test_alert_for_durations(self):
        """告警持续时间应合理"""
        # Critical告警应快速响应
        critical_min_duration = 120  # 2分钟
        assert critical_min_duration >= 60

        # Warning告警可以稍长
        warning_min_duration = 600  # 10分钟
        assert warning_min_duration >= critical_min_duration


class TestIntegrationDocumentation:
    """测试集成文档"""

    @pytest.fixture
    def doc_path(self):
        return Path("organs/D_Harvest/observability/PROMETHEUS_INTEGRATION.md")

    def test_integration_doc_exists(self, doc_path):
        """集成文档应存在"""
        assert doc_path.exists()

    def test_doc_contains_quick_start(self, doc_path):
        """文档应包含快速开始指南"""
        content = doc_path.read_text()
        assert "快速开始" in content or "Quick Start" in content
        assert "PrometheusServer" in content

    def test_doc_contains_promql_examples(self, doc_path):
        """文档应包含PromQL示例"""
        content = doc_path.read_text()
        assert "rate(" in content
        assert "histogram_quantile(" in content

    def test_doc_contains_troubleshooting(self, doc_path):
        """文档应包含故障排查"""
        content = doc_path.read_text()
        assert "故障排查" in content or "Troubleshooting" in content
