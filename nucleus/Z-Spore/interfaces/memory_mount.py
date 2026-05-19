from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory Mount ≡ Module
# 内涵 ≝ {Memory, Mount}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MemoryMount)}
# 功能 ⊢ {Memory_Mount, Init_Memory, Validate_Mount}
# =============================================================================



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
