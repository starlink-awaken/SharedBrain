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
# Node Registration View ≡ Module
# 内涵 ≝ {Node, Registration, View}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, NodeRegistrationView)}
# 功能 ⊢ {Node_Registration, Registration_View, View_Init}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.node_registration_view import (  # noqa: F401
    NodeRegistrationView,
)

