from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Structured Errors ≡ Module
# 内涵 ≝ {Structured, Errors}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, StructuredErrors)}
# 功能 ⊢ {Structured_Errors, Init_Structured, Validate_Errors}
# =============================================================================

# ---
# domain: nucleus
# layer: interface
# status: active
# ---
"""Structured error types for B-OS workers — agent-readable (ADR-015).

All workers should raise (or wrap) errors using BOSError so that
consuming agents can inspect ``.to_dict()`` / ``.to_json()`` without
relying on fragile regex string matching.
"""


import json
import traceback
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class ErrorCode(StrEnum):
    """Machine-readable error codes for B-OS worker errors (ADR-015)."""

    # System errors
    INTERNAL = "internal_error"
    NOT_FOUND = "not_found"
    TIMEOUT = "timeout"
    RESOURCE_EXHAUSTED = "resource_exhausted"

    # Permission errors
    PERMISSION_DENIED = "permission_denied"
    QUOTA_EXCEEDED = "quota_exceeded"

    # Input errors
    INVALID_INPUT = "invalid_input"
    VALIDATION_FAILED = "validation_failed"

    # Plugin errors
    PLUGIN_LOAD_FAILED = "plugin_load_failed"
    PLUGIN_EXEC_FAILED = "plugin_exec_failed"
    PLUGIN_SANDBOX_ERROR = "plugin_sandbox_error"

    # Federation errors
    FEDERATION_UNREACHABLE = "federation_unreachable"
    FEDERATION_CIRCUIT_OPEN = "federation_circuit_open"

    # Worker errors
    WORKER_BUSY = "worker_busy"
    WORKER_CRASHED = "worker_crashed"
    TASK_CANCELLED = "task_cancelled"


@dataclass
class BOSError(Exception):
    """Structured error that agents can parse without regex.

    Agents should call ``.to_dict()`` or ``.to_json()`` to inspect the
    error rather than parsing the string representation.

    Args:
        code: Machine-readable :class:`ErrorCode` value.
        message: Human-readable description.
        component: Subsystem that raised the error, e.g. ``"plugin_loader"``.
        detail: Arbitrary key/value pairs with extra diagnostic context.
        cause: ``str(original_exception)`` when wrapping another error.
    """

    code: ErrorCode
    message: str
    component: str = ""
    detail: dict[str, Any] = field(default_factory=dict)
    cause: str = ""

    # ------------------------------------------------------------------
    # Exception protocol
    # ------------------------------------------------------------------

    def __post_init__(self) -> None:
        # Ensure Exception.__init__ receives the human-readable message so
        # that ``str(exc)`` and ``repr(exc)`` work as expected.
        super().__init__(str(self))

    def __str__(self) -> str:
        prefix = f"[{self.code.value}]"
        if self.component:
            return f"{prefix} {self.component}: {self.message}"
        return f"{prefix} {self.message}"

    # ------------------------------------------------------------------
    # Agent-readable serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Return a plain dict that agents can inspect without regex."""
        return {
            "error": True,
            "code": self.code.value,
            "message": self.message,
            "component": self.component,
            "detail": self.detail,
            "cause": self.cause,
        }

    def to_json(self) -> str:
        """Return a JSON string of :meth:`to_dict`."""
        return json.dumps(self.to_dict())

    # ------------------------------------------------------------------
    # Factory helpers
    # ------------------------------------------------------------------

    @classmethod
    def from_exception(
        cls,
        exc: Exception,
        code: ErrorCode = ErrorCode.INTERNAL,
        component: str = "",
    ) -> BOSError:
        """Wrap any exception into a :class:`BOSError` with traceback in detail."""
        return cls(
            code=code,
            message=str(exc),
            component=component,
            cause=traceback.format_exc(),
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BOSError:
        """Reconstruct a :class:`BOSError` from the output of :meth:`to_dict`."""
        return cls(
            code=ErrorCode(data.get("code", ErrorCode.INTERNAL.value)),
            message=data.get("message", ""),
            component=data.get("component", ""),
            detail=data.get("detail", {}),
            cause=data.get("cause", ""),
        )


# ---------------------------------------------------------------------------
# Convenience subclasses — one per common failure domain
# ---------------------------------------------------------------------------


class NotFoundError(BOSError):
    """Raised when a requested resource cannot be located."""

    def __init__(self, resource: str, component: str = "") -> None:
        super().__init__(
            code=ErrorCode.NOT_FOUND,
            message=f"{resource} not found",
            component=component,
            detail={"resource": resource},
        )


class QuotaExceededBOSError(BOSError):
    """Raised when a tenant exceeds its allocated resource quota."""

    def __init__(
        self,
        tenant_id: str,
        requested: float,
        available: float,
        component: str = "",
    ) -> None:
        super().__init__(
            code=ErrorCode.QUOTA_EXCEEDED,
            message=f"Tenant {tenant_id!r} quota exceeded",
            component=component,
            detail={
                "tenant_id": tenant_id,
                "requested": requested,
                "available": available,
            },
        )


class PluginError(BOSError):
    """Raised for plugin load, execution, or sandbox failures."""

    def __init__(
        self,
        plugin_name: str,
        message: str,
        code: ErrorCode = ErrorCode.PLUGIN_EXEC_FAILED,
    ) -> None:
        super().__init__(
            code=code,
            message=message,
            component="plugin_system",
            detail={"plugin": plugin_name},
        )


class FederationError(BOSError):
    """Raised when a federation node is unreachable or its circuit is open."""

    def __init__(
        self,
        node_id: str,
        message: str,
        code: ErrorCode = ErrorCode.FEDERATION_UNREACHABLE,
    ) -> None:
        super().__init__(
            code=code,
            message=message,
            component="federation",
            detail={"node_id": node_id},
        )


class WorkerError(BOSError):
    """Raised when a worker crashes, is busy, or has its task cancelled."""

    def __init__(
        self,
        worker_id: str,
        message: str,
        code: ErrorCode = ErrorCode.WORKER_CRASHED,
    ) -> None:
        super().__init__(
            code=code,
            message=message,
            component="worker",
            detail={"worker_id": worker_id},
        )


# ---------------------------------------------------------------------------
# TD-004: StructuredError — domain/severity-aware agent-parseable errors
# ---------------------------------------------------------------------------

import time as _time  # noqa: E402 — appended after initial imports

_VALID_SEVERITIES = frozenset({"INFO", "WARN", "ERROR", "FATAL"})


@dataclass
class StructuredError(Exception):
    """Agent-parseable error with domain, severity, and structured context.

    All fields are set at construction time; ``timestamp`` defaults to
    ``time.time()`` so callers rarely need to supply it.

    Severity must be one of: INFO, WARN, ERROR, FATAL.
    """

    code: str
    message: str
    domain: str
    severity: str = "ERROR"
    context: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=_time.time)

    def __post_init__(self) -> None:
        if self.severity not in _VALID_SEVERITIES:
            raise ValueError(
                f"severity must be one of {sorted(_VALID_SEVERITIES)}, got {self.severity!r}"
            )
        super().__init__(str(self))

    def __str__(self) -> str:
        return f"[{self.severity}][{self.code}] {self.domain}: {self.message}"

    # ------------------------------------------------------------------
    # Agent-readable serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Return a plain dict safe for agent inspection."""
        return {
            "code": self.code,
            "message": self.message,
            "domain": self.domain,
            "severity": self.severity,
            "context": self.context,
            "timestamp": self.timestamp,
        }

    def to_json(self) -> str:
        """Return a JSON string of :meth:`to_dict`."""
        return json.dumps(self.to_dict())

    # ------------------------------------------------------------------
    # Factory helpers
    # ------------------------------------------------------------------

    @classmethod
    def from_exception(
        cls,
        exc: Exception,
        code: str,
        domain: str,
        severity: str = "ERROR",
        context: dict[str, Any] | None = None,
    ) -> StructuredError:
        """Wrap any exception as a :class:`StructuredError`."""
        ctx: dict[str, Any] = dict(context or {})
        ctx.setdefault("exception_type", type(exc).__name__)
        ctx.setdefault("exception_str", str(exc))
        return cls(
            code=code,
            message=str(exc),
            domain=domain,
            severity=severity,
            context=ctx,
        )


# ---------------------------------------------------------------------------
# TD-004 subclasses — one per common worker-level failure
# ---------------------------------------------------------------------------


@dataclass
class WorkerNotFoundError(StructuredError):
    """Raised when no worker can be located for a given role/ID."""

    code: str = "WORKER_NOT_FOUND"
    message: str = "Worker not found"
    domain: str = ""
    severity: str = "ERROR"

    def __post_init__(self) -> None:
        super().__post_init__()


@dataclass
class WorkerTimeoutError(StructuredError):
    """Raised when a worker operation exceeds the allowed time budget."""

    code: str = "WORKER_TIMEOUT"
    message: str = "Worker timed out"
    domain: str = ""
    severity: str = "WARN"

    def __post_init__(self) -> None:
        super().__post_init__()


@dataclass
class WorkerExecutionError(StructuredError):
    """Raised when a worker fails during task execution."""

    code: str = "WORKER_EXEC_FAILED"
    message: str = "Worker execution failed"
    domain: str = ""
    severity: str = "ERROR"

    def __post_init__(self) -> None:
        super().__post_init__()


@dataclass
class RoleAssignmentError(StructuredError):
    """Raised when a role cannot be assigned to any available worker."""

    code: str = "ROLE_ASSIGN_FAILED"
    message: str = "Role assignment failed"
    domain: str = ""
    severity: str = "ERROR"

    def __post_init__(self) -> None:
        super().__post_init__()
