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
# Structured Error ≡ Module
# 内涵 ≝ {Structured, Error}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, StructuredError)}
# 功能 ⊢ {Structured_Error, Init_Structured, Validate_Error}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.structured_error import (  # noqa: F401
    BosError,
    ErrorCatalog,
    ErrorDomain,
    ErrorSeverity,
)
