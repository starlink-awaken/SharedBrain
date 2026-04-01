from dataclasses import dataclass, field
from datetime import datetime

from _typeshed import Incomplete

@dataclass
class FuseAction:
    should_halt: bool
    action: str
    reason: str
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class EscalationDecision:
    requires_escalation: bool
    reason: str
    action: str = ...
    permission_request: dict | None = ...

@dataclass
class AtomicRecord:
    success: bool
    audit_id: str
    commit_message: str
    committed: bool = ...

@dataclass
class ErrorRecord:
    error_signature: str
    error_message: str
    context: str
    timestamp: datetime
    audit_id: str | None = ...

class ErrorTracker:
    error_history: list[ErrorRecord]
    consecutive_errors: dict[str, int]
    last_error_signature: str | None
    def __init__(self) -> None: ...
    def record_error(self, error: Exception, context: str, audit_id: str | None = None) -> None: ...
    def check_consecutive_errors(self, error_signature: str) -> int: ...
    def reset_error_count(self, error_signature: str) -> None: ...

class PermissionManager:
    CORE_PHILOSOPHICAL_PRINCIPLES: Incomplete
    permission_requests: list[dict]
    def __init__(self) -> None: ...
    def is_core_modification(self, modification) -> bool: ...
    def request_elevated_permission(self, modification: dict, requester: str) -> dict: ...

class BoundaryProtocolManager:
    config: Incomplete
    error_tracker: Incomplete
    permission_manager: Incomplete
    dead_loop_threshold: Incomplete
    escalation_required: Incomplete
    def __init__(self, config: dict | None = None) -> None: ...
    def check_dead_loop_fuse(self, error: Exception, context: str) -> FuseAction: ...
    def check_escalation_protocol(self, modification) -> EscalationDecision: ...
    def ensure_atomic_record(self, modification, audit_id: str) -> AtomicRecord: ...
    def track_explicit_assumptions(self, decision, assumptions: list[str]) -> None: ...
    def get_tracked_assumptions(self, decision) -> list[str]: ...
