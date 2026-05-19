from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""


"""Append-only audit log for SharedBrain B-OS."""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# AuditLog ≡ Module
# 内涵 ≝ {AuditEvent, AuditLog, get_audit_log}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, AuditLog)}
# 功能 ⊢ {Record_Event, Query_Events, Persist_To_File}
# =============================================================================


import json
import threading
import time
from collections import deque
from dataclasses import asdict, dataclass, field
from pathlib import Path

# DI Container support
try:
    from nucleus.Z_Microkernel.infrastructure.di_container import DIContainer

    HAS_DI_CONTAINER = True
except ImportError:
    HAS_DI_CONTAINER = False


@dataclass
class AuditEvent:
    event_id: str
    timestamp: float
    principal_id: str
    tenant_id: str
    action: str  # e.g., "eu:deduct", "plugin:install"
    resource: str  # e.g., "tenant:acme", "plugin:calculator"
    outcome: str  # "allow" | "deny" | "error"
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict())


class AuditLog:
    """Thread-safe append-only audit log with optional file persistence."""

    def __init__(
        self,
        log_path: str | Path | None = None,
        max_memory: int = 10_000,
    ) -> None:
        self._events: deque[AuditEvent] = deque(maxlen=max_memory)
        self._lock = threading.Lock()
        self._log_path = Path(log_path) if log_path else None
        self._counter = 0
        if self._log_path:
            self._log_path.parent.mkdir(parents=True, exist_ok=True)

    def _next_id(self) -> str:
        self._counter += 1
        return f"audit-{int(time.time())}-{self._counter:06d}"

    def record(
        self,
        principal_id: str,
        tenant_id: str,
        action: str,
        resource: str,
        outcome: str,
        metadata: dict | None = None,
    ) -> AuditEvent:
        with self._lock:
            event = AuditEvent(
                event_id=self._next_id(),
                timestamp=time.time(),
                principal_id=principal_id,
                tenant_id=tenant_id,
                action=action,
                resource=resource,
                outcome=outcome,
                metadata=metadata or {},
            )
            self._events.append(event)
            if self._log_path:
                with open(self._log_path, "a", encoding="utf-8") as f:
                    f.write(event.to_json() + "\n")
            return event

    def query(
        self,
        principal_id: str | None = None,
        tenant_id: str | None = None,
        action: str | None = None,
        outcome: str | None = None,
        since: float | None = None,
        limit: int = 100,
    ) -> list[AuditEvent]:
        with self._lock:
            events = list(self._events)

        if principal_id:
            events = [e for e in events if e.principal_id == principal_id]
        if tenant_id:
            events = [e for e in events if e.tenant_id == tenant_id]
        if action:
            events = [e for e in events if e.action == action]
        if outcome:
            events = [e for e in events if e.outcome == outcome]
        if since:
            events = [e for e in events if e.timestamp >= since]

        return events[-limit:]

    def count(self) -> int:
        with self._lock:
            return len(self._events)


_audit_log: AuditLog | None = None
_audit_lock = threading.Lock()


def get_audit_log() -> AuditLog:
    """Get the singleton AuditLog instance.

    Uses DI container if available, otherwise falls back to global singleton.

    Returns:
        The AuditLog singleton instance
    """
    global _audit_log  # noqa: PLW0603

    # Try DI container first
    if HAS_DI_CONTAINER:
        try:
            container = DIContainer.get_instance()
            if container.is_registered(AuditLog):
                return container.resolve(AuditLog)
            # Register and return
            container.register_singleton(AuditLog, AuditLog)
            return container.resolve(AuditLog)
        except Exception:  # noqa: BLE001
            # Fall back to global singleton on error
            pass

    # Legacy global singleton implementation
    with _audit_lock:
        if _audit_log is None:
            _audit_log = AuditLog()
        return _audit_log
