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
# Context Compressor ≡ Module
# 内涵 ≝ {Context, Compressor}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ContextCompressor)}
# 功能 ⊢ {Context_Compressor, Init_Context, Validate_Compressor}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: nucleus
# status: active
# ---
"""Thin shim — re-exports ContextCompressor from Z-Spore engine layer."""


from nucleus.Z_Spore.engine.context_compressor import ContextCompressor  # noqa: F401

__all__ = ["ContextCompressor"]
