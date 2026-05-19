from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Runtime Hooks Init ≡ Module
# 内涵 ≝ {Runtime, Hooks, Init}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RuntimeHooksInit)}
# 功能 ⊢ {Runtime_Hooks, Hooks_Init, Init_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

"""Auto-registration of D-Immunity runtime hooks into BaseMembrane."""

import logging

_log = logging.getLogger(__name__)


def initialize_runtime_hooks() -> bool:
    """Register D-Immunity runtime hooks into BaseMembrane.

    Call this at daemon startup or from ImmunityGuard.__init__.
    Returns True if registration succeeded.
    """
    try:
        from nucleus.Z_Microkernel.organs.base_membrane import register_membrane_runtime_hook
        from organs.D_Immunity.organs.runtime_call_tracker import membrane_hook

        register_membrane_runtime_hook(membrane_hook)
        return True
    except ImportError as exc:
        _log.warning("D-Immunity runtime hooks unavailable: %s", exc)
        return False
