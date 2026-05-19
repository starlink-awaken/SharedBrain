from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Exceptions ≡ Module
# 内涵 ≝ {Exceptions}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Exceptions)}
# 功能 ⊢ {Init_Exceptions, Execute_Exceptions, Validate_Exceptions}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---


class HatchTimeoutError(TimeoutError):
    """Raised when a worker process does not start within the hatch timeout."""


class HatchError(RuntimeError):
    """Raised when a worker process exits immediately (hatch failure)."""
