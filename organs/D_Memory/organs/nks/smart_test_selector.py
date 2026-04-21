from __future__ import annotations

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

from ._smart_test_selector.core import SmartTestSelectorCore
from ._smart_test_selector.models import (
    SelectionHistoryRecord,
    SelectionItem,
    SelectionReport,
    SelectionTestInfo,
)
from .graph_store import GraphStore
from .query_engine import GraphQueryEngine

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Must intelligently select relevant tests based on code changes"
Summary: "SmartTestSelector - Intelligent test selection for code changes using multiple strategies"
Tags:
- nks
- test-selection
- impact-analysis
- test-optimization
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Smart Test Selector ≡ Test
# 内涵 ≝ {Smart, Test, Selector}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, SmartTestSelector)}
# 功能 ⊢ {Smart_Test, Test_Selector, Selector_Init}
# =============================================================================

SMART_TEST_SELECTOR_METADATA_PATH = "organs/D-Memory/organs/nks/smart_test_selector.py"


class SmartTestSelector(SmartTestSelectorCore, BaseMembrane):
    """
    Compatibility façade for the internal smart test selector implementation.

    Public API and private instance methods remain available on this class while
    the implementation lives under organs.D_Memory.organs.nks._smart_test_selector.
    """

    def __init__(
        self,
        graph_store: GraphStore,
        query_engine: GraphQueryEngine,
        test_history_db: str | None = None,
    ) -> None:
        super().__init__(
            graph_store=graph_store,
            query_engine=query_engine,
            test_history_db=test_history_db,
            metadata_path=SMART_TEST_SELECTOR_METADATA_PATH,
        )

    def _handle_history(self, params: dict) -> dict:
        """Handle 'history' action via BOS-URI protocol."""
        success = self.update_test_history(params.get("test_results", {}))
        return {"status": "success" if success else "error"}

    def _handle_coverage(self, params: dict) -> dict:
        """Handle 'coverage' action via BOS-URI protocol."""
        entity_id = params.get("entity_id")
        if not entity_id:
            return {"status": "error", "message": "entity_id required"}

        return {
            "status": "success",
            "test_files": self.get_test_coverage_for_entity(entity_id),
        }

    def _handle_discover(self, params: dict) -> dict:
        """Handle 'discover' action via BOS-URI protocol."""
        tests = self.discover_tests(
            params.get("test_directory", "tests"),
            params.get("pattern", "test_*.py"),
        )
        return {
            "status": "success",
            "tests": [
                {
                    "test_file": test.test_file,
                    "test_function": test.test_function,
                    "test_class": test.test_class,
                    "line_number": test.line_number,
                    "estimated_duration": test.estimated_duration,
                    "last_modified": test.last_modified,
                }
                for test in tests
            ],
        }


__all__ = [
    "SmartTestSelector",
    "SelectionTestInfo",
    "SelectionItem",
    "SelectionReport",
    "SelectionHistoryRecord",
]
