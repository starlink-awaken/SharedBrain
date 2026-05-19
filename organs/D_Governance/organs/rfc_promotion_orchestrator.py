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
# Rfc Promotion Orchestrator ≡ Orchestrator
# 内涵 ≝ {Rfc, Promotion, Orchestrator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RfcPromotionOrchestrator)}
# 功能 ⊢ {Rfc_Promotion, Promotion_Orchestrator, Orchestrator_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Governance rfc_promotion_orchestrator surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Governance.organs.governance.review.rfc_promotion_orchestrator"
_PRIVATE_EXPORTS: set[str] = set()


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    target_module = import_module(_TARGET_MODULE)
    public_names = {name for name in dir(target_module) if not name.startswith("_")}
    return sorted(set(globals()) | public_names)
