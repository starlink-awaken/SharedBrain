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
# Memory Sovereignty ≡ Module
# 内涵 ≝ {Memory, Sovereignty}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MemorySovereignty)}
# 功能 ⊢ {Memory_Sovereignty, Init_Memory, Validate_Sovereignty}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.memory_sovereignty import (  # noqa: F401
    MemorySovereigntyContext,
)

