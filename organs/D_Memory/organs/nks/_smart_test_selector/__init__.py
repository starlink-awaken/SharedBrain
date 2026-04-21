from __future__ import annotations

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


def __getattr__(name: str):
    if name == "SmartTestSelector":
        from ..smart_test_selector import SmartTestSelector

        return SmartTestSelector
    raise AttributeError(name)
