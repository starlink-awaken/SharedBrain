from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory Sovereignty ≡ Module
# 内涵 ≝ {Memory, Sovereignty}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MemorySovereignty)}
# 功能 ⊢ {Memory_Sovereignty, Init_Memory, Validate_Sovereignty}
# =============================================================================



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
    sovereignty_level: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "owner_id": self.owner_id,
            "primary_scope": self.primary_scope,
            "role_id": self.role_id,
            "task_id": self.task_id,
            "mount_summary": dict(self.mount_summary),
            "sovereignty_level": self.sovereignty_level,
        }

    def visible_scopes(self) -> set[str]:
        """Return the normalized set of scopes visible to this request."""
        scopes = {self.primary_scope}
        scopes.update(str(scope) for scope in self.mount_summary.get("governance_scopes", []))
        scopes.update(str(scope) for scope in self.mount_summary.get("allowed_scopes", []))
        return {scope for scope in scopes if scope}

    def can_access(self, *, owner_id: str = "", governance_scope: str = "") -> bool:
        """Return whether a read-model row is visible to this sovereignty context."""
        if owner_id and owner_id == self.owner_id:
            return True

        visible_scopes = self.visible_scopes()
        if not governance_scope:
            return True
        if governance_scope in visible_scopes:
            return True

        return False
