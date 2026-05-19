from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "NodeIdentity - minimum shared identity surface across possession, workers, and future hive nodes."
Authority: docs/20-architecture/protocols/node-identity-contract.md
Tags:
  - identity
  - sovereignty
  - worker
  - possession
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Node Identity ≡ Module
# 内涵 ≝ {Node, Identity}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, NodeIdentity)}
# 功能 ⊢ {Node_Identity, Init_Node, Validate_Identity}
# =============================================================================



from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class NodeIdentity:
    """Minimum shared identity surface across runtime carriers."""

    node_id: str
    role_id: str
    owner_id: str = ""
    parent_node_id: str = ""
    session_id: str = ""
    run_mode: str = "native"
    risk_tier: str = "standard"
    governance_scope: str = ""
    source_type: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return asdict(self)
