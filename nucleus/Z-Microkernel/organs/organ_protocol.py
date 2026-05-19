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
# Organ Protocol ≡ Module
# 内涵 ≝ {Organ, Protocol}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, OrganProtocol)}
# 功能 ⊢ {Organ_Protocol, Init_Organ, Validate_Protocol}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: kernel
# status: active
# ---
"""Thin shim — canonical microkernel facade for the IOrgan lifecycle contract."""


from nucleus.Z_Spore.init.organ_protocol import IOrgan as IOrgan

__all__ = ["IOrgan"]
