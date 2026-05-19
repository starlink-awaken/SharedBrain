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
# Hive Node ≡ Module
# 内涵 ≝ {Hive, Node}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HiveNode)}
# 功能 ⊢ {Hive_Node, Init_Hive, Validate_Node}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.hive_node import (  # noqa: F401
    HiveNode,
)

