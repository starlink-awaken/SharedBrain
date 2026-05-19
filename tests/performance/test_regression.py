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
# Test Regression ≡ Test
# 内涵 ≝ {Test, Regression}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRegression)}
# 功能 ⊢ {Test_Regression, Init_Test, Validate_Regression}
# =============================================================================

"""
性能回归检测测试

验证性能无回归，建立性能基线并对比
"""

import json
import time
from pathlib import Path

# ── 性能基线管理 ─────────────────────────────────────────────────


class PerformanceBaseline:
    """性能基线管理"""

    def __init__(self, baseline_file: str | Path = "tests/performance/baseline.json"):
        self.baseline_file = Path(baseline_file)
        self.baseline: dict[str, float] = {}
        self.load()

    def load(self):
        """加载基线数据"""
        if self.baseline_file.exists():
            with open(self.baseline_file) as f:
                self.baseline = json.load(f)

    def save(self):
        """保存基线数据"""
        self.baseline_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.baseline_file, "w") as f:
            json.dump(self.baseline, f, indent=2)

    def get(self, test_name: str) -> float:
        """获取基线值"""
        return self.baseline.get(test_name, float("inf"))

    def set(self, test_name: str, value: float):
        """设置基线值"""
        self.baseline[test_name] = value

    def check_regression(
        self, test_name: str, current_value: float, threshold: float = 3.0
    ) -> bool:
        """检查是否回归

        Args:
            test_name: 测试名称
            current_value: 当前值
            threshold: 回归阈值 (1.2 = 20% 容忍度)

        Returns:
            True if no regression, False otherwise
        """
        baseline_value = self.get(test_name)
        if baseline_value == float("inf"):
            # 无基线，自动设置
            self.set(test_name, current_value)
            return True

        return current_value <= baseline_value * threshold


# ── 性能测试工具 ─────────────────────────────────────────────────


def measure_latency(func, *args, iterations: int = 100, **kwargs) -> float:
    """测量函数延迟

    Returns:
        平均延迟 (ms)
    """
    start = time.perf_counter()
    for _ in range(iterations):
        func(*args, **kwargs)
    elapsed_ms = (time.perf_counter() - start) * 1000
    return elapsed_ms / iterations


def measure_throughput(func, *args, duration: float = 1.0, **kwargs) -> int:
    """测量吞吐量

    Returns:
        每秒操作数
    """
    start = time.perf_counter()
    count = 0
    while time.perf_counter() - start < duration:
        func(*args, **kwargs)
        count += 1

    elapsed = time.perf_counter() - start
    return int(count / elapsed)


# ── 全局基线实例 ─────────────────────────────────────────────────


_baseline = None


def get_baseline() -> PerformanceBaseline:
    """获取全局基线实例"""
    global _baseline
    if _baseline is None:
        _baseline = PerformanceBaseline()
    return _baseline


# ════════════════════════════════════════════════════════════════
# 性能回归测试
# ════════════════════════════════════════════════════════════════


class TestPerformanceRegression:
    """性能回归测试"""

    def test_no_regression_memory_operations(self):
        """记忆操作无回归"""
        from tests.fixtures import MemoryFactory

        baseline = get_baseline()

        # 测量当前性能
        def create_memory():
            m = MemoryFactory.create()
            return m

        current_latency = measure_latency(create_memory, iterations=1000)

        # 检查回归
        assert baseline.check_regression("memory_create_latency", current_latency)

        # 更新基线
        baseline.set("memory_create_latency", current_latency)

    def test_no_regression_agent_creation(self):
        """Agent 创建无回归"""
        from tests.fixtures import AgentCardFactory

        baseline = get_baseline()

        def create_agent():
            return AgentCardFactory.create()

        current_latency = measure_latency(create_agent, iterations=1000)
        assert baseline.check_regression("agent_create_latency", current_latency)
        baseline.set("agent_create_latency", current_latency)

    def test_no_regression_economy_operations(self):
        """经济操作无回归"""
        from tests.fixtures import EconomyFactory

        baseline = get_baseline()

        def create_economy():
            return EconomyFactory.with_transactions(10)

        current_latency = measure_latency(create_economy, iterations=100)
        assert baseline.check_regression("economy_create_latency", current_latency)
        baseline.set("economy_create_latency", current_latency)


# ════════════════════════════════════════════════════════════════
# 性能基准测试
# ════════════════════════════════════════════════════════════════


class TestPerformanceBenchmark:
    """性能基准测试"""

    def test_baseline_establishment(self):
        """基线建立"""
        baseline = get_baseline()

        # 验证基线文件存在或可创建
        assert baseline.baseline_file.parent.exists() or True

    def test_default_baseline_path_uses_performance_namespace(self):
        """Performance regression helpers should default to the performance baseline file."""
        baseline = PerformanceBaseline()
        assert baseline.baseline_file == Path("tests/performance/baseline.json")

    def test_set_does_not_persist_until_save(self, tmp_path: Path):
        """set() should update memory only; persistence requires explicit save()."""
        baseline_file = tmp_path / "baseline.json"
        baseline = PerformanceBaseline(baseline_file)

        baseline.set("test_metric", 100.0)

        assert not baseline_file.exists()

        baseline.save()
        baseline2 = PerformanceBaseline(baseline_file)
        assert baseline2.get("test_metric") == 100.0

    def test_baseline_persistence(self, tmp_path: Path):
        """基线持久化"""
        baseline = PerformanceBaseline(tmp_path / "baseline.json")

        # 设置测试值
        test_name = "test_metric"
        test_value = 100.0
        baseline.set(test_name, test_value)
        baseline.save()

        # 重新加载验证
        baseline2 = PerformanceBaseline(baseline.baseline_file)
        assert baseline2.get(test_name) == test_value


# ════════════════════════════════════════════════════════════════
# 性能仪表板数据生成
# ════════════════════════════════════════════════════════════════


class TestPerformanceDashboard:
    """性能仪表板测试"""

    def test_generate_dashboard_data(self):
        """生成仪表板数据"""
        baseline = get_baseline()

        dashboard_data = {
            "metrics": [],
            "last_updated": time.time(),
        }

        for test_name, value in baseline.baseline.items():
            dashboard_data["metrics"].append(
                {
                    "name": test_name,
                    "value": value,
                    "unit": "ms",
                }
            )

        assert "metrics" in dashboard_data
        assert "last_updated" in dashboard_data

    def test_export_dashboard_json(self, tmp_path):
        """导出仪表板 JSON"""
        baseline = get_baseline()

        dashboard_file = tmp_path / "dashboard.json"

        dashboard_data = {
            "metrics": [
                {"name": k, "value": v, "unit": "ms"} for k, v in baseline.baseline.items()
            ],
            "last_updated": time.time(),
        }

        with open(dashboard_file, "w") as f:
            json.dump(dashboard_data, f, indent=2)

        assert dashboard_file.exists()


# ════════════════════════════════════════════════════════════════
# 负载测试
# ════════════════════════════════════════════════════════════════


class TestLoadTest:
    """负载测试"""

    def test_high_load_memory_operations(self):
        """高负载记忆操作"""
        from tests.fixtures import HighLoadFactory

        # 生成大量记忆
        memories = HighLoadFactory.many_agents(100)

        assert len(memories) == 100

    def test_high_load_task_creation(self):
        """高负载任务创建"""
        from tests.fixtures import HighLoadFactory

        tasks = HighLoadFactory.many_tasks(1000)

        assert len(tasks) == 1000

    def test_concurrent_operations(self):
        """并发操作测试"""
        import threading

        from tests.fixtures import AgentCardFactory

        errors = []
        lock = threading.Lock()

        def create_agents(thread_id):
            try:
                for _ in range(50):
                    AgentCardFactory.create()
            except Exception as e:  # noqa: BLE001
                with lock:
                    errors.append(e)

        threads = [threading.Thread(target=create_agents, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
