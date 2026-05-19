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
# Task Monitor ≡ Monitor
# 内涵 ≝ {Task, Monitor}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TaskMonitor)}
# 功能 ⊢ {Task_Monitor, Init_Task, Validate_Monitor}
# =============================================================================

"""
---
domain: D-Monitoring
layer: organ
status: active
Version: 1.0.0
Owner: '@Copilot'
Summary: TaskMonitor - subscribes to TASK_* events and tracks task metrics.
---

任务执行监控器 - 订阅 TASK_CREATED, TASK_STARTED, TASK_COMPLETED, TASK_FAILED 事件
"""


import logging
import time
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.event_bus import (
    BosEvent,
    EventBus,
    EventType,
)

_log = logging.getLogger(__name__)

__all__ = ["TaskMonitor", "TaskStatus"]


class TaskStatus(StrEnum):
    """任务状态枚举 - 提供类型安全的任务状态定义。"""
    CREATED = "created"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class TaskMetric:
    """任务执行指标"""
    task_id: str
    created_at: float
    started_at: float | None = None
    completed_at: float | None = None
    duration: float | None = None
    status: TaskStatus = TaskStatus.CREATED
    error: str | None = None
    source: str = ""


class TaskMonitor(BaseMembrane):
    """任务执行监控器 - 订阅 TASK_* 事件"""

    _instance: TaskMonitor | None = None

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/task_monitor.py")
        self._task_metrics: dict[str, TaskMetric] = {}
        self._completed_count: int = 0
        self._failed_count: int = 0
        self._setup_subscriptions()

    @classmethod
    def get_instance(cls) -> TaskMonitor:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _setup_subscriptions(self) -> None:
        """订阅所有任务相关事件"""
        event_bus = EventBus()

        # 任务创建
        event_bus.subscribe(
            EventType.TASK_CREATED,
            self._on_task_created,
        )

        # 任务开始
        event_bus.subscribe(
            EventType.TASK_STARTED,
            self._on_task_started,
        )

        # 任务完成
        event_bus.subscribe(
            EventType.TASK_COMPLETED,
            self._on_task_completed,
        )

        # 任务失败
        event_bus.subscribe(
            EventType.TASK_FAILED,
            self._on_task_failed,
        )

        _log.info("[TaskMonitor] Subscribed to TASK_* events")

    def _on_task_created(self, event: BosEvent) -> None:
        """处理任务创建事件"""
        task_id = event.payload.get("task_id")
        if not task_id:
            _log.debug("[TaskMonitor] TASK_CREATED missing task_id")
            return

        self._task_metrics[task_id] = TaskMetric(
            task_id=task_id,
            created_at=event.timestamp.timestamp() if isinstance(event.timestamp, datetime) else time.time(),
            status=TaskStatus.CREATED,
            source=event.source,
        )
        _log.info("[TaskMonitor] Task created: %s", task_id)

    def _on_task_started(self, event: BosEvent) -> None:
        """处理任务开始事件"""
        task_id = event.payload.get("task_id")
        if not task_id:
            return

        metric = self._task_metrics.get(task_id)
        if metric:
            metric.started_at = event.timestamp.timestamp() if isinstance(event.timestamp, datetime) else time.time()
            metric.status = TaskStatus.RUNNING
        else:
            # 如果没有创建记录，也创建一个
            self._task_metrics[task_id] = TaskMetric(
                task_id=task_id,
                created_at=event.timestamp.timestamp() if isinstance(event.timestamp, datetime) else time.time(),
                started_at=event.timestamp.timestamp() if isinstance(event.timestamp, datetime) else time.time(),
                status=TaskStatus.RUNNING,
                source=event.source,
            )
        _log.debug("[TaskMonitor] Task started: %s", task_id)

    def _on_task_completed(self, event: BosEvent) -> None:
        """处理任务完成事件 - 计算延迟等指标"""
        task_id = event.payload.get("task_id")
        if not task_id:
            return

        metric = self._task_metrics.get(task_id)
        if metric:
            completed_at = event.timestamp.timestamp() if isinstance(event.timestamp, datetime) else time.time()
            metric.completed_at = completed_at
            metric.status = TaskStatus.COMPLETED

            if metric.started_at:
                metric.duration = completed_at - metric.started_at

            self._completed_count += 1

            # 导出 Prometheus 指标
            self._export_task_metric(metric)
            _log.info(
                "[TaskMonitor] Task completed: %s (duration: %.3fs)",
                task_id,
                metric.duration or 0,
            )
        else:
            _log.debug("[TaskMonitor] TASK_COMPLETED for unknown task: %s", task_id)

    def _on_task_failed(self, event: BosEvent) -> None:
        """处理任务失败事件"""
        task_id = event.payload.get("task_id")
        error_msg = event.payload.get("error", "Unknown error")

        if not task_id:
            return

        metric = self._task_metrics.get(task_id)
        if metric:
            completed_at = event.timestamp.timestamp() if isinstance(event.timestamp, datetime) else time.time()
            metric.completed_at = completed_at
            metric.status = TaskStatus.FAILED
            metric.error = error_msg

            if metric.started_at:
                metric.duration = completed_at - metric.started_at

            self._failed_count += 1
            _log.warning(
                "[TaskMonitor] Task failed: %s (error: %s, duration: %.3fs)",
                task_id,
                error_msg,
                metric.duration or 0,
            )
        else:
            _log.warning("[TaskMonitor] TASK_FAILED for unknown task: %s", task_id)

    def _export_task_metric(self, metric: TaskMetric) -> None:
        """导出任务指标到 Prometheus"""
        try:
            from organs.D_Monitoring.organs.exporters.grafana_exporter import GrafanaExporter

            exporter = GrafanaExporter.get_instance()
            # 通知 GrafanaExporter 更新任务指标
            if hasattr(exporter, "metric_tasks_completed"):
                exporter.metric_tasks_completed.inc()
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.warning("[TaskMonitor] Failed to export metric to GrafanaExporter: %s", e)

    def get_task_metric(self, task_id: str) -> TaskMetric | None:
        """获取指定任务的指标"""
        return self._task_metrics.get(task_id)

    def get_pending_count(self) -> int:
        """获取待处理任务数"""
        return sum(1 for m in self._task_metrics.values() if m.status == "created")

    def get_running_count(self) -> int:
        """获取运行中任务数"""
        return sum(1 for m in self._task_metrics.values() if m.status == "running")

    def get_completed_count(self) -> int:
        """获取已完成任务数"""
        return self._completed_count

    def get_failed_count(self) -> int:
        """获取失败任务数"""
        return self._failed_count

    def get_summary(self) -> dict[str, Any]:
        """获取监控摘要"""
        return {
            "total_tracked": len(self._task_metrics),
            "pending": self.get_pending_count(),
            "running": self.get_running_count(),
            "completed": self._completed_count,
            "failed": self._failed_count,
        }
