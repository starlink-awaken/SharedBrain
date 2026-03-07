"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Immunity/organs/health_check.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Health Check ≡ Module
# 内涵 ≝ {Health, Check}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, HealthCheck)}
# 功能 ⊢ {Health_Check, Init_Health, Validate_Check}
# =============================================================================


import importlib.util
import logging
import os
import threading
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

r"""
---
Type: Organ
Status: BETA
Version: 1.0.0
Owner: '@Architect'
Layer: L2
Constraint: "[!!] OBSERVABILITY_FIRST"
Summary: '健康检查器 (HealthCheck)：提供系统健康状态、组件状态和指标摘要的统一端点。'
---
"""

_log = logging.getLogger(__name__)
# 动态导入模块 - 处理带连字符的目录名
_current_dir = os.path.dirname(os.path.abspath(__file__))


# 动态导入模块 - 处理带连字符的目录名
_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.abspath(os.path.join(_current_dir, "../../.."))

# 导入 base_membrane
base_membrane_path = os.path.join(_project_root, "nucleus/Z-Spore/init/base_membrane.py")
spec_bm = importlib.util.spec_from_file_location("base_membrane", base_membrane_path)
base_membrane = importlib.util.module_from_spec(spec_bm)
spec_bm.loader.exec_module(base_membrane)
BaseMembrane = base_membrane.BaseMembrane

# 导入 metrics
metrics_path = os.path.join(_project_root, "nucleus/Z-Spore/engine/metrics.py")
spec_metrics = importlib.util.spec_from_file_location("metrics", metrics_path)
metrics = importlib.util.module_from_spec(spec_metrics)
spec_metrics.loader.exec_module(metrics)
ExternalMetricsRegistry = metrics.MetricsRegistry
get_registry = metrics.get_registry
MetricSnapshot = metrics.MetricSnapshot


class HealthStatus(Enum):
    """健康状态枚举"""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class ComponentInfo:
    """组件信息"""

    name: str
    status: HealthStatus
    version: str = "unknown"
    last_check: float = field(default_factory=time.time)
    error_message: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class HealthCheck(BaseMembrane):
    """健康检查器 - 系统健康状态监控中心"""

    def __init__(self):
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/health_check.py")
        self._external_metrics_registry = get_registry()
        self._components: dict[str, ComponentInfo] = {}
        self._start_time = time.time()
        self._lock = threading.Lock()

        # 注册自身组件
        self.register_component(
            name="health_check",
            version="1.0.0",
            initial_status=HealthStatus.HEALTHY,
        )

    def _parse_status(self, status: HealthStatus | str) -> HealthStatus:
        """将字符串或枚举状态解析为 HealthStatus 枚举"""
        if isinstance(status, HealthStatus):
            return status
        if isinstance(status, str):
            status_map = {
                "healthy": HealthStatus.HEALTHY,
                "degraded": HealthStatus.DEGRADED,
                "unhealthy": HealthStatus.UNHEALTHY,
                "unknown": HealthStatus.UNKNOWN,
            }
            normalized = status.lower()
            if normalized in status_map:
                return status_map[normalized]
            raise ValueError(f"Unknown status string: {status}")
        raise TypeError(f"Status must be HealthStatus or str, got {type(status)}")

    def register_component(
        self,
        name: str,
        version: str = "unknown",
        initial_status: HealthStatus | str = HealthStatus.UNKNOWN,
    ) -> None:
        """注册一个组件用于监控

        Args:
            name: 组件名称
            version: 组件版本
            initial_status: 初始状态，可以是 HealthStatus 枚举或字符串
                          ('healthy', 'degraded', 'unhealthy', 'unknown')
        """
        with self._lock:
            self._components[name] = ComponentInfo(
                name=name,
                status=self._parse_status(initial_status),
                version=version,
            )

    def update_component_status(
        self,
        name: str,
        status: HealthStatus | str,
        error_message: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> bool:
        """更新组件状态

        Args:
            name: 组件名称
            status: 新状态，可以是 HealthStatus 枚举或字符串
                   ('healthy', 'degraded', 'unhealthy', 'unknown')
            error_message: 可选的错误信息
            metadata: 可选的元数据更新
        """
        with self._lock:
            component = self._components.get(name)
            if not component:
                return False
            component.status = self._parse_status(status)
            component.last_check = time.time()
            component.error_message = error_message
            if metadata:
                component.metadata.update(metadata)
            return True

    def get_component_status(self, name: str | None = None) -> dict[str, Any]:
        """
        获取组件状态

        Args:
            name: 组件名称，如果为 None 则返回所有组件

        Returns:
            组件状态信息字典
        """
        with self._lock:
            if name:
                component = self._components.get(name)
                if not component:
                    return {"error": f"Component not found: {name}"}
                return self._component_to_dict(component)
            return {
                "components": {
                    name: self._component_to_dict(comp) for name, comp in self._components.items()
                },
                "total_count": len(self._components),
            }

    def _component_to_dict(self, component: ComponentInfo) -> dict[str, Any]:
        """将组件信息转换为字典"""
        return {
            "name": component.name,
            "status": component.status.value,
            "version": component.version,
            "last_check": component.last_check,
            "last_check_iso": time.strftime(
                "%Y-%m-%dT%H:%M:%SZ", time.gmtime(component.last_check)
            ),
            "error_message": component.error_message,
            "metadata": component.metadata,
        }

    def get_metrics_summary(self) -> dict[str, Any]:
        """
        获取所有指标摘要

        Returns:
            指标摘要字典
        """
        # 从外部 metrics 系统获取快照
        snapshots = self._external_metrics_registry.get_all()

        # 格式化指标
        metrics = {"counters": {}, "gauges": {}, "histograms": {}, "snapshots": []}

        for snapshot in snapshots:
            metrics["snapshots"].append(
                {
                    "name": snapshot.name,
                    "type": snapshot.type,
                    "value": snapshot.value,
                    "labels": snapshot.labels,
                    "timestamp": snapshot.timestamp,
                }
            )

            # 按类型分类
            if snapshot.type == "counter":
                metrics["counters"][snapshot.name] = snapshot.value
            elif snapshot.type == "gauge":
                metrics["gauges"][snapshot.name] = snapshot.value
            elif snapshot.type == "histogram":
                # 获取直方图详细统计
                hist = self._external_metrics_registry.get_by_name(snapshot.name)
                if hist and hasattr(hist, "get_stats"):
                    metrics["histograms"][snapshot.name] = hist.get_stats()

        # 计算 uptime
        uptime_seconds = time.time() - self._start_time

        return {
            "metrics": metrics,
            "uptime": {
                "seconds": uptime_seconds,
                "human_readable": self._format_uptime(uptime_seconds),
            },
            "generated_at": time.time(),
            "generated_at_iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }

    def _format_uptime(self, seconds: float) -> str:
        """格式化 uptime 为人类可读格式"""
        days, remainder = divmod(int(seconds), 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes, secs = divmod(remainder, 60)
        parts = []
        if days > 0:
            parts.append(f"{days}d")
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0:
            parts.append(f"{minutes}m")
        parts.append(f"{secs}s")
        return " ".join(parts)

    def health_check_endpoint(self) -> dict[str, Any]:
        """
        完整健康检查响应

        Returns:
            包含系统整体状态、组件状态和指标的完整健康检查响应
        """
        component_status = self.get_component_status()
        metrics_summary = self.get_metrics_summary()

        # 计算整体健康状态
        overall_status = self._compute_overall_status(component_status)

        return {
            "status": overall_status.value,
            "timestamp": time.time(),
            "timestamp_iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "overall": {
                "status": overall_status.value,
                "healthy_count": sum(
                    1
                    for comp in component_status.get("components", {}).values()
                    if comp["status"] == HealthStatus.HEALTHY.value
                ),
                "degraded_count": sum(
                    1
                    for comp in component_status.get("components", {}).values()
                    if comp["status"] == HealthStatus.DEGRADED.value
                ),
                "unhealthy_count": sum(
                    1
                    for comp in component_status.get("components", {}).values()
                    if comp["status"] == HealthStatus.UNHEALTHY.value
                ),
                "unknown_count": sum(
                    1
                    for comp in component_status.get("components", {}).values()
                    if comp["status"] == HealthStatus.UNKNOWN.value
                ),
            },
            "components": component_status,
            "metrics": metrics_summary,
        }

    def _compute_overall_status(self, component_status: dict[str, Any]) -> HealthStatus:
        """根据组件状态计算整体健康状态"""
        components = component_status.get("components", {})
        if not components:
            return HealthStatus.UNKNOWN

        statuses = [comp["status"] for comp in components.values()]

        if HealthStatus.UNHEALTHY.value in statuses:
            return HealthStatus.UNHEALTHY
        if HealthStatus.DEGRADED.value in statuses:
            return HealthStatus.DEGRADED
        if all(s == HealthStatus.HEALTHY.value for s in statuses):
            return HealthStatus.HEALTHY
        return HealthStatus.UNKNOWN

    @property
    def metrics(self) -> ExternalMetricsRegistry:
        """获取外部指标注册表"""
        return self._external_metrics_registry

    def validate_internal_state(self) -> bool:
        """验证内部状态"""
        return (
            self._external_metrics_registry is not None
            and self._components is not None
            and self._start_time > 0
        )


# 全局单例实例
_health_check_instance: HealthCheck | None = None
_instance_lock = threading.Lock()


def get_health_check() -> HealthCheck:
    """获取健康检查器单例"""
    global _health_check_instance
    if _health_check_instance is None:
        with _instance_lock:
            if _health_check_instance is None:
                _health_check_instance = HealthCheck()
    return _health_check_instance
