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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================


from .core import SmartTestSelectorCore
from .models import (
    SelectionHistoryRecord,
    SelectionItem,
    SelectionReport,
    SelectionTestInfo,
)

__all__ = [
    "SmartTestSelector",
    "SmartTestSelectorCore",
    "SelectionTestInfo",
    "SelectionItem",
    "SelectionReport",
    "SelectionHistoryRecord",
]


def __getattr__(name: str) -> object:
    if name == "SmartTestSelector":
        from ..smart_test_selector import SmartTestSelector

        return SmartTestSelector
    raise AttributeError(name)
