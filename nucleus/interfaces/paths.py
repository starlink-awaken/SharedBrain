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
# Paths ≡ Module
# 内涵 ≝ {Paths}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Paths)}
# 功能 ⊢ {Init_Paths, Execute_Paths, Validate_Paths}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.paths import (  # noqa: F401
    ProjectPaths,
)

