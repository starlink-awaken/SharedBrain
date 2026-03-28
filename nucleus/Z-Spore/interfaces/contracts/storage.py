"""
---
Type: Interface
Layer: L2
Domain: nucleus
Status: ACTIVE
Updated: 2026-03-08
Authority: 2
Keywords: [storage, contract, protocol]
---
B-OS Storage Layer Contract — defines standard interface all storage organs must follow.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class StorageContract(Protocol):
    """All B-OS storage organs (ADRStorage, AuditQueryEngine, SLORecorder) should follow this pattern."""

    def record(self, *args: Any, **kwargs: Any) -> Any:
        """Write an entry. Must return the created record (not None)."""
        ...

    def list(self, **filters: Any) -> list[Any]:
        """Return all records matching filters."""
        ...

    def get(self, record_id: str) -> Any | None:
        """Return a single record or None if not found."""
        ...
