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
# Diagnostics ≡ Module
# 内涵 ≝ {Diagnostics}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Diagnostics)}
# 功能 ⊢ {Init_Diagnostics, Execute_Diagnostics, Validate_Diagnostics}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""

from nucleus.Z_Spore.interfaces.diagnostics import (  # noqa: F401
    CheckFn,
    CheckResult,
    CheckStatus,
    DiagnosticsReport,
    SystemDoctor,
    get_system_doctor,
)

