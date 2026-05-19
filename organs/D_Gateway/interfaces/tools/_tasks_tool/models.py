from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Models ≡ Module
# 内涵 ≝ {Models}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Models)}
# 功能 ⊢ {Init_Models, Execute_Models, Validate_Models}
# =============================================================================

# ---
# domain: D-Gateway
# layer: interfaces/tools
# status: active
# ---

from dataclasses import dataclass, field
from enum import StrEnum


class TaskPriority(StrEnum):
    P1 = "p1"
    P2 = "p2"
    P3 = "p3"
    P4 = "p4"
    NONE = "none"


class TaskStatusEnum(StrEnum):
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ARCHIVED = "archived"


@dataclass
class Task:
    """Normalized task representation across all sources."""

    id: str
    title: str
    description: str = ""
    due_date: str | None = None
    priority: TaskPriority = TaskPriority.NONE
    status: TaskStatusEnum = TaskStatusEnum.ACTIVE
    project: str | None = None
    source: str = "unknown"
    created_at: str = ""
    updated_at: str = ""
    url: str | None = None
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "priority": self.priority.value,
            "status": self.status.value,
            "project": self.project,
            "source": self.source,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "url": self.url,
            "extra": self.extra,
        }
