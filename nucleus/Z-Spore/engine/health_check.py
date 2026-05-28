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
# 🏥 健康检查系统 (Health Check System)
# 目的: 提供组件健康状态检查和报告功能，实现系统可观测性
import logging
import os
import sqlite3
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


class HealthStatus(Enum):
    """健康状态枚举"""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class HealthCheckResult:
    """单个健康检查结果"""

    name: str
    status: HealthStatus
    message: str = ""
    details: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    duration_ms: float = 0


# 兼容性别名（已弃用，请使用 HealthCheckResult）
HealthCheck = HealthCheckResult


@dataclass
class HealthReport:
    """整体健康报告"""

    status: HealthStatus
    checks: list[HealthCheckResult]
    timestamp: float = field(default_factory=time.time)
    total_duration_ms: float = 0

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "status": self.status.value,
            "timestamp": self.timestamp,
            "total_duration_ms": self.total_duration_ms,
            "checks": [
                {
                    "name": check.name,
                    "status": check.status.value,
                    "message": check.message,
                    "details": check.details,
                    "timestamp": check.timestamp,
                    "duration_ms": check.duration_ms,
                }
                for check in self.checks
            ],
        }


class HealthChecker:
    """健康检查器"""

    def __init__(self):
        self._checks: dict[str, Callable[[], HealthCheck]] = {}
        self._last_report: HealthReport | None = None

    def register(self, name: str, check_func: Callable[[], HealthCheck]) -> None:
        """注册健康检查函数

        Args:
            name: 检查名称
            check_func: 检查函数，返回HealthCheck
        """
        self._checks[name] = check_func

    def unregister(self, name: str) -> None:
        """取消注册健康检查"""
        self._checks.pop(name, None)

    def run_check(self, name: str) -> HealthCheck:
        """运行单个健康检查"""
        if name not in self._checks:
            return HealthCheck(
                name=name, status=HealthStatus.UNKNOWN, message=f"Check '{name}' not found"
            )

        return self._checks[name]()

    def run_all_checks(self) -> HealthReport:
        """运行所有健康检查"""
        start_time = time.perf_counter()
        checks = []

        for name in self._checks:
            check_start = time.perf_counter()
            check = self.run_check(name)
            check.duration_ms = (time.perf_counter() - check_start) * 1000
            checks.append(check)

        # 计算整体状态
        overall_status = self._compute_overall_status(checks)
        total_duration = (time.perf_counter() - start_time) * 1000

        report = HealthReport(
            status=overall_status, checks=checks, total_duration_ms=total_duration
        )

        self._last_report = report
        return report

    def get_last_report(self) -> HealthReport | None:
        """获取最后一次健康报告"""
        return self._last_report

    def _compute_overall_status(self, checks: list[HealthCheck]) -> HealthStatus:
        """计算整体健康状态"""
        if not checks:
            return HealthStatus.UNKNOWN

        # 如果有任何不健康的检查，整体为不健康
        if any(c.status == HealthStatus.UNHEALTHY for c in checks):
            return HealthStatus.UNHEALTHY

        # 如果有任何降级的检查，整体为降级
        if any(c.status == HealthStatus.DEGRADED for c in checks):
            return HealthStatus.DEGRADED

        # 如果有任何未知状态的检查，整体为未知
        if any(c.status == HealthStatus.UNKNOWN for c in checks):
            return HealthStatus.UNKNOWN

        # 否则整体健康
        return HealthStatus.HEALTHY


# 全局健康检查器实例
_global_checker = HealthChecker()


def get_health_checker() -> HealthChecker:
    """获取全局健康检查器"""
    return _global_checker


def check_env_resolver() -> HealthCheck:
    """检查EnvResolver状态"""
    start_time = time.perf_counter()

    try:
        from nucleus.Z_Spore.engine.env_resolver import EnvResolver

        resolver = EnvResolver()
        root = resolver.get_root()

        # 检查根目录是否存在
        if not root.exists():
            return HealthCheck(
                name="env_resolver",
                status=HealthStatus.UNHEALTHY,
                message=f"BOS_ROOT directory does not exist: {root}",
                details={"root": str(root)},
            )

        # 检查配置
        cache_stats = resolver.get_cache_stats() if hasattr(resolver, "get_cache_stats") else {}

        duration_ms = (time.perf_counter() - start_time) * 1000

        return HealthCheck(
            name="env_resolver",
            status=HealthStatus.HEALTHY,
            message="EnvResolver is operational",
            details={
                "root": str(root),
                "cache_size": cache_stats.get("size", 0),
                "cached_keys": cache_stats.get("keys", []),
            },
            duration_ms=duration_ms,
        )

    except ImportError as e:
        return HealthCheck(
            name="env_resolver",
            status=HealthStatus.UNHEALTHY,
            message=f"EnvResolver check failed: {str(e)}",
            duration_ms=(time.perf_counter() - start_time) * 1000,
        )


def check_filesystem() -> HealthCheck:
    """检查文件系统状态"""
    start_time = time.perf_counter()

    try:
        bos_root = os.environ.get("BOS_ROOT")
        if not bos_root:
            return HealthCheck(
                name="filesystem",
                status=HealthStatus.UNHEALTHY,
                message="BOS_ROOT environment variable not set",
                duration_ms=(time.perf_counter() - start_time) * 1000,
            )

        root_path = Path(bos_root)

        # 检查根目录
        if not root_path.exists():
            return HealthCheck(
                name="filesystem",
                status=HealthStatus.UNHEALTHY,
                message=f"BOS_ROOT directory does not exist: {bos_root}",
                duration_ms=(time.perf_counter() - start_time) * 1000,
            )

        # 检查写入权限
        test_file = root_path / ".health_check_tmp"
        try:
            test_file.write_text("test")
            test_file.unlink()
            writeable = True
        except OSError:
            writeable = False

        if not writeable:
            return HealthCheck(
                name="filesystem",
                status=HealthStatus.UNHEALTHY,
                message=f"No write permission in BOS_ROOT: {bos_root}",
                details={"root": bos_root},
                duration_ms=(time.perf_counter() - start_time) * 1000,
            )

        # 检查磁盘空间
        import shutil

        usage = shutil.disk_usage(root_path)
        free_gb = usage.free / (1024**3)
        total_gb = usage.total / (1024**3)
        usage_percent = (usage.used / usage.total) * 100

        status = HealthStatus.HEALTHY
        if usage_percent > 90:
            status = HealthStatus.UNHEALTHY
        elif usage_percent > 75:
            status = HealthStatus.DEGRADED

        duration_ms = (time.perf_counter() - start_time) * 1000

        return HealthCheck(
            name="filesystem",
            status=status,
            message=f"Disk usage: {usage_percent:.1f}%",
            details={
                "root": bos_root,
                "total_gb": f"{total_gb:.1f}",
                "free_gb": f"{free_gb:.1f}",
                "usage_percent": f"{usage_percent:.1f}",
                "writeable": writeable,
            },
            duration_ms=duration_ms,
        )

    except (OSError, ImportError) as e:
        return HealthCheck(
            name="filesystem",
            status=HealthStatus.UNHEALTHY,
            message=f"Filesystem check failed: {str(e)}",
            duration_ms=(time.perf_counter() - start_time) * 1000,
        )


def check_sandbox() -> HealthCheck:
    """检查沙盒状态"""
    start_time = time.perf_counter()

    try:
        from nucleus.Z_Spore.init.base_membrane import _SandboxManager

        stats = _SandboxManager.get_stats()

        # 如果沙盒长时间处于非激活状态，可能有问题
        idle_time = stats.get("idle_time", 0)
        if idle_time > 3600:  # 超过1小时未激活
            status = HealthStatus.DEGRADED
            message = f"Sandbox has been idle for {idle_time:.0f} seconds"
        else:
            status = HealthStatus.HEALTHY
            message = "Sandbox is operational"

        duration_ms = (time.perf_counter() - start_time) * 1000

        return HealthCheck(
            name="sandbox", status=status, message=message, details=stats, duration_ms=duration_ms
        )

    except ImportError as e:
        return HealthCheck(
            name="sandbox",
            status=HealthStatus.UNHEALTHY,
            message=f"Sandbox check failed: {str(e)}",
            duration_ms=(time.perf_counter() - start_time) * 1000,
        )


def check_database() -> HealthCheck:
    """检查数据库状态"""
    start_time = time.perf_counter()

    try:
        bos_root = os.environ.get("BOS_ROOT", ".")
        db_path = os.path.join(bos_root, "data/db/organs/immunity/threats.db")

        if not os.path.exists(db_path):
            return HealthCheck(
                name="database",
                status=HealthStatus.DEGRADED,
                message="Threat database does not exist yet",
                details={"path": db_path},
                duration_ms=(time.perf_counter() - start_time) * 1000,
            )

        # 尝试连接和查询
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 检查表是否存在
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='security_events'"
        )
        table_exists = cursor.fetchone() is not None

        conn.close()

        if not table_exists:
            return HealthCheck(
                name="database",
                status=HealthStatus.DEGRADED,
                message="Security events table does not exist",
                details={"path": db_path},
                duration_ms=(time.perf_counter() - start_time) * 1000,
            )

        duration_ms = (time.perf_counter() - start_time) * 1000

        return HealthCheck(
            name="database",
            status=HealthStatus.HEALTHY,
            message="Database is operational",
            details={"path": db_path, "tables": ["security_events"]},
            duration_ms=duration_ms,
        )

    except (sqlite3.Error, OSError) as e:
        return HealthCheck(
            name="database",
            status=HealthStatus.UNHEALTHY,
            message=f"Database check failed: {str(e)}",
            duration_ms=(time.perf_counter() - start_time) * 1000,
        )


def register_default_checks() -> None:
    """注册默认健康检查"""
    checker = get_health_checker()
    checker.register("env_resolver", check_env_resolver)
    checker.register("filesystem", check_filesystem)
    checker.register("sandbox", check_sandbox)
    checker.register("database", check_database)


def print_health_report(report: HealthReport) -> None:
    """打印健康报告"""
    status_emoji = {
        HealthStatus.HEALTHY: "✅",
        HealthStatus.DEGRADED: "⚠️",
        HealthStatus.UNHEALTHY: "❌",
        HealthStatus.UNKNOWN: "❓",
    }

    _log.info("\n" + "=" * 80)
    _log.info("🏥 B-OS 健康检查报告")
    _log.info("=" * 80)
    _log.info("整体状态: {status_emoji.get(report.status, '❓')} {report.status.value.upper()}")
    _log.info("检查时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(report.timestamp))}")
    _log.info("总耗时: {report.total_duration_ms:.2f} ms")
    _log.info("-" * 80)

    for check in report.checks:
        status_emoji.get(check.status, "❓")
        _log.info("\n{emoji} {check.name.upper()}: {check.status.value}")
        _log.info("   消息: {check.message}")
        _log.info("   耗时: {check.duration_ms:.2f} ms")

        if check.details:
            _log.info("   详情:")
            for _key, value in check.details.items():
                if isinstance(value, list):
                    _log.info("     {key}: {', '.join(map(str, value[:3]))}")
                    if len(value) > 3:
                        _log.info("       (and {len(value)-3} more...)")
                else:
                    _log.info("     {key}: {value}")

    _log.info("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    # 示例：运行健康检查
    register_default_checks()
    checker = get_health_checker()
    report = checker.run_all_checks()
    print_health_report(report)

# Backward-compat alias
get_health_check = get_health_checker
