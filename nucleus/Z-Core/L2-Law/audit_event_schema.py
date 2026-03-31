# ---
# domain: Z-Core
# layer: law
# status: active
# ---
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AuditEvent:
    """Standardised audit event emitted by any governance action."""

    event_id: str
    timestamp: float
    actor: str
    action: str
    resource: str
    outcome: str  # "success" | "denied" | "error"
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class AuditQuery:
    """Filter parameters for querying the audit log."""

    actor: str | None = None
    action: str | None = None
    resource: str | None = None
    since: float | None = None
    until: float | None = None
    limit: int = 100
