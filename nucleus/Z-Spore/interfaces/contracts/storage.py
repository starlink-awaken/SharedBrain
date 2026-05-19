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
# Storage ≡ Module
# 内涵 ≝ {Storage}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Storage)}
# 功能 ⊢ {Init_Storage, Execute_Storage, Validate_Storage}
# =============================================================================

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
