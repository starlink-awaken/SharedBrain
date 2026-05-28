"""

---

Type: Infrastructure

Status: ACTIVE

Version: 1.0.0

Owner: '@Sage'

Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md

Layer: L3

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# 🚀 性能基准测试套件 (Performance Benchmark Suite)
# 目的: 用于测试和监控关键组件的性能，提供性能分析和优化依据
import logging
import statistics
import time
from collections.abc import Callable
from dataclasses import dataclass
from functools import wraps
from typing import Any

_log = logging.getLogger(__name__)


@dataclass
class BenchmarkResult:
    """基准测试结果"""

    name: str
    iterations: int
    total_time: float
    avg_time: float
    min_time: float
    max_time: float
    std_dev: float
    operations_per_sec: float

    def log_results(self) -> None:
        """打印基准测试结果"""
        _log.info("测试: {self.name}")
        _log.info("  迭代次数: {self.iterations}")
        _log.info("  总耗时: {self.total_time*1000:.2f} ms")
        _log.info("  平均耗时: {self.avg_time*1000:.4f} ms")
        _log.info("  最小耗时: {self.min_time*1000:.4f} ms")
        _log.info("  最大耗时: {self.max_time*1000:.4f} ms")
        _log.info("  标准差: {self.std_dev*1000:.4f} ms")
        _log.info("  吞吐量: {self.operations_per_sec:.2f} ops/sec")


def benchmark(name: str, iterations: int = 1000):
    """基准测试装饰器"""

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> BenchmarkResult:
            times: list[float] = []

            # 预热
            for _ in range(10):
                func(*args, **kwargs)

            # 正式测试
            start_time = time.perf_counter()
            for _ in range(iterations):
                iter_start = time.perf_counter()
                func(*args, **kwargs)
                iter_end = time.perf_counter()
                times.append(iter_end - iter_start)

            end_time = time.perf_counter()

            # 计算统计数据
            total_time = end_time - start_time
            avg_time = statistics.mean(times)
            min_time = min(times)
            max_time = max(times)
            std_dev = statistics.stdev(times) if len(times) > 1 else 0
            ops_per_sec = iterations / total_time if total_time > 0 else 0

            result = BenchmarkResult(
                name=name,
                iterations=iterations,
                total_time=total_time,
                avg_time=avg_time,
                min_time=min_time,
                max_time=max_time,
                std_dev=std_dev,
                operations_per_sec=ops_per_sec,
            )

            return result

        return wrapper

    return decorator


class PerformanceBenchmark:
    """性能基准测试套件"""

    def __init__(self):
        self.results: list[BenchmarkResult] = []

    def add_result(self, result: BenchmarkResult) -> None:
        """添加测试结果"""
        self.results.append(result)

    def print_summary(self) -> None:
        """打印测试摘要"""
        _log.info("\n" + "=" * 80)
        _log.info("📊 性能基准测试摘要")
        _log.info("=" * 80)

        for _result in self.results:
            _log.info("\n测试: {result.name}")
            _log.info("  迭代次数: {result.iterations}")
            _log.info("  总耗时: {result.total_time*1000:.2f} ms")
            _log.info("  平均耗时: {result.avg_time*1000:.4f} ms")
            _log.info("  最小耗时: {result.min_time*1000:.4f} ms")
            _log.info("  最大耗时: {result.max_time*1000:.4f} ms")
            _log.info("  标准差: {result.std_dev*1000:.4f} ms")
            _log.info("  吞吐量: {result.operations_per_sec:.2f} ops/sec")

        _log.info("\n" + "=" * 80 + "\n")

    def to_dict(self) -> list[dict[str, Any]]:
        """转换为字典列表"""
        return [
            {
                "name": r.name,
                "iterations": r.iterations,
                "total_time_ms": r.total_time * 1000,
                "avg_time_ms": r.avg_time * 1000,
                "min_time_ms": r.min_time * 1000,
                "max_time_ms": r.max_time * 1000,
                "std_dev_ms": r.std_dev * 1000,
                "ops_per_sec": r.operations_per_sec,
            }
            for r in self.results
        ]


if __name__ == "__main__":
    # 示例：测试字典访问性能
    benchmark_suite = PerformanceBenchmark()

    @benchmark("dict_access", 10000)
    def test_dict_access():
        d = {"key": "value"}
        return d["key"]

    @benchmark("path_resolution", 1000)
    def test_path_resolution():
        from pathlib import Path

        p = Path("/tmp/test")
        return p / "subdir" / "file.txt"

    @benchmark("string_concat", 10000)
    def test_string_concat():
        return "a" + "b" + "c" + "d"

    # 运行测试
    benchmark_suite.add_result(test_dict_access())
    benchmark_suite.add_result(test_path_resolution())
    benchmark_suite.add_result(test_string_concat())

    # 打印结果
    benchmark_suite.print_summary()
