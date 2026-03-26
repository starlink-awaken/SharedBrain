"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L1
Summary: "Memory sovereignty context shared by service-facing read models."
Tags:
  - memory
  - sovereignty
  - context
Authority: nucleus/AGENTS.md
---
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class MemorySovereigntyContext:
    """Request-scoped sovereignty context for memory service consumers."""

    owner_id: str
    primary_scope: str
    role_id: str = ""
    task_id: str = ""
    mount_summary: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "owner_id": self.owner_id,
            "primary_scope": self.primary_scope,
            "role_id": self.role_id,
            "task_id": self.task_id,
            "mount_summary": dict(self.mount_summary),
        }
