from __future__ import annotations

from importlib import import_module

from organs.D_Memory.organs.nks.smart_test_selector import (
    SelectionHistoryRecord,
    SelectionItem,
    SelectionReport,
    SelectionTestInfo,
    SmartTestSelector,
)


def test_smart_test_selector_facade_reexports_internal_implementation():
    internal_module = import_module("organs.D_Memory.organs.nks._smart_test_selector")

    assert SmartTestSelector is internal_module.SmartTestSelector
    assert SelectionTestInfo is internal_module.SelectionTestInfo
    assert SelectionItem is internal_module.SelectionItem
    assert SelectionReport is internal_module.SelectionReport
    assert SelectionHistoryRecord is internal_module.SelectionHistoryRecord
