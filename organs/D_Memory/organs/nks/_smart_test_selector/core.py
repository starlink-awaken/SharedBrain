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
# Core ≡ Module
# 内涵 ≝ {Core}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Core)}
# 功能 ⊢ {Init_Core, Execute_Core, Validate_Core}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---

import os
from pathlib import Path

from ..impact_analyzer import ImpactAnalyzer
from .discovery import DiscoveryMixin
from .history import HistoryMixin
from .selection import SelectionMixin


class SmartTestSelectorCore(SelectionMixin, DiscoveryMixin, HistoryMixin):
    """Internal SmartTestSelector implementation."""

    STRATEGY_PRIORITIES = {
        "direct": 1,
        "history": 1,
        "transitive": 2,
        "risk": 3,
        "time": 4,
    }
    DEFAULT_STRATEGIES = ["direct", "transitive", "history", "risk", "time"]
    DEFAULT_TEST_PATTERNS = ["test_*.py", "*_test.py"]
    DEFAULT_MAX_DEPTH = 3

    def __init__(
        self,
        graph_store: object,
        query_engine: object,
        test_history_db: str | None = None,
        *,
        metadata_path: str,
    ) -> None:
        super().__init__(metadata_path=metadata_path)

        self.store = graph_store
        self.engine = query_engine
        self.impact_analyzer = ImpactAnalyzer(graph_store)

        if test_history_db:
            self.test_history_db = test_history_db
        else:
            try:
                from nucleus.Z_Microkernel.facades import get_path_resolver

                resolver = get_path_resolver()
                self.test_history_db = str(resolver.resolve_db("memory", "test_history.db"))
            except ImportError:
                root_path = os.environ.get("BOS_ROOT", ".")
                self.test_history_db = str(
                    Path(root_path) / "data" / "db" / "organs" / "memory" / "test_history.db"
                )

        self._init_history_db()
        self._test_discovery_cache = None
        self._test_patterns = self.DEFAULT_TEST_PATTERNS
        self._deduct_metabolic_tax(amount=5.0)

    def ping(self) -> bool:
        """Health check for SmartTestSelector."""
        try:
            if not self.store.ping():
                return False

            with self._get_history_connection() as conn:
                conn.execute("SELECT 1").fetchone()

            return True
        except (sqlite3.Error, OSError, TypeError):
            return False

    def _handle_select(self, params: dict) -> dict:
        """Handle 'select' action via BOS-URI protocol."""
        report = self.select_tests(
            changed_files=params.get("changed_files", []),
            strategies=params.get("strategies"),
            max_tests=params.get("max_tests"),
            max_duration=params.get("max_duration"),
            min_coverage=params.get("min_coverage", 0.8),
        )
        return {"status": "success", "report": report.to_dict()}
