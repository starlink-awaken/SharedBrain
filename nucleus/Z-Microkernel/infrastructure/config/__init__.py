from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Module
Status: Production
Layer: Z-Microkernel
Summary: Configuration infrastructure
---

Configuration infrastructure for loading and resolving settings.
"""

from nucleus.Z_Microkernel.infrastructure.config.config_loader import ConfigLoader

# EnvResolver is in D-Execution — ARCH-01: no upward import from Z-Microkernel.
# Resolved at runtime via the D-Execution organ or dependency injection.
EnvResolver = None  # type: ignore[assignment]

__all__ = [
    "ConfigLoader",
    "EnvResolver",
]
