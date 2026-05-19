"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
Layer: L3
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

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.node_identity import (  # noqa: F401
    NodeIdentity,
)

