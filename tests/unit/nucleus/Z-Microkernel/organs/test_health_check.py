"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
HealthCheck 完整单元测试

测试范围:
- 组件注册与状态更新
- 指标收集与统计
- 健康检查端点集成
- 并发安全性

目标覆盖率：85%+
"""

import importlib.util
import os
import sys
import threading
import unittest
from pathlib import Path

_BOS_ROOT = Path(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../../")))

# Load health_check directly from D-Immunity to avoid module name conflict with
# nucleus/Z-Spore/engine/health_check.py (where HealthCheck = HealthCheckResult dataclass)
_HC_PATH = _BOS_ROOT / "organs/D-Immunity/organs/health_check.py"
_hc_spec = importlib.util.spec_from_file_location("_immunity_health_check", _HC_PATH)
_hc_mod = importlib.util.module_from_spec(_hc_spec)
# Pre-register in sys.modules BEFORE exec_module (required for Python 3.14 @dataclass)
sys.modules["_immunity_health_check"] = _hc_mod
# Pre-populate dependencies so the module can resolve its own relative imports
sys.path.insert(0, str(_BOS_ROOT / "organs/D-Immunity/organs"))
sys.path.insert(0, str(_BOS_ROOT / "nucleus/Z-Spore/engine"))
sys.path.insert(0, str(_BOS_ROOT / "nucleus/Z-Microkernel/organs"))
_hc_spec.loader.exec_module(_hc_mod)

HealthCheck = _hc_mod.HealthCheck
HealthStatus = _hc_mod.HealthStatus
get_health_check = _hc_mod.get_health_check

# metrics comes from nucleus/Z-Spore/engine (no naming conflict)
sys.path.append(str(_BOS_ROOT))
from metrics import get_registry


class TestHealthStatus(unittest.TestCase):
    """健康状态枚举测试"""

    def test_health_status_values(self):
        """测试健康状态枚举值"""
        self.assertEqual(HealthStatus.HEALTHY.value, "healthy")
        self.assertEqual(HealthStatus.DEGRADED.value, "degraded")
        self.assertEqual(HealthStatus.UNHEALTHY.value, "unhealthy")
        self.assertEqual(HealthStatus.UNKNOWN.value, "unknown")


class TestHealthCheckInitialization(unittest.TestCase):
    """HealthCheck 初始化测试"""

    def test_initialization(self):
        """测试基本初始化"""
        health_check = HealthCheck()
        self.assertIsNotNone(health_check)
        self.assertTrue(health_check.validate_internal_state())

    def test_metrics_integration(self):
        """测试与外部 metrics 系统的集成"""
        health_check = HealthCheck()
        self.assertIsNotNone(health_check.metrics)
        # 验证是外部 metrics 注册表
        self.assertTrue(hasattr(health_check.metrics, "counter"))
        self.assertTrue(hasattr(health_check.metrics, "gauge"))
        self.assertTrue(hasattr(health_check.metrics, "histogram"))


class TestHealthCheckComponentManagement(unittest.TestCase):
    """HealthCheck 组件管理测试"""

    def setUp(self):
        """创建 HealthCheck 实例"""
        self.health_check = HealthCheck()

    def test_register_component(self):
        """测试注册组件"""
        self.health_check.register_component(
            name="database",
            version="2.0.0",
            initial_status=HealthStatus.HEALTHY,
        )
        status = self.health_check.get_component_status("database")
        self.assertNotIn("error", status)
        self.assertEqual(status["name"], "database")

    def test_update_component_status(self):
        """测试更新组件状态"""
        self.health_check.register_component("api_gateway")

        success = self.health_check.update_component_status(
            "api_gateway",
            HealthStatus.HEALTHY,
        )
        self.assertTrue(success)

    def test_get_all_components(self):
        """测试获取所有组件"""
        self.health_check.register_component("comp1")
        self.health_check.register_component("comp2")

        all_status = self.health_check.get_component_status()
        self.assertIn("components", all_status)
        self.assertIn("total_count", all_status)


class TestHealthCheckWithMetrics(unittest.TestCase):
    """健康检查与指标集成测试"""

    def setUp(self):
        """创建 HealthCheck 实例并清理 metrics"""
        registry = get_registry()
        registry.clear()
        self.health_check = HealthCheck()

    def test_metrics_summary_with_counters(self):
        """测试获取包含计数器的指标摘要"""
        # 使用外部 metrics 系统创建计数器
        counter = self.health_check.metrics.counter("test_requests_total", "Test requests")
        counter.inc(100)

        summary = self.health_check.get_metrics_summary()
        self.assertIn("metrics", summary)
        self.assertIn("uptime", summary)
        self.assertEqual(summary["metrics"]["counters"].get("test_requests_total"), 100)

    def test_metrics_summary_with_gauges(self):
        """测试获取包含仪表盘的指标摘要"""
        gauge = self.health_check.metrics.gauge("active_connections", "Active connections")
        gauge.set(42.5)

        summary = self.health_check.get_metrics_summary()
        self.assertEqual(summary["metrics"]["gauges"].get("active_connections"), 42.5)

    def test_metrics_summary_with_histograms(self):
        """测试获取包含直方图的指标摘要"""
        histogram = self.health_check.metrics.histogram("request_latency", "Request latency")
        for i in range(10):
            histogram.observe(float(i * 10))

        summary = self.health_check.get_metrics_summary()
        self.assertIn("histograms", summary["metrics"])
        # 直方图会出现在 snapshots 中
        found = any(s["name"] == "request_latency" for s in summary["metrics"]["snapshots"])
        self.assertTrue(found)


class TestHealthCheckEndpoint(unittest.TestCase):
    """健康检查端点测试"""

    def setUp(self):
        """创建 HealthCheck 实例"""
        registry = get_registry()
        registry.clear()
        self.health_check = HealthCheck()
        self.health_check.register_component("database", initial_status=HealthStatus.HEALTHY)
        self.health_check.register_component("api", initial_status=HealthStatus.HEALTHY)

    def test_health_check_endpoint_structure(self):
        """测试健康检查端点结构"""
        response = self.health_check.health_check_endpoint()

        self.assertIn("status", response)
        self.assertIn("timestamp", response)
        self.assertIn("overall", response)
        self.assertIn("components", response)
        self.assertIn("metrics", response)

    def test_health_check_endpoint_with_metrics(self):
        """测试包含指标的健康检查端点"""
        # 添加一些指标
        counter = self.health_check.metrics.counter("api_requests", "API requests")
        counter.inc(50)

        response = self.health_check.health_check_endpoint()
        self.assertEqual(response["status"], "healthy")
        self.assertIn("metrics", response)


class TestHealthCheckSingleton(unittest.TestCase):
    """单例模式测试"""

    def test_get_health_check_singleton(self):
        """测试单例获取"""
        instance1 = get_health_check()
        instance2 = get_health_check()
        self.assertIs(instance1, instance2)


class TestConcurrency(unittest.TestCase):
    """并发安全测试"""

    def test_concurrent_component_updates(self):
        """测试并发更新组件状态"""
        health_check = HealthCheck()
        health_check.register_component("worker_1")

        num_threads = 10
        updates_per_thread = 100
        errors = []

        def update_task():
            try:
                for i in range(updates_per_thread):
                    status = HealthStatus.HEALTHY if i % 2 == 0 else HealthStatus.DEGRADED
                    health_check.update_component_status("worker_1", status)
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=update_task) for _ in range(num_threads)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0)


if __name__ == "__main__":
    unittest.main()
