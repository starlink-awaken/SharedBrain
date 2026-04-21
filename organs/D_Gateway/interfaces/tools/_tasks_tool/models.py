# ---
# domain: D-Gateway
# layer: interfaces/tools
# status: active
# ---
from __future__ import annotations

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
