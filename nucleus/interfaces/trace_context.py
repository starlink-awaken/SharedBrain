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
# Trace Context ≡ Module
# 内涵 ≝ {Trace, Context}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TraceContext)}
# 功能 ⊢ {Trace_Context, Init_Trace, Validate_Context}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.trace_context import (  # noqa: F401
    TraceContext,
    TraceSpan,
    clear_trace,
    get_current_trace,
    start_trace,
)
