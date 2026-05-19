from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Owner: "@Prime"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Capability Registry ≡ Module
# 内涵 ≝ {Capability, Registry}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, CapabilityRegistry)}
# 功能 ⊢ {Capability_Registry, Init_Capability, Validate_Registry}
# =============================================================================



import sys

from nucleus.Z_Microkernel.organs import capability_registry as _canonical_capability_registry

sys.modules[__name__] = _canonical_capability_registry
