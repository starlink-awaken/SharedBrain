"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "MemoryMount - minimum shared description for mounted memory views."
Authority: docs/20-architecture/protocols/memory-mount-contract.md
Tags:
  - memory
  - mount
  - view
  - sovereignty
---
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class MemoryMount:
    """Describes a mounted memory view rather than a raw copied store."""

    mount_type: str
    mount_id: str
    source: str
    strategy: str = "view"
    writable: bool = False
    role_id: str = ""
    scope: str = ""
    owner_id: str = ""
    governance_scope: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return asdict(self)
