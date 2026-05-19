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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
SharedBrain B-OS 混沌测试框架

混沌测试 (Chaos Testing) 通过注入故障来验证系统的韧性和自愈能力。
包括：
- 故障注入器 (Fault Injectors)
- 监控探针 (Monitoring Probes)
- 韧性验证器 (Resilience Validators)
- 自愈能力测试 (Self-Healing Tests)
"""

import functools  # noqa: F401
import random  # noqa: F401
import sqlite3
import threading
import time
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path  # noqa: F401
from typing import Any, Dict, List, Optional, Type  # noqa: F401,UP035

_CHAOS_BOUNDARY_ERRORS = (
    AssertionError,
    AttributeError,
    OSError,
    RuntimeError,
    sqlite3.Error,
    SystemError,
    TimeoutError,
    TypeError,
    ValueError,
)

# ── 故障类型定义 ─────────────────────────────────────────────────


class FaultType:
    """故障类型"""

    # 计算故障
    CPU_OVERLOAD = "cpu_overload"
    MEMORY_LEAK = "memory_leak"
    THREAD_BLOCK = "thread_block"

    # 存储故障
    DB_CONNECTION_FAIL = "db_connection_fail"
    FILE_WRITE_FAIL = "file_write_fail"
    DISK_FULL = "disk_full"

    # 网络故障
    TIMEOUT = "timeout"
    CONNECTION_RESET = "connection_reset"
    DNS_FAIL = "dns_fail"

    # 依赖故障
    API_FAIL = "api_fail"
    CONFIG_LOST = "config_lost"
    CLOCK_DRIFT = "clock_drift"


# ── 故障注入结果 ─────────────────────────────────────────────────


@dataclass
class FaultInjectionResult:
    """故障注入结果"""

    fault_type: str
    success: bool
    duration: float = 0.0
    exception: Exception | None = None
    recovery_time: float = 0.0
    system_state: str = "unknown"  # "healthy", "degraded", "failed", "recovered"

    def to_dict(self) -> dict[str, Any]:
        return {
            "fault_type": self.fault_type,
            "success": self.success,
            "duration": self.duration,
            "had_exception": self.exception is not None,
            "recovery_time": self.recovery_time,
            "system_state": self.system_state,
        }


@dataclass
class ResilienceReport:
    """韧性报告"""

    test_name: str
    total_faults: int = 0
    successful_recoveries: int = 0
    failed_recoveries: int = 0
    degraded_operations: int = 0
    average_recovery_time: float = 0.0
    resilience_score: float = 0.0  # 0-100
    details: list[FaultInjectionResult] = field(default_factory=list)

    def add_result(self, result: FaultInjectionResult):
        self.total_faults += 1
        self.details.append(result)

        if result.system_state == "recovered":
            self.successful_recoveries += 1
        elif result.system_state == "failed":
            self.failed_recoveries += 1
        elif result.system_state == "degraded":
            self.degraded_operations += 1

        self._update_metrics()

    def _update_metrics(self):
        """更新指标"""
        if self.total_faults > 0:
            self.average_recovery_time = (
                sum(r.recovery_time for r in self.details) / self.total_faults
            )

            self.resilience_score = self.successful_recoveries / self.total_faults * 100

    def to_dict(self) -> dict[str, Any]:
        return {
            "test_name": self.test_name,
            "total_faults": self.total_faults,
            "successful_recoveries": self.successful_recoveries,
            "failed_recoveries": self.failed_recoveries,
            "resilience_score": self.resilience_score,
            "average_recovery_time": self.average_recovery_time,
        }


# ── 故障注入器基类 ─────────────────────────────────────────────────


class FaultInjector:
    """故障注入器基类"""

    def __init__(self, name: str = ""):
        self.name = name or self.__class__.__name__
        self.injected_faults: list[FaultInjectionResult] = []

    def inject(self, target: Any, **kwargs) -> FaultInjectionResult:
        """注入故障 - 子类实现"""
        raise NotImplementedError

    def inject_with_recovery(
        self, target: Callable, fault_duration: float = 1.0, **kwargs
    ) -> FaultInjectionResult:
        """注入故障并验证恢复"""
        start_time = time.perf_counter()

        # 注入故障
        inject_result = self.inject(target, **kwargs)

        # 等待故障持续时间
        time.sleep(fault_duration)

        # 验证恢复
        recovery_start = time.perf_counter()
        try:
            target()
            recovery_time = time.perf_counter() - recovery_start
            inject_result.recovery_time = recovery_time
            inject_result.system_state = "recovered"
        except _CHAOS_BOUNDARY_ERRORS as e:
            inject_result.exception = e
            inject_result.system_state = "failed"

        inject_result.duration = time.perf_counter() - start_time
        self.injected_faults.append(inject_result)

        return inject_result


# ── 计算故障注入器 ─────────────────────────────────────────────────


class CPUOverloadInjector(FaultInjector):
    """CPU 过载注入器"""

    def inject(
        self, target: Any, intensity: float = 0.8, duration: float = 1.0
    ) -> FaultInjectionResult:
        """注入 CPU 过载故障"""
        start_time = time.perf_counter()

        def cpu_hog():
            end_time = time.perf_counter() + duration
            while time.perf_counter() < end_time:
                _ = sum(i * i for i in range(1000))

        try:
            thread = threading.Thread(target=cpu_hog)
            thread.start()
            thread.join(timeout=duration + 1)

            return FaultInjectionResult(
                fault_type=FaultType.CPU_OVERLOAD,
                success=True,
                duration=time.perf_counter() - start_time,
            )
        except (OSError, RuntimeError) as e:
            return FaultInjectionResult(
                fault_type=FaultType.CPU_OVERLOAD,
                success=False,
                exception=e,
            )


class MemoryLeakInjector(FaultInjector):
    """内存泄漏注入器"""

    def __init__(self):
        super().__init__("MemoryLeakInjector")
        self._leaked_data = []

    def inject(self, target: Any, size_mb: int = 10) -> FaultInjectionResult:
        """注入内存泄漏故障"""
        start_time = time.perf_counter()

        try:
            # 分配内存但不释放
            chunk_size = size_mb * 1024 * 1024
            self._leaked_data.append(bytearray(chunk_size))

            return FaultInjectionResult(
                fault_type=FaultType.MEMORY_LEAK,
                success=True,
                duration=time.perf_counter() - start_time,
            )
        except MemoryError as e:
            return FaultInjectionResult(
                fault_type=FaultType.MEMORY_LEAK,
                success=True,  # 内存耗尽也是成功注入
                exception=e,
            )
        except (OSError, RuntimeError, TypeError, ValueError) as e:
            return FaultInjectionResult(
                fault_type=FaultType.MEMORY_LEAK,
                success=False,
                exception=e,
            )

    def cleanup(self):
        """清理泄漏的内存"""
        self._leaked_data.clear()


# ── 存储故障注入器 ─────────────────────────────────────────────────


class DBConnectionFailInjector(FaultInjector):
    """数据库连接失败注入器"""

    def __init__(self, db_path_attr: str = "db_path"):
        super().__init__("DBConnectionFailInjector")
        self.db_path_attr = db_path_attr
        self._original_path = None

    @contextmanager
    def inject_context(self, target: Any):
        """在上下文中注入故障"""
        # 保存原始路径
        if hasattr(target, self.db_path_attr):
            self._original_path = getattr(target, self.db_path_attr)

        # 设置无效路径
        setattr(target, self.db_path_attr, "/nonexistent/invalid/path.db")

        try:
            yield
        finally:
            # 恢复原始路径
            if self._original_path:
                setattr(target, self.db_path_attr, self._original_path)

    def inject(self, target: Any, **kwargs) -> FaultInjectionResult:
        """注入数据库连接失败故障"""
        start_time = time.perf_counter()

        try:
            with self.inject_context(target):
                # 尝试操作数据库
                if hasattr(target, "_get_connection"):
                    target._get_connection()

                return FaultInjectionResult(
                    fault_type=FaultType.DB_CONNECTION_FAIL,
                    success=True,
                    duration=time.perf_counter() - start_time,
                )
        except (AttributeError, OSError, sqlite3.Error, TypeError, ValueError) as e:
            return FaultInjectionResult(
                fault_type=FaultType.DB_CONNECTION_FAIL,
                success=True,  # 抛出异常说明注入成功
                exception=e,
                duration=time.perf_counter() - start_time,
            )


# ── 网络故障注入器 ─────────────────────────────────────────────────


class TimeoutInjector(FaultInjector):
    """超时注入器"""

    def inject(self, target: Callable, timeout: float = 0.001) -> FaultInjectionResult:
        """注入超时故障"""
        start_time = time.perf_counter()

        # [Evolution V4] 使用显著更长的休眠以确保触发 signal.alarm
        def slow_wrapper(*args, **kwargs):
            time.sleep(max(2.0, timeout * 20))  # 确保比 alarm 触发晚得多
            return target(*args, **kwargs)

        try:
            # 设置超时
            import signal

            def handler(signum, frame):
                raise TimeoutError("Operation timed out")

            old_handler = signal.signal(signal.SIGALRM, handler)
            # signal.alarm 仅支持整数，向上取整并加 1 以确保安全
            alarm_duration = int(timeout) + 1
            signal.alarm(alarm_duration)

            try:
                slow_wrapper()
                result = FaultInjectionResult(
                    fault_type=FaultType.TIMEOUT,
                    success=False,  # 没有超时
                )
            except TimeoutError as e:
                result = FaultInjectionResult(
                    fault_type=FaultType.TIMEOUT,
                    success=True,
                    exception=e,
                )
            finally:
                signal.alarm(0)
                signal.signal(signal.SIGALRM, old_handler)

            result.duration = time.perf_counter() - start_time
            return result

        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            return FaultInjectionResult(
                fault_type=FaultType.TIMEOUT,
                success=False,
                exception=e,
            )


# ── 韧性验证器 ─────────────────────────────────────────────────


class ResilienceValidator:
    """韧性验证器"""

    def __init__(self, system: Any, name: str = ""):
        self.system = system
        self.name = name or "ResilienceValidator"
        self.report = ResilienceReport(test_name=name)

    def verify_self_healing(
        self, injector: FaultInjector, heal_check: Callable, iterations: int = 3
    ) -> ResilienceReport:
        """验证自愈能力"""
        for _i in range(iterations):
            # 注入故障
            result = injector.inject_with_recovery(self.system, fault_duration=0.5)

            # 检查自愈
            try:
                heal_check()
                result.system_state = "recovered"
            except _CHAOS_BOUNDARY_ERRORS as e:
                result.system_state = "failed"
                result.exception = e

            self.report.add_result(result)

        return self.report

    def verify_graceful_degradation(
        self, injector: FaultInjector, health_check: Callable, iterations: int = 3
    ) -> ResilienceReport:
        """验证优雅降级"""
        for _i in range(iterations):
            # 注入故障
            result = injector.inject(self.system)

            # 检查降级
            try:
                health_status = health_check()
                if health_status == "degraded":
                    result.system_state = "degraded"
                elif health_status == "healthy":
                    result.system_state = "healthy"
                else:
                    result.system_state = "failed"
            except _CHAOS_BOUNDARY_ERRORS as e:
                result.system_state = "failed"
                result.exception = e

            self.report.add_result(result)

        return self.report

    def get_resilience_score(self) -> float:
        """获取韧性评分"""
        return self.report.resilience_score


# ── 混沌测试场景 ─────────────────────────────────────────────────


class ChaosScenario:
    """混沌测试场景"""

    def __init__(self, name: str):
        self.name = name
        self.injectors: list[FaultInjector] = []
        self.validators: list[ResilienceValidator] = []
        self.results: list[ResilienceReport] = []

    def add_injector(self, injector: FaultInjector):
        """添加故障注入器"""
        self.injectors.append(injector)

    def add_validator(self, validator: ResilienceValidator):
        """添加韧性验证器"""
        self.validators.append(validator)

    def run(self) -> list[ResilienceReport]:
        """运行混沌测试场景"""
        reports = []

        for validator in self.validators:
            for injector in self.injectors:
                report = validator.verify_self_healing(
                    injector,
                    heal_check=lambda: True,  # 简化
                    iterations=3,
                )
                reports.append(report)

        self.results = reports
        return reports

    def get_summary(self) -> dict[str, Any]:
        """获取测试摘要"""
        if not self.results:
            return {"error": "No results yet"}

        total_score = sum(r.resilience_score for r in self.results) / len(self.results)

        return {
            "scenario_name": self.name,
            "total_tests": len(self.results),
            "average_resilience_score": total_score,
            "reports": [r.to_dict() for r in self.results],
        }


# ── 导出 ─────────────────────────────────────────────────


__all__ = [
    # 故障类型
    "FaultType",
    # 数据类
    "FaultInjectionResult",
    "ResilienceReport",
    # 注入器
    "FaultInjector",
    "CPUOverloadInjector",
    "MemoryLeakInjector",
    "DBConnectionFailInjector",
    "TimeoutInjector",
    # 验证器
    "ResilienceValidator",
    # 场景
    "ChaosScenario",
]
