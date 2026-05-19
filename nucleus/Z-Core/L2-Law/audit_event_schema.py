from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-LG01-01_meta_rules.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Audit Event Schema ≡ Module
# 内涵 ≝ {Audit, Event, Schema}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, AuditEventSchema)}
# 功能 ⊢ {Audit_Event, Event_Schema, Schema_Init}
# =============================================================================

# ---
# domain: Z-Core
# layer: law
# status: active
# ---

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
