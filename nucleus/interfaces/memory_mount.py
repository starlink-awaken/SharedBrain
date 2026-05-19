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
# Memory Mount ≡ Module
# 内涵 ≝ {Memory, Mount}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MemoryMount)}
# 功能 ⊢ {Memory_Mount, Init_Memory, Validate_Mount}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.memory_mount import (  # noqa: F401
    MemoryMount,
)

