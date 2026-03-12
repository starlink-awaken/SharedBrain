"""
---
Type: Gene
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L0
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for audit_logger.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Audit Logger ≡ Module
# 内涵 ≝ {Audit, Logger}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, AuditLogger)}
# 功能 ⊢ {Audit_Logger, Init_Audit, Validate_Logger}
# =============================================================================


"""
审计日志记录器

本模块实现了 Membrane 审计日志记录器，负责：
1. 记录 Membrane 相关事件
2. 支持持久化存储
3. 支持查询和过滤
4. 支持日志轮转
"""

import json
import logging
import threading
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


class AuditEventType(Enum):
    """审计事件类型"""

    OPERATION_VALIDATED = "operation_validated"
    CONSTRAINT_VIOLATION = "constraint_violation"
    TRIGGER_EXECUTED = "trigger_executed"
    HOOK_EXECUTED = "hook_executed"
    SPEC_LOADED = "spec_loaded"
    ACCESS_GRANTED = "access_granted"
    ACCESS_DENIED = "access_denied"
    RESOURCE_LIMIT_EXCEEDED = "resource_limit_exceeded"
    CUSTOM = "custom"


@dataclass
class AuditEvent:
    """审计事件"""

    id: str
    event_type: AuditEventType
    timestamp: datetime
    source: str
    target: str
    operation_id: str
    details: dict[str, Any] = field(default_factory=dict)
    result: str = "success"  # success, failure, warning
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "event_type": self.event_type.value,
            "timestamp": self.timestamp.isoformat(),
            "source": self.source,
            "target": self.target,
            "operation_id": self.operation_id,
            "details": self.details,
            "result": self.result,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict) -> AuditEvent:
        """从字典创建"""
        timestamp = data.get("timestamp", datetime.now())
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)

        event_type = data.get("event_type", "custom")
        if isinstance(event_type, str):
            event_type = AuditEventType(event_type)

        return cls(
            id=data.get("id", ""),
            event_type=event_type,
            timestamp=timestamp,
            source=data.get("source", ""),
            target=data.get("target", ""),
            operation_id=data.get("operation_id", ""),
            details=data.get("details", {}),
            result=data.get("result", "success"),
            metadata=data.get("metadata", {}),
        )

    def to_json(self) -> str:
        """转换为 JSON 字符串"""
        return json.dumps(self.to_dict(), ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str: str) -> AuditEvent:
        """从 JSON 字符串创建"""
        return cls.from_dict(json.loads(json_str))


class AuditLogger:
    """
    审计日志记录器

    职责:
    1. 记录 Membrane 相关事件
    2. 支持持久化存储 (JSON 文件)
    3. 支持查询和过滤
    4. 支持日志轮转

    线程安全：是
    """

    def __init__(
        self, log_dir: str = None, max_events: int = 10000, enable_persistence: bool = False
    ):
        """
        初始化审计日志记录器

        Args:
            log_dir: 日志目录，如果为 None 则不使用持久化
            max_events: 内存中保留的最大事件数量
            enable_persistence: 是否启用持久化
        """
        self._events: list[AuditEvent] = []
        self._lock = threading.RLock()
        self._max_events = max_events
        self._enable_persistence = enable_persistence
        self._log_dir = Path(log_dir) if log_dir else None
        self._current_log_file = None

        if self._enable_persistence and self._log_dir:
            self._log_dir.mkdir(parents=True, exist_ok=True)
            self._rotate_log_file()

        _log.info(
            f"AuditLogger initialized (persistence={enable_persistence}, " f"log_dir={log_dir})"
        )

    def log(self, event: AuditEvent) -> None:
        """
        记录审计事件

        Args:
            event: 审计事件
        """
        with self._lock:
            self._events.append(event)

            # 限制内存中的事件数量
            if len(self._events) > self._max_events:
                self._events = self._events[-self._max_events // 2 :]

            # 持久化
            if self._enable_persistence and self._current_log_file:
                self._write_event(event)

        # 异步日志记录到 logging 系统
        self._log_to_logging(event)

    def log_operation_validated(
        self, operation_id: str, source: str, target: str, success: bool, details: dict = None
    ) -> None:
        """记录操作验证事件"""
        event = AuditEvent(
            id=f"audit_{operation_id}_{datetime.now().timestamp()}",
            event_type=AuditEventType.OPERATION_VALIDATED,
            timestamp=datetime.now(),
            source=source,
            target=target,
            operation_id=operation_id,
            details=details or {},
            result="success" if success else "failure",
        )
        self.log(event)

    def log_constraint_violation(
        self,
        operation_id: str,
        source: str,
        target: str,
        constraint_id: str,
        message: str,
        severity: str = "error",
    ) -> None:
        """记录约束违反事件"""
        event = AuditEvent(
            id=f"audit_violation_{operation_id}_{datetime.now().timestamp()}",
            event_type=AuditEventType.CONSTRAINT_VIOLATION,
            timestamp=datetime.now(),
            source=source,
            target=target,
            operation_id=operation_id,
            details={"constraint_id": constraint_id, "message": message, "severity": severity},
            result="failure",
        )
        self.log(event)

    def log_trigger_executed(
        self, trigger_id: str, source: str, target: str, success: bool, result: Any = None
    ) -> None:
        """记录触发器执行事件"""
        event = AuditEvent(
            id=f"audit_trigger_{trigger_id}_{datetime.now().timestamp()}",
            event_type=AuditEventType.TRIGGER_EXECUTED,
            timestamp=datetime.now(),
            source=source,
            target=target,
            operation_id=trigger_id,
            details={"result": str(result)} if result else {},
            result="success" if success else "failure",
        )
        self.log(event)

    def log_hook_executed(
        self, hook_name: str, phase: str, operation_id: str, success: bool
    ) -> None:
        """记录钩子执行事件"""
        event = AuditEvent(
            id=f"audit_hook_{hook_name}_{datetime.now().timestamp()}",
            event_type=AuditEventType.HOOK_EXECUTED,
            timestamp=datetime.now(),
            source=phase,
            target=hook_name,
            operation_id=operation_id,
            details={"phase": phase},
            result="success" if success else "failure",
        )
        self.log(event)

    def log_spec_loaded(self, spec_name: str, spec_version: str, spec_path: str) -> None:
        """记录规范加载事件"""
        event = AuditEvent(
            id=f"audit_spec_{spec_name}_{datetime.now().timestamp()}",
            event_type=AuditEventType.SPEC_LOADED,
            timestamp=datetime.now(),
            source=spec_path,
            target=spec_name,
            operation_id="spec_load",
            details={"version": spec_version, "path": spec_path},
            result="success",
        )
        self.log(event)

    def log_access_denied(self, operation_id: str, source: str, target: str, reason: str) -> None:
        """记录访问拒绝事件"""
        event = AuditEvent(
            id=f"audit_access_denied_{operation_id}_{datetime.now().timestamp()}",
            event_type=AuditEventType.ACCESS_DENIED,
            timestamp=datetime.now(),
            source=source,
            target=target,
            operation_id=operation_id,
            details={"reason": reason},
            result="failure",
        )
        self.log(event)

    def get_events(
        self,
        event_type: AuditEventType = None,
        since: datetime = None,
        until: datetime = None,
        source: str = None,
        target: str = None,
        result: str = None,
        limit: int = 100,
    ) -> list[AuditEvent]:
        """
        查询审计事件

        Args:
            event_type: 按事件类型过滤
            since: 按起始时间过滤
            until: 按结束时间过滤
            source: 按来源过滤
            target: 按目标过滤
            result: 按结果过滤
            limit: 限制返回数量

        Returns:
            List[AuditEvent]: 事件列表
        """
        with self._lock:
            events = list(self._events)

        # 应用过滤器
        if event_type:
            events = [e for e in events if e.event_type == event_type]
        if since:
            events = [e for e in events if e.timestamp >= since]
        if until:
            events = [e for e in events if e.timestamp <= until]
        if source:
            events = [e for e in events if source in e.source]
        if target:
            events = [e for e in events if target in e.target]
        if result:
            events = [e for e in events if e.result == result]

        # 限制数量
        events = events[-limit:]

        return events

    def get_all_events(self) -> list[AuditEvent]:
        """获取所有事件"""
        with self._lock:
            return list(self._events)

    def clear_events(self) -> int:
        """
        清除所有事件

        Returns:
            int: 清除的事件数量
        """
        with self._lock:
            count = len(self._events)
            self._events.clear()
            return count

    def export_events(self, output_path: str, event_type: AuditEventType = None) -> int:
        """
        导出事件到文件

        Args:
            output_path: 输出文件路径
            event_type: 可选，按事件类型过滤

        Returns:
            int: 导出的事件数量
        """
        events = self.get_events(event_type=event_type, limit=100000)

        with open(output_path, "w", encoding="utf-8") as f:
            for event in events:
                f.write(event.to_json() + "\n")

        return len(events)

    def _rotate_log_file(self) -> None:
        """轮转日志文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._current_log_file = self._log_dir / f"audit_{timestamp}.jsonl"
        _log.debug(f"Rotated audit log to {self._current_log_file}")

    def _write_event(self, event: AuditEvent) -> None:
        """写入事件到日志文件"""
        try:
            with open(self._current_log_file, "a", encoding="utf-8") as f:
                f.write(event.to_json() + "\n")
        except Exception as e:  # noqa: BLE001
            _log.error(f"Failed to write audit event: {e}")

    def _log_to_logging(self, event: AuditEvent) -> None:
        """记录到 Python logging 系统"""
        log_message = (
            f"[AUDIT] {event.event_type.value}: "
            f"{event.source} -> {event.target} "
            f"(op={event.operation_id}, result={event.result})"
        )

        if event.result == "failure":
            _log.warning(log_message)
        elif event.result == "warning":
            _log.warning(log_message)
        else:
            _log.info(log_message)
