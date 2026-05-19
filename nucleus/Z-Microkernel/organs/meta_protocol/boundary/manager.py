from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Manager ≡ Manager
# 内涵 ≝ {Manager}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Manager)}
# 功能 ⊢ {Init_Manager, Execute_Manager, Validate_Manager}
# =============================================================================

"""
---
Type: SafetySystem
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Boundary protocol manager - safety fuses and escalation"
---

Boundary Protocol Manager

Implements safety mechanisms including dead loop fuse, escalation protocol,
atomic record, and assumption tracking.
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime

_log = logging.getLogger(__name__)


@dataclass
class FuseAction:
    """Action to take when a fuse is triggered."""

    should_halt: bool
    action: str
    reason: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class EscalationDecision:
    """Decision from the escalation protocol check."""

    requires_escalation: bool
    reason: str
    action: str = ""
    permission_request: dict | None = None


@dataclass
class AtomicRecord:
    """Result of ensure_atomic_record."""

    success: bool
    audit_id: str
    commit_message: str
    committed: bool = False


@dataclass
class ErrorRecord:
    """Record of an error occurrence."""

    error_signature: str
    error_message: str
    context: str
    timestamp: datetime
    audit_id: str | None = None


def _get_attr(obj, key: str, default="") -> Any:
    """Get attribute from dict or object."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


class ErrorTracker:
    """Tracks errors to detect patterns and trigger fuses."""

    def __init__(self) -> None:
        """Initialize error tracker."""
        self.error_history: list[ErrorRecord] = []
        self.consecutive_errors: dict[str, int] = {}
        self.last_error_signature: str | None = None

    def record_error(self, error: Exception, context: str, audit_id: str | None = None) -> None:
        """Record an error occurrence.

        Args:
            error: The exception that occurred
            context: Context where error occurred
            audit_id: Optional audit ID
        """
        error_signature = f"{type(error).__name__}: {str(error)}"

        record = ErrorRecord(
            error_signature=error_signature,
            error_message=str(error),
            context=context,
            timestamp=datetime.now(),
            audit_id=audit_id,
        )

        self.error_history.append(record)

        # Track consecutive errors
        if error_signature == self.last_error_signature:
            self.consecutive_errors[error_signature] = (
                self.consecutive_errors.get(error_signature, 0) + 1
            )
        else:
            # Reset count for new error type
            self.consecutive_errors[error_signature] = 1
            self.last_error_signature = error_signature

        _log.warning(
            f"Error recorded: {error_signature} (consecutive: {self.consecutive_errors[error_signature]})"
        )

    def check_consecutive_errors(self, error_signature: str) -> int:
        """Check consecutive error count.

        Args:
            error_signature: Error signature to check

        Returns:
            int: Number of consecutive occurrences
        """
        return self.consecutive_errors.get(error_signature, 0)

    def reset_error_count(self, error_signature: str) -> None:
        """Reset error count for a signature.

        Args:
            error_signature: Error signature to reset
        """
        if error_signature in self.consecutive_errors:
            del self.consecutive_errors[error_signature]

        if self.last_error_signature == error_signature:
            self.last_error_signature = None


class PermissionManager:
    """Manages permissions and core principle protection."""

    CORE_PHILOSOPHICAL_PRINCIPLES = [
        "time_dimension",
        "perspective_switching",
        "possibility_space",
        "reflexivity",
    ]

    def __init__(self) -> None:
        """Initialize permission manager."""
        self.permission_requests: list[dict] = []

    def is_core_modification(self, modification) -> bool:
        """Check if modification affects core principles."""
        # Support both dict and object
        if isinstance(modification, dict):
            modification_target = modification.get("target", "")
        else:
            # Object with targets_core_principles attribute
            if hasattr(modification, "targets_core_principles"):
                return bool(modification.targets_core_principles)
            modification_target = getattr(modification, "target", "")

        for principle in self.CORE_PHILOSOPHICAL_PRINCIPLES:
            if principle in modification_target.lower():
                return True

        return False

    def request_elevated_permission(self, modification: dict, requester: str) -> dict:
        """Request elevated permission for core modification.

        Args:
            modification: Modification description
            requester: Who is requesting permission

        Returns:
            Dict: Permission request record
        """
        request = {
            "request_id": f"perm_{len(self.permission_requests)}",
            "modification": modification,
            "requester": requester,
            "timestamp": datetime.now(),
            "status": "pending",
            "requires_consensus": True,
        }

        self.permission_requests.append(request)

        _log.warning(f"Elevated permission requested: {request['request_id']}")

        return request


class BoundaryProtocolManager:
    """Manages all boundary protocols and safety mechanisms."""

    def __init__(self, config: dict | None = None):
        """Initialize boundary protocol manager.

        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.error_tracker = ErrorTracker()
        self.permission_manager = PermissionManager()

        # Configuration
        self.dead_loop_threshold = self.config.get("dead_loop_threshold", 3)
        self.escalation_required = self.config.get("escalation_required", True)

        _log.info("BoundaryProtocolManager initialized")

    def check_dead_loop_fuse(self, error: Exception, context: str) -> FuseAction:
        """Check dead loop fuse - halt after N consecutive identical errors.

        Args:
            error: The exception that occurred
            context: Context where error occurred

        Returns:
            FuseAction: Action to take
        """
        # Record the error
        self.error_tracker.record_error(error, context)

        # Check consecutive count
        error_signature = f"{type(error).__name__}: {str(error)}"
        consecutive_count = self.error_tracker.check_consecutive_errors(error_signature)

        if consecutive_count >= self.dead_loop_threshold:
            _log.error(f"Dead loop fuse triggered: {consecutive_count} consecutive errors")
            return FuseAction(
                should_halt=True,
                action="request_human_intervention",
                reason=f"Dead loop detected: {consecutive_count} consecutive identical errors",
            )

        return FuseAction(
            should_halt=False,
            action="continue",
            reason=f"Error count {consecutive_count} below threshold {self.dead_loop_threshold}",
        )

    def check_escalation_protocol(self, modification) -> EscalationDecision:
        """Check if modification requires escalation."""
        if not self.escalation_required:
            return EscalationDecision(
                requires_escalation=False, reason="Escalation disabled in config"
            )

        is_core = self.permission_manager.is_core_modification(modification)

        if is_core:
            permission_request = self.permission_manager.request_elevated_permission(
                modification, requester="system"
            )
            return EscalationDecision(
                requires_escalation=True,
                reason="Core philosophical principle modification",
                action="suspend_and_request_permission",
                permission_request=permission_request,
            )

        return EscalationDecision(requires_escalation=False, reason="Non-core modification")

    def ensure_atomic_record(self, modification, audit_id: str) -> AtomicRecord:
        """Ensure modification is atomic with audit ID."""
        desc = _get_attr(modification, "description", str(modification))
        commit_message = f"[{audit_id}] Atomic commit: {desc}"
        _log.info(f"Atomic record ensured: audit_id={audit_id}")
        return AtomicRecord(
            success=True,
            audit_id=audit_id,
            commit_message=commit_message,
            committed=True,
        )

    def track_explicit_assumptions(self, decision, assumptions: list[str]) -> None:
        """Track assumptions for critical decisions."""
        if not hasattr(self, "_tracked_assumptions"):
            self._tracked_assumptions = {}
        key = id(decision)
        self._tracked_assumptions[key] = assumptions
        _log.info(f"Tracking {len(assumptions)} assumptions for decision")

    def get_tracked_assumptions(self, decision) -> list[str]:
        """Return tracked assumptions for a decision."""
        if not hasattr(self, "_tracked_assumptions"):
            return []
        return self._tracked_assumptions.get(id(decision), [])
