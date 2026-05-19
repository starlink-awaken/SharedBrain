from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {Adapter, Compatibility, Import_Hygiene}
# 外延 ≝ {e | e ∈ Nucleus ∧ reexports(e, Canonical_LLM_Adapter)}
# 功能 ⊢ {Expose_Adapter, Preserve_API, Avoid_Duplicate_Runtime}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Owner: '@Codex'
Layer: Z-Microkernel
Summary: "Canonical compatibility shim for mesh LLM adapter exports"
---
"""

from nucleus.Z_Spore.engine.llm_adapter import LLMAdapter, StandardAdapter, get_default_adapter

__all__ = [
    "LLMAdapter",
    "StandardAdapter",
    "get_default_adapter",
]
