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
# Intent Cache ≡ Module
# 内涵 ≝ {Intent, Cache}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IntentCache)}
# 功能 ⊢ {Intent_Cache, Init_Intent, Validate_Cache}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.intent_cache import (  # noqa: F401
    CacheEntry,
    IntentCache,
)

