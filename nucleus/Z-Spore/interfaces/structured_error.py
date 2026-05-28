"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Structured Error ≡ Module
# 内涵 ≝ {Structured, Error}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, StructuredError)}
# 功能 ⊢ {Structured_Error, Init_Structured, Validate_Error}
# =============================================================================

"""
---
Type: Interface
Layer: L3
Domain: nucleus/interfaces
Status: ACTIVE
Updated: 2026-03-08
Authority: 2
Keywords: [error, structured, catalog, bos-error, machine-readable]
---
Structured error system for B-OS — machine-readable errors for Agent parsing.

All domain code should raise :class:`BosError` (or build one via
:class:`ErrorCatalog`) so that consuming Agents can inspect ``.to_dict()``
without fragile string-regex matching.

Error code format: ``E{domain}{3-digit sequence}`` — e.g. ``E1001``
  - E0xxx  Z-Microkernel / URI Router
  - E1xxx  D-Execution workers and tasks
  - E2xxx  D-Memory / HoloMemory / FactGraph
  - E3xxx  D-Gateway / Federation
  - E4xxx  D-Immunity / RBAC / Audit
  - E5xxx  D-Economy / EU / Ledger
  - E6xxx  D-Genesis / Incubation
  - E7xxx  D-Excretion
  - E8xxx  D-Monitoring / SLO
  - E9xxx  D-Governance / Committee
"""


import time
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------


class ErrorSeverity(StrEnum):
    """Operational severity — used for routing, alerting, and SLO budgets."""

    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class ErrorDomain(StrEnum):
    """Ten-domain prefix map (E0xxx–E9xxx) — one entry per B-OS domain."""

    KERNEL = "0"  # E0xxx — Z-Microkernel, URI Router
    EXECUTION = "1"  # E1xxx — D-Execution, Workers, Tasks
    MEMORY = "2"  # E2xxx — D-Memory, HoloMemory, FactGraph
    GATEWAY = "3"  # E3xxx — D-Gateway, Federation
    IMMUNITY = "4"  # E4xxx — D-Immunity, RBAC, Audit
    ECONOMY = "5"  # E5xxx — D-Economy, EU, Ledger
    GENESIS = "6"  # E6xxx — D-Genesis, Incubation
    EXCRETION = "7"  # E7xxx — D-Excretion
    MONITORING = "8"  # E8xxx — D-Monitoring, SLO
    GOVERNANCE = "9"  # E9xxx — D-Governance, Committee


# ---------------------------------------------------------------------------
# Core dataclass
# ---------------------------------------------------------------------------


@dataclass
class BosError(Exception):
    """Structured, machine-readable error for B-OS.

    Agents should call :meth:`to_dict` (or ``json.dumps(err.to_dict())``)
    instead of parsing ``str(err)`` — the dict contract is stable, the human
    message is not.

    Args:
        code: Domain-prefixed error code, e.g. ``"E1001"``.
        domain: :class:`ErrorDomain` enum member.
        severity: :class:`ErrorSeverity` enum member.
        message: Human-readable description.
        context: Arbitrary key/value diagnostic dict (worker_id, timeout, …).
        trace_id: Optional trace/span ID linking this error to a
            :class:`~nucleus.Z_Spore.interfaces.trace_context.TraceContext`.
        suggestion: Short remediation hint shown to operators / agents.
        timestamp: ISO-8601 UTC creation time (auto-set; override in tests).
    """

    code: str
    domain: ErrorDomain
    severity: ErrorSeverity
    message: str
    context: dict[str, Any]
    trace_id: str = ""
    suggestion: str = ""
    timestamp: str = field(
        default_factory=lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    )

    # ------------------------------------------------------------------
    # Exception protocol
    # ------------------------------------------------------------------

    def __post_init__(self) -> None:
        # Ensure Exception.__init__ receives the human-readable message so
        # that ``str(exc)`` and ``repr(exc)`` behave as expected everywhere.
        super().__init__(str(self))

    def __str__(self) -> str:  # noqa: D105
        return f"[{self.code}] {self.message}"

    # ------------------------------------------------------------------
    # Agent-readable serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable dict that Agents can inspect.

        All values are primitive types (``str``, ``dict``, …) — no Enum
        objects remain in the output so ``json.dumps(err.to_dict())`` is
        always safe.

        Returns:
            dict with keys: ``code``, ``domain``, ``severity``, ``message``,
            ``context``, ``trace_id``, ``suggestion``, ``timestamp``.
        """
        return {
            "code": self.code,
            "domain": self.domain.value,
            "severity": self.severity.value,
            "message": self.message,
            "context": self.context,
            "trace_id": self.trace_id,
            "suggestion": self.suggestion,
            "timestamp": self.timestamp,
        }


# ---------------------------------------------------------------------------
# Error catalog — predefined factory methods
# ---------------------------------------------------------------------------


class ErrorCatalog:
    """Factory namespace for well-known :class:`BosError` instances.

    Each class-level constant is the canonical code string; each static
    method constructs the corresponding :class:`BosError` with correct
    domain, severity, context, and suggestion filled in.

    Usage::

        raise ErrorCatalog.task_timeout("task-42", timeout_s=30.0)
    """

    # ── E0xxx — Kernel ────────────────────────────────────────────────────
    E0001_URI_ROUTE_FAILED: str = "E0001"
    E0002_DOMAIN_BUS_ERROR: str = "E0002"
    E0003_CONFIG_LOAD_FAILED: str = "E0003"

    # ── E1xxx — Execution ─────────────────────────────────────────────────
    E1001_TASK_TIMEOUT: str = "E1001"
    E1002_WORKER_NOT_FOUND: str = "E1002"
    E1003_TASK_QUEUE_FULL: str = "E1003"
    E1004_EXECUTION_FAILED: str = "E1004"

    # ── E2xxx — Memory ────────────────────────────────────────────────────
    E2001_MEMORY_NOT_FOUND: str = "E2001"
    E2002_STORAGE_FULL: str = "E2002"
    E2003_RETRIEVAL_FAILED: str = "E2003"

    # ── E3xxx — Gateway ───────────────────────────────────────────────────
    E3001_GATEWAY_UNREACHABLE: str = "E3001"
    E3002_FEDERATION_AUTH_FAILED: str = "E3002"
    E3003_SYNAPSE_TIMEOUT: str = "E3003"

    # ── E4xxx — Immunity ──────────────────────────────────────────────────
    E4001_PERMISSION_DENIED: str = "E4001"
    E4002_RATE_LIMIT_EXCEEDED: str = "E4002"
    E4003_THREAT_DETECTED: str = "E4003"

    # ── E5xxx — Economy ───────────────────────────────────────────────────
    E5001_INSUFFICIENT_EU: str = "E5001"
    E5002_LEDGER_WRITE_FAILED: str = "E5002"

    # ------------------------------------------------------------------
    # Factory methods
    # ------------------------------------------------------------------

    @staticmethod
    def task_timeout(
        task_id: str,
        timeout_s: float,
        trace_id: str = "",
    ) -> BosError:
        """Build an E1001 error for a task that exceeded its deadline.

        Args:
            task_id: The unique task identifier.
            timeout_s: Deadline that was breached, in seconds.
            trace_id: Optional trace context ID.

        Returns:
            :class:`BosError` with code ``E1001``.
        """
        return BosError(
            code=ErrorCatalog.E1001_TASK_TIMEOUT,
            domain=ErrorDomain.EXECUTION,
            severity=ErrorSeverity.ERROR,
            message=f"Task {task_id!r} timed out after {timeout_s}s",
            context={"task_id": task_id, "timeout_s": timeout_s},
            trace_id=trace_id,
            suggestion="Increase task timeout or split into smaller subtasks",
        )

    @staticmethod
    def worker_not_found(
        worker_id: str,
        reason: str = "",
        trace_id: str = "",
    ) -> BosError:
        """Build an E1002 error when a required worker cannot be located.

        Args:
            worker_id: Role ID, worker ID, or descriptive label.
            reason: Optional extra detail (e.g. ``"no workers matched role"``).
            trace_id: Optional trace context ID.

        Returns:
            :class:`BosError` with code ``E1002``.
        """
        msg = f"Worker {worker_id!r} not found"
        if reason:
            msg += f": {reason}"
        return BosError(
            code=ErrorCatalog.E1002_WORKER_NOT_FOUND,
            domain=ErrorDomain.EXECUTION,
            severity=ErrorSeverity.ERROR,
            message=msg,
            context={"worker_id": worker_id, "reason": reason},
            trace_id=trace_id,
            suggestion="Verify the worker is registered and accepting tasks",
        )

    @staticmethod
    def task_queue_full(
        limit: int,
        trace_id: str = "",
    ) -> BosError:
        """Build an E1003 error when the task queue has reached capacity.

        Args:
            limit: Maximum queue depth that was exceeded.
            trace_id: Optional trace context ID.

        Returns:
            :class:`BosError` with code ``E1003``.
        """
        return BosError(
            code=ErrorCatalog.E1003_TASK_QUEUE_FULL,
            domain=ErrorDomain.EXECUTION,
            severity=ErrorSeverity.ERROR,
            message=f"Task queue is full (limit={limit})",
            context={"limit": limit},
            trace_id=trace_id,
            suggestion="Drain the queue or increase the queue depth limit",
        )

    @staticmethod
    def execution_failed(
        task_id: str,
        reason: str,
        trace_id: str = "",
    ) -> BosError:
        """Build an E1004 error for a general task execution failure.

        Args:
            task_id: The task that failed.
            reason: Short description of the failure cause.
            trace_id: Optional trace context ID.

        Returns:
            :class:`BosError` with code ``E1004``.
        """
        return BosError(
            code=ErrorCatalog.E1004_EXECUTION_FAILED,
            domain=ErrorDomain.EXECUTION,
            severity=ErrorSeverity.ERROR,
            message=f"Task {task_id!r} execution failed: {reason}",
            context={"task_id": task_id, "reason": reason},
            trace_id=trace_id,
            suggestion="Check task payload and worker logs for root cause",
        )

    @staticmethod
    def permission_denied(
        actor: str,
        action: str,
        resource: str,
        trace_id: str = "",
    ) -> BosError:
        """Build an E4001 error when an actor is denied an operation.

        Args:
            actor: Identity requesting access (role name, agent ID, …).
            action: The requested operation (``'read'``, ``'write'``, …).
            resource: Target resource path or name.
            trace_id: Optional trace context ID.

        Returns:
            :class:`BosError` with code ``E4001``.
        """
        return BosError(
            code=ErrorCatalog.E4001_PERMISSION_DENIED,
            domain=ErrorDomain.IMMUNITY,
            severity=ErrorSeverity.ERROR,
            message=f"Actor {actor!r} denied {action!r} on {resource!r}",
            context={"actor": actor, "action": action, "resource": resource},
            trace_id=trace_id,
            suggestion="Check role permissions with `bos rbac check`",
        )

    @staticmethod
    def uri_route_failed(
        uri: str,
        reason: str,
        trace_id: str = "",
    ) -> BosError:
        """Build an E0001 error when a BOS-URI cannot be routed.

        Args:
            uri: The URI that failed to resolve.
            reason: Description of why routing failed.
            trace_id: Optional trace context ID.

        Returns:
            :class:`BosError` with code ``E0001``.
        """
        return BosError(
            code=ErrorCatalog.E0001_URI_ROUTE_FAILED,
            domain=ErrorDomain.KERNEL,
            severity=ErrorSeverity.ERROR,
            message=f"Failed to route BOS-URI {uri!r}: {reason}",
            context={"uri": uri, "reason": reason},
            trace_id=trace_id,
            suggestion="Verify URI format: bos://{domain}/{resource}/{action}",
        )


__all__ = [
    "BosError",
    "ErrorCatalog",
    "ErrorDomain",
    "ErrorSeverity",
]
