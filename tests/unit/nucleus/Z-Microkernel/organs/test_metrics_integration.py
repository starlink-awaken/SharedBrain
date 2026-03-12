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
Metrics 集成测试

测试范围:
- HealthCheck 与其他组件的集成
- 真实场景下的指标收集
- 组件健康状态联动
- 端到端健康检查流程

目标覆盖率：85%+
"""

import importlib.util
import os
import sys
import threading
import time
import unittest
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

_BOS_ROOT = Path(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../../")))

# Load health_check directly from D-Immunity to avoid module name conflict with
# nucleus/Z-Spore/engine/health_check.py (where HealthCheck = HealthCheckResult dataclass)
_HC_PATH = _BOS_ROOT / "organs/D-Immunity/organs/health_check.py"
_hc_spec = importlib.util.spec_from_file_location("_immunity_health_check", _HC_PATH)
_hc_mod = importlib.util.module_from_spec(_hc_spec)
# Pre-register in sys.modules BEFORE exec_module (required for Python 3.14 @dataclass)
sys.modules["_immunity_health_check"] = _hc_mod
sys.path.insert(0, str(_BOS_ROOT / "organs/D-Immunity/organs"))
sys.path.insert(0, str(_BOS_ROOT / "nucleus/Z-Spore/engine"))
sys.path.insert(0, str(_BOS_ROOT / "nucleus/Z-Microkernel/organs"))
_hc_spec.loader.exec_module(_hc_mod)

HealthCheck = _hc_mod.HealthCheck
HealthStatus = _hc_mod.HealthStatus

# metrics comes from nucleus/Z-Spore/engine
sys.path.append(str(_BOS_ROOT))
from metrics import get_registry

# ============================================================================
# Mock 组件用于集成测试
# ============================================================================


class MockComponentStatus(Enum):
    """模拟组件状态"""

    ACTIVE = "active"
    ERROR = "error"
    DEGRADED = "degraded"


@dataclass
class MockDatabaseConnection:
    """模拟数据库连接"""

    is_connected: bool = True
    query_count: int = 0
    error_count: int = 0
    last_query_time: float = 0.0

    def query(self, sql: str) -> bool:
        """模拟查询"""
        if not self.is_connected:
            self.error_count += 1
            return False
        self.query_count += 1
        self.last_query_time = time.time()
        return True

    def disconnect(self):
        """断开连接"""
        self.is_connected = False

    def reconnect(self):
        """重新连接"""
        self.is_connected = True
        self.error_count = 0


class MockCache:
    """模拟缓存"""

    def __init__(self):
        self.hits = 0
        self.misses = 0
        self._data = {}

    def get(self, key: str) -> str | None:
        """获取缓存"""
        if key in self._data:
            self.hits += 1
            return self._data[key]
        self.misses += 1
        return None

    def set(self, key: str, value: str):
        """设置缓存"""
        self._data[key] = value

    def hit_rate(self) -> float:
        """计算命中率"""
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0


class MockAPIGateway:
    """模拟 API 网关"""

    def __init__(self):
        self.request_count = 0
        self.error_count = 0
        self.response_times = []
        self.is_healthy = True

    def handle_request(self, path: str, latency_ms: float = 10.0) -> tuple[int, float]:
        """处理请求"""
        self.request_count += 1
        start = time.perf_counter()

        # 模拟处理延迟
        time.sleep(latency_ms / 1000.0)

        elapsed = (time.perf_counter() - start) * 1000
        self.response_times.append(elapsed)

        if not self.is_healthy:
            self.error_count += 1
            return 500, elapsed

        return 200, elapsed

    def avg_response_time(self) -> float:
        """平均响应时间"""
        if not self.response_times:
            return 0.0
        return sum(self.response_times) / len(self.response_times)

    def error_rate(self) -> float:
        """错误率"""
        if self.request_count == 0:
            return 0.0
        return self.error_count / self.request_count


# ============================================================================
# 集成测试用例
# ============================================================================


class TestMetricsIntegration(unittest.TestCase):
    """Metrics 集成测试"""

    def setUp(self):
        """创建 HealthCheck 实例并清理 metrics"""
        registry = get_registry()
        registry.clear()
        self.health_check = HealthCheck()

    def test_database_integration(self):
        """测试数据库集成监控"""
        # 1. 注册数据库组件
        self.health_check.register_component(
            name="database",
            version="14.2.0",
            initial_status=HealthStatus.UNKNOWN,
        )

        # 2. 创建模拟数据库连接
        db = MockDatabaseConnection()

        # 3. 初始健康检查 - 未知状态
        self.health_check.update_component_status("database", HealthStatus.HEALTHY)
        response = self.health_check.health_check_endpoint()
        self.assertEqual(response["components"]["components"]["database"]["status"], "healthy")

        # 4. 记录查询指标 - 使用外部 metrics 系统
        db_query_counter = self.health_check.metrics.counter("db_queries_total", "Database queries")
        db_connections_gauge = self.health_check.metrics.gauge(
            "db_active_connections", "Active DB connections"
        )

        for i in range(100):
            db.query("SELECT * FROM test")
            db_query_counter.inc()
            if i % 10 == 0:
                db_connections_gauge.set(5)

        # 5. 验证指标
        metrics = self.health_check.get_metrics_summary()
        self.assertEqual(metrics["metrics"]["counters"]["db_queries_total"], 100)
        self.assertEqual(metrics["metrics"]["gauges"]["db_active_connections"], 5)

        # 6. 模拟数据库断开连接
        db.disconnect()
        result = db.query("SELECT * FROM test")
        self.assertFalse(result)

        # 7. 更新健康状态为不健康
        self.health_check.update_component_status(
            "database",
            HealthStatus.UNHEALTHY,
            error_message="Database connection lost",
            metadata={"error_count": db.error_count},
        )

        # 8. 验证健康检查反映数据库问题
        response = self.health_check.health_check_endpoint()
        self.assertEqual(response["status"], "unhealthy")
        db_comp = response["components"]["components"]["database"]
        self.assertEqual(db_comp["status"], "unhealthy")
        self.assertEqual(db_comp["error_message"], "Database connection lost")

    def test_cache_integration(self):
        """测试缓存集成监控"""
        # 1. 注册缓存组件
        self.health_check.register_component("cache", version="7.0.0")

        # 2. 创建模拟缓存
        cache = MockCache()

        # 3. 模拟缓存使用
        cache.set("user:1", "Alice")
        cache.set("user:2", "Bob")

        # 4. 记录缓存操作
        cache_requests = self.health_check.metrics.counter("cache_requests_total", "Cache requests")
        cache_entries = self.health_check.metrics.gauge("cache_entries", "Cache entries")
        cache_hit_rate = self.health_check.metrics.gauge("cache_hit_rate", "Cache hit rate")

        for i in range(100):
            key = f"user:{i % 4}"
            cache.get(key)
            cache_requests.inc()
            if i % 10 == 0:
                cache_entries.set(len(cache._data))
                cache_hit_rate.set(cache.hit_rate())

        # 5. 验证命中率
        self.assertGreater(cache.hit_rate(), 0.0)

        # 6. 更新组件状态为健康
        self.health_check.update_component_status(
            "cache",
            HealthStatus.HEALTHY,
            metadata={
                "hit_rate": cache.hit_rate(),
                "entries": len(cache._data),
            },
        )

        # 7. 验证健康检查
        response = self.health_check.health_check_endpoint()
        self.assertEqual(response["components"]["components"]["cache"]["status"], "healthy")
        self.assertEqual(response["metrics"]["metrics"]["counters"]["cache_requests_total"], 100)


class TestMultiComponentIntegration(unittest.TestCase):
    """多组件集成测试"""

    def setUp(self):
        """创建预注册了多个组件的 HealthCheck 实例"""
        registry = get_registry()
        registry.clear()
        self.health_check = HealthCheck()
        self.health_check.register_component(
            "database", version="14.2.0", initial_status=HealthStatus.HEALTHY
        )
        self.health_check.register_component(
            "cache", version="7.0.0", initial_status=HealthStatus.HEALTHY
        )
        self.health_check.register_component(
            "api_gateway", version="2.5.0", initial_status=HealthStatus.HEALTHY
        )
        self.health_check.register_component(
            "worker_pool", version="1.0.0", initial_status=HealthStatus.HEALTHY
        )

    def test_all_healthy_scenario(self):
        """测试所有组件健康的场景"""
        response = self.health_check.health_check_endpoint()

        self.assertEqual(response["status"], "healthy")
        self.assertGreaterEqual(response["overall"]["healthy_count"], 4)
        self.assertEqual(response["overall"]["unhealthy_count"], 0)
        self.assertEqual(response["overall"]["degraded_count"], 0)

    def test_one_degraded_scenario(self):
        """测试一个组件降级的场景"""
        self.health_check.update_component_status(
            "cache",
            HealthStatus.DEGRADED,
            error_message="High eviction rate",
        )

        response = self.health_check.health_check_endpoint()

        self.assertEqual(response["status"], "degraded")
        self.assertEqual(response["overall"]["degraded_count"], 1)
        self.assertGreaterEqual(response["overall"]["healthy_count"], 3)


class TestConcurrencyIntegration(unittest.TestCase):
    """并发集成测试"""

    def test_concurrent_metrics_and_health_checks(self):
        """测试并发指标收集和健康检查"""
        registry = get_registry()
        registry.clear()
        health_check = HealthCheck()
        health_check.register_component("worker_1")
        health_check.register_component("worker_2")
        health_check.register_component("worker_3")

        num_threads = 20
        operations_per_thread = 100
        errors = []

        def worker_task(worker_id):
            try:
                comp_name = f"worker_{worker_id % 3 + 1}"
                task_counter = health_check.metrics.counter(
                    f"worker_{worker_id}_tasks_total", "Worker tasks"
                )
                task_duration = health_check.metrics.histogram("task_duration_ms", "Task duration")

                for i in range(operations_per_thread):
                    # 记录指标
                    task_counter.inc()
                    task_duration.observe((i % 10) * 10.0)

                    # 随机更新组件状态
                    if i % 25 == 0:
                        status = HealthStatus.HEALTHY if i % 2 == 0 else HealthStatus.DEGRADED
                        health_check.update_component_status(comp_name, status)

                    # 执行健康检查
                    if i % 10 == 0:
                        health_check.health_check_endpoint()

            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=worker_task, args=(i,)) for i in range(num_threads)]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # 验证没有错误
        self.assertEqual(len(errors), 0)

        # 验证指标
        metrics = health_check.get_metrics_summary()
        counters = metrics["metrics"]["counters"]
        total_tasks = sum(v for k, v in counters.items() if "tasks_total" in k)
        self.assertEqual(total_tasks, num_threads * operations_per_thread)


if __name__ == "__main__":
    unittest.main()
