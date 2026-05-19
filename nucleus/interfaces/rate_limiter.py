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
# Rate Limiter ≡ Module
# 内涵 ≝ {Rate, Limiter}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, RateLimiter)}
# 功能 ⊢ {Rate_Limiter, Init_Rate, Validate_Limiter}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.rate_limiter import (  # noqa: F401
    IRateLimiter,
    get_registered_rate_limiter,
    register_rate_limiter,
)

