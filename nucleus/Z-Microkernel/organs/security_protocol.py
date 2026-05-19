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
# Security Protocol ≡ Module
# 内涵 ≝ {Security, Protocol}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SecurityProtocol)}
# 功能 ⊢ {Security_Protocol, Init_Security, Validate_Protocol}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: kernel
# status: active
# ---
"""Thin shim — canonical microkernel facade for the ISecurity contract."""


from nucleus.Z_Spore.interfaces.facade import (
    ISecurity as ISecurity,  # ARCH-DEBT(TRK-BOS-URI): 暂通过直接 import，待 bos://kernel/security/interface 就绪后迁移
)

__all__ = ["ISecurity"]
