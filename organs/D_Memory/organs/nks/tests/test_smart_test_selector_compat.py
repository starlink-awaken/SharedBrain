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
# Test Smart Test Selector Compat ≡ Test
# 内涵 ≝ {Test, Smart, Test, Selector, Compat}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestSmartTestSelectorCompat)}
# 功能 ⊢ {Test_Smart, Smart_Test, Test_Init}
# =============================================================================


from importlib import import_module

from organs.D_Memory.organs.nks.smart_test_selector import (
    SelectionHistoryRecord,
    SelectionItem,
    SelectionReport,
    SelectionTestInfo,
    SmartTestSelector,
)


def test_smart_test_selector_facade_reexports_internal_implementation() -> None:
    internal_module = import_module("organs.D_Memory.organs.nks._smart_test_selector")

    assert SmartTestSelector is internal_module.SmartTestSelector
    assert SelectionTestInfo is internal_module.SelectionTestInfo
    assert SelectionItem is internal_module.SelectionItem
    assert SelectionReport is internal_module.SelectionReport
    assert SelectionHistoryRecord is internal_module.SelectionHistoryRecord
