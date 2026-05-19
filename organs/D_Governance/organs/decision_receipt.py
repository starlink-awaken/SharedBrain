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
# Decision Receipt ≡ Module
# 内涵 ≝ {Decision, Receipt}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DecisionReceipt)}
# 功能 ⊢ {Decision_Receipt, Init_Decision, Validate_Receipt}
# =============================================================================

# ---
# domain: D-Governance
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Governance decision receipt surface."""

from importlib import import_module
from typing import TYPE_CHECKING

_TARGET_MODULE = "organs.D_Governance.organs.governance.review.decision_receipt"
_PRIVATE_EXPORTS: set[str] = set()

if TYPE_CHECKING:
    from organs.D_Governance.organs.governance.review.decision_receipt import (
        DecisionReceipt,
        DecisionReceiptManager,
    )

__all__ = [
    "DecisionReceipt",
    "DecisionReceiptManager",
]


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
