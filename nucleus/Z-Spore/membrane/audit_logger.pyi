from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

class AuditEventType(Enum):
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
    id: str
    event_type: AuditEventType
    timestamp: datetime
    source: str
    target: str
    operation_id: str
    details: dict[str, Any] = field(default_factory=dict)
    result: str = ...
    metadata: dict[str, Any] = field(default_factory=dict)
    def to_dict(self) -> dict[str, Any]: ...
    @classmethod
    def from_dict(cls, data: dict) -> AuditEvent: ...
    def to_json(self) -> str: ...
    @classmethod
    def from_json(cls, json_str: str) -> AuditEvent: ...

class AuditLogger:
    def __init__(
        self, log_dir: str = None, max_events: int = 10000, enable_persistence: bool = False
    ) -> None: ...
    def log(self, event: AuditEvent) -> None: ...
    def log_operation_validated(
        self, operation_id: str, source: str, target: str, success: bool, details: dict = None
    ) -> None: ...
    def log_constraint_violation(
        self,
        operation_id: str,
        source: str,
        target: str,
        constraint_id: str,
        message: str,
        severity: str = "error",
    ) -> None: ...
    def log_trigger_executed(
        self, trigger_id: str, source: str, target: str, success: bool, result: Any = None
    ) -> None: ...
    def log_hook_executed(
        self, hook_name: str, phase: str, operation_id: str, success: bool
    ) -> None: ...
    def log_spec_loaded(self, spec_name: str, spec_version: str, spec_path: str) -> None: ...
    def log_access_denied(
        self, operation_id: str, source: str, target: str, reason: str
    ) -> None: ...
    def get_events(
        self,
        event_type: AuditEventType = None,
        since: datetime = None,
        until: datetime = None,
        source: str = None,
        target: str = None,
        result: str = None,
        limit: int = 100,
    ) -> list[AuditEvent]: ...
    def get_all_events(self) -> list[AuditEvent]: ...
    def clear_events(self) -> int: ...
    def export_events(self, output_path: str, event_type: AuditEventType = None) -> int: ...
