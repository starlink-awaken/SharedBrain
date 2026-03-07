from __future__ import annotations

import json
import logging
import os
import sqlite3
import sys
import time
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from pathlib import Path as P

from base_membrane import BaseMembrane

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

_log = logging.getLogger(__name__)
# Inject nucleus paths
sys.path.insert(
    0, str(P(__file__).parent.parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs")
)

_log = logging.getLogger(__name__)


# Import GraphStore types
try:
    from graph_store import Entity, GraphStore
    from impact_analyzer import ImpactAnalyzer, ImpactReport
    from query_engine import GraphQueryEngine
except ImportError:
    # Fallback for direct import
    sys.path.insert(0, str(P(__file__).parent))
    from graph_store import Entity, GraphStore
    from impact_analyzer import ImpactAnalyzer, ImpactReport
    from query_engine import GraphQueryEngine


@dataclass
class SelectionTestInfo:
    """Information about a discovered test."""

    test_file: str
    test_function: str | None
    test_class: str | None
    line_number: int
    decorators: list[str]
    estimated_duration: float  # Seconds
    last_modified: float
    entity_mappings: list[str]  # Entity IDs this test covers


@dataclass
class SelectionItem:
    """A selected test with selection metadata."""

    test_file: str
    test_function: str | None
    selection_reason: str  # Why this test was selected
    priority: int  # 1 (highest) to 5 (lowest)
    estimated_duration: float  # Seconds
    coverage_score: float  # 0.0 - 1.0
    strategy: str  # Which strategy selected this test


@dataclass
class SelectionReport:
    """Complete test selection report."""

    selected_tests: list[SelectionItem]
    total_tests_in_suite: int
    selection_ratio: float  # selected / total
    estimated_duration: float
    coverage_percentage: float
    selection_breakdown: dict[str, int]  # By strategy
    parallel_groups: list[list[SelectionItem]]  # Tests that can run in parallel

    def to_dict(self) -> dict:
        """Convert report to dictionary format."""
        return {
            "selected_tests": [
                {
                    "test_file": t.test_file,
                    "test_function": t.test_function,
                    "selection_reason": t.selection_reason,
                    "priority": t.priority,
                    "estimated_duration": t.estimated_duration,
                    "coverage_score": t.coverage_score,
                    "strategy": t.strategy,
                }
                for t in self.selected_tests
            ],
            "total_tests_in_suite": self.total_tests_in_suite,
            "selection_ratio": round(self.selection_ratio, 4),
            "estimated_duration": round(self.estimated_duration, 2),
            "coverage_percentage": round(self.coverage_percentage, 4),
            "selection_breakdown": self.selection_breakdown,
            "parallel_group_count": len(self.parallel_groups),
        }

    def get_summary(self) -> str:
        """Generate human-readable summary."""
        lines = [
            "=" * 60,
            "SMART TEST SELECTION REPORT",
            "=" * 60,
            f"Selected: {len(self.selected_tests)} of {self.total_tests_in_suite} tests",
            f"Selection Ratio: {self.selection_ratio:.1%}",
            f"Estimated Duration: {self.estimated_duration:.1f}s",
            f"Coverage: {self.coverage_percentage:.1%}",
            f"Parallel Groups: {len(self.parallel_groups)}",
            "",
            "Selection Breakdown:",
        ]
        for strategy, count in self.selection_breakdown.items():
            lines.append(f"  {strategy}: {count}")
        lines.append("=" * 60)
        return "\n".join(lines)


@dataclass
class SelectionHistoryRecord:
    """Test execution history record."""

    test_file: str
    test_function: str | None
    passed: bool
    duration: float
    timestamp: float
    changed_files: list[str]  # Files changed before this test run
    failure_reason: str | None = None


class SmartTestSelector(BaseMembrane):
    """
    SmartTestSelector - Intelligent test selection for code changes.

    Selects tests based on code changes using multiple strategies:
    1. Direct Impact - Tests directly testing changed entities
    2. Transitive Impact - Tests for entities affected by changes
    3. Historical - Tests that failed when similar code changed
    4. Risk-based - High-risk changes → more tests
    5. Time-based - Recently modified tests first

    Integrates with NKS GraphStore for entity coverage tracking
    and maintains test history for intelligent selection.
    """

    # Strategy priorities (lower = higher priority)
    STRATEGY_PRIORITIES = {
        "direct": 1,
        "history": 1,
        "transitive": 2,
        "risk": 3,
        "time": 4,
    }

    # Default configuration
    DEFAULT_STRATEGIES = ["direct", "transitive", "history", "risk", "time"]
    DEFAULT_TEST_PATTERNS = ["test_*.py", "*_test.py"]
    DEFAULT_MAX_DEPTH = 3

    def __init__(
        self,
        graph_store: GraphStore,
        query_engine: GraphQueryEngine,
        test_history_db: str | None = None,
    ):
        """
        Initialize SmartTestSelector.

        Args:
            graph_store: GraphStore for entity information
            query_engine: GraphQueryEngine for traversals
            test_history_db: Path to SQLite database for test history
        """
        metadata_path = "organs/D-Memory/organs/nks/smart_test_selector.py"
        super().__init__(metadata_path=metadata_path)

        self.store = graph_store
        self.engine = query_engine
        self.impact_analyzer = ImpactAnalyzer(graph_store)

        # Initialize test history database
        if test_history_db:
            self.test_history_db = test_history_db
        else:
            root_path = os.environ.get("BOS_ROOT", ".")
            self.test_history_db = str(
                Path(root_path) / "organs" / "D-Memory" / "data" / "test_history.db"
            )

        self._init_history_db()

        # Cache for discovered tests
        self._test_discovery_cache: list[SelectionTestInfo] | None = None
        self._test_patterns = self.DEFAULT_TEST_PATTERNS

        # Metabolic tax for initialization
        self._deduct_metabolic_tax(amount=5.0)

    def _init_history_db(self) -> None:
        """Initialize test history database schema."""
        db_path = Path(self.test_history_db)
        db_path.parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(str(db_path), timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS test_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_file TEXT NOT NULL,
                test_function TEXT,
                passed INTEGER NOT NULL,
                duration REAL NOT NULL,
                timestamp REAL NOT NULL,
                changed_files TEXT NOT NULL,
                failure_reason TEXT
            )
        """
        )

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_test_history_file
            ON test_history(test_file)
        """
        )

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_test_history_timestamp
            ON test_history(timestamp)
        """
        )

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_test_history_passed
            ON test_history(passed)
        """
        )

        # Entity coverage table
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS entity_coverage (
                entity_id TEXT NOT NULL,
                test_file TEXT NOT NULL,
                test_function TEXT,
                coverage_type TEXT NOT NULL,  -- 'direct', 'indirect'
                PRIMARY KEY (entity_id, test_file, test_function)
            )
        """
        )

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_coverage_entity
            ON entity_coverage(entity_id)
        """
        )

        conn.commit()
        conn.close()

    def _get_history_connection(self) -> sqlite3.Connection:
        """Get database connection for history."""
        conn = sqlite3.connect(self.test_history_db, timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.row_factory = sqlite3.Row
        return conn

    def select_tests(
        self,
        changed_files: list[str],
        strategies: list[str] | None = None,
        max_tests: int | None = None,
        max_duration: float | None = None,
        min_coverage: float = 0.8,
    ) -> SelectionReport:
        """
        Select relevant tests for code changes.

        Args:
            changed_files: Files that were modified
            strategies: Selection strategies to use
            max_tests: Maximum number of tests to select
            max_duration: Maximum total test duration (seconds)
            min_coverage: Minimum coverage target

        Returns:
            SelectionReport with selected tests and metadata
        """
        # Constraint check
        self._constraint_check("select_tests")

        # Use default strategies if not specified
        if strategies is None:
            strategies = self.DEFAULT_STRATEGIES

        # Validate strategies
        invalid = set(strategies) - set(self.DEFAULT_STRATEGIES)
        if invalid:
            raise ValueError(f"Invalid strategies: {invalid}. Valid: {self.DEFAULT_STRATEGIES}")

        # Find entities from changed files
        changed_entities = self._find_entities_from_files(changed_files)

        # Get impact report for risk analysis
        impact_report = None
        if "risk" in strategies or "transitive" in strategies:
            if changed_entities:
                impact_report = self.impact_analyzer.analyze_impact(
                    [e.entity_id for e in changed_entities], "modify"
                )

        # Collect selections from each strategy
        all_selections: list[SelectionItem] = []
        selection_breakdown: dict[str, int] = {}

        if "direct" in strategies and changed_entities:
            direct_selections = self._select_by_direct_impact(changed_entities)
            all_selections.extend(direct_selections)
            selection_breakdown["direct"] = len(direct_selections)

        if "transitive" in strategies and changed_entities:
            transitive_selections = self._select_by_transitive_impact(changed_entities)
            all_selections.extend(transitive_selections)
            selection_breakdown["transitive"] = len(transitive_selections)

        if "history" in strategies:
            history_selections = self._select_by_history(changed_files)
            all_selections.extend(history_selections)
            selection_breakdown["history"] = len(history_selections)

        if "risk" in strategies and impact_report:
            risk_selections = self._select_by_risk(impact_report)
            all_selections.extend(risk_selections)
            selection_breakdown["risk"] = len(risk_selections)

        if "time" in strategies:
            time_selections = self._select_by_time(changed_files)
            all_selections.extend(time_selections)
            selection_breakdown["time"] = len(time_selections)

        # Rank and deduplicate
        final_selections = self._rank_and_deduplicate(all_selections, max_tests, max_duration)

        # Calculate coverage
        coverage_percentage = self._calculate_coverage(final_selections, changed_entities)

        # If coverage is below minimum, add more tests
        if coverage_percentage < min_coverage:
            final_selections = self._ensure_coverage(
                final_selections, changed_entities, min_coverage, max_tests, max_duration
            )
            coverage_percentage = self._calculate_coverage(final_selections, changed_entities)

        # Create parallel execution groups
        parallel_groups = self._create_parallel_groups(final_selections)

        # Get total test count
        all_tests = self.discover_tests()

        report = SelectionReport(
            selected_tests=final_selections,
            total_tests_in_suite=len(all_tests),
            selection_ratio=len(final_selections) / max(len(all_tests), 1),
            estimated_duration=sum(t.estimated_duration for t in final_selections),
            coverage_percentage=coverage_percentage,
            selection_breakdown=selection_breakdown,
            parallel_groups=parallel_groups,
        )

        # Metabolic tax for selection
        self._deduct_metabolic_tax(amount=2.0 + len(changed_files) * 0.1)

        return report

    def _find_entities_from_files(self, changed_files: list[str]) -> list[Entity]:
        """Find entities associated with changed files."""
        entities: list[Entity] = []
        seen_ids: set[str] = set()

        for file_path in changed_files:
            # Get candidate entities
            candidates = self.store.get_candidate_entities(source_file=file_path)
            for candidate in candidates:
                if candidate.entity_id not in seen_ids:
                    seen_ids.add(candidate.entity_id)
                    # Try to get canonical entity
                    entity = self.store.get_entity(candidate.entity_id)
                    if entity:
                        entities.append(entity)

            # Also check canonical entities
            all_entities = self.store.search_entities(limit=10000)
            for entity in all_entities:
                if entity.entity_id not in seen_ids:
                    for source_file in entity.source_files:
                        if file_path in source_file or source_file in file_path:
                            seen_ids.add(entity.entity_id)
                            entities.append(entity)
                            break

        return entities

    def _select_by_direct_impact(self, changed_entities: list[Entity]) -> list[SelectionItem]:
        """Select tests that directly test changed entities."""
        selections: list[SelectionItem] = []

        for entity in changed_entities:
            # Find tests that cover this entity
            test_files = self.get_test_coverage_for_entity(entity.entity_id)

            for test_file in test_files:
                selection = SelectionItem(
                    test_file=test_file,
                    test_function=None,
                    selection_reason=f"Directly tests {entity.name}",
                    priority=1,
                    estimated_duration=self._estimate_test_duration(test_file),
                    coverage_score=1.0,
                    strategy="direct",
                )
                selections.append(selection)

        return selections

    def _select_by_transitive_impact(
        self, changed_entities: list[Entity], depth: int = 2
    ) -> list[SelectionItem]:
        """Select tests for entities affected by changes."""
        selections: list[SelectionItem] = []
        impacted_entity_ids: set[str] = set()

        for entity in changed_entities:
            # Use BFS to find transitively impacted entities
            visited: set[str] = {entity.entity_id}
            queue: deque[tuple[str, int]] = deque([(entity.entity_id, 0)])

            while queue:
                current_id, current_depth = queue.popleft()

                if current_depth >= depth:
                    continue

                # Get outgoing relations
                relations = self.store.get_relations_for_entity(current_id, direction="outgoing")

                for relation in relations:
                    target_id = relation.target_id
                    if target_id not in visited:
                        visited.add(target_id)
                        impacted_entity_ids.add(target_id)
                        queue.append((target_id, current_depth + 1))

        # Find tests for impacted entities
        for entity_id in impacted_entity_ids:
            entity = self.store.get_entity(entity_id)
            if not entity:
                continue

            test_files = self.get_test_coverage_for_entity(entity_id)
            for test_file in test_files:
                selection = SelectionItem(
                    test_file=test_file,
                    test_function=None,
                    selection_reason=f"Tests entity affected by changes: {entity.name}",
                    priority=2,
                    estimated_duration=self._estimate_test_duration(test_file),
                    coverage_score=0.7,
                    strategy="transitive",
                )
                selections.append(selection)

        return selections

    def _select_by_history(self, changed_files: list[str]) -> list[SelectionItem]:
        """Select tests that historically failed with similar changes."""
        selections: list[SelectionItem] = []

        with self._get_history_connection() as conn:
            # Find tests that failed when similar files were changed
            for file_pattern in changed_files:
                # Get file name for pattern matching
                file_name = Path(file_pattern).name

                cursor = conn.execute(
                    """
                    SELECT test_file, test_function, COUNT(*) as failure_count,
                           AVG(duration) as avg_duration
                    FROM test_history
                    WHERE passed = 0 AND (
                        changed_files LIKE ? OR
                        changed_files LIKE ?
                    )
                    GROUP BY test_file, test_function
                    ORDER BY failure_count DESC
                    LIMIT 20
                """,
                    (f"%{file_pattern}%", f"%{file_name}%"),
                )

                for row in cursor.fetchall():
                    # Higher priority for frequently failing tests
                    priority = 1 if row["failure_count"] > 2 else 2

                    selection = SelectionItem(
                        test_file=row["test_file"],
                        test_function=row["test_function"],
                        selection_reason=f"Failed {row['failure_count']} times with similar changes",
                        priority=priority,
                        estimated_duration=row["avg_duration"]
                        or self._estimate_test_duration(row["test_file"]),
                        coverage_score=0.8,
                        strategy="history",
                    )
                    selections.append(selection)

        return selections

    def _select_by_risk(self, impact_report: ImpactReport) -> list[SelectionItem]:
        """Select additional tests based on risk level."""
        selections: list[SelectionItem] = []

        # Higher risk = more comprehensive testing
        risk_level = impact_report.risk_score

        if risk_level >= 0.8:  # Critical risk
            # Select all tests for critical entities
            for entity in impact_report.changed_entities + impact_report.direct_impacts:
                test_files = self.get_test_coverage_for_entity(entity.entity_id)
                for test_file in test_files:
                    selection = SelectionItem(
                        test_file=test_file,
                        test_function=None,
                        selection_reason=f"Critical risk: {entity.name}",
                        priority=1,
                        estimated_duration=self._estimate_test_duration(test_file),
                        coverage_score=0.9,
                        strategy="risk",
                    )
                    selections.append(selection)

        elif risk_level >= 0.5:  # High risk
            # Add integration tests
            all_tests = self.discover_tests()
            for test in all_tests:
                if "integration" in test.test_file.lower():
                    selection = SelectionItem(
                        test_file=test.test_file,
                        test_function=test.test_function,
                        selection_reason="High risk: including integration tests",
                        priority=2,
                        estimated_duration=test.estimated_duration,
                        coverage_score=0.6,
                        strategy="risk",
                    )
                    selections.append(selection)

        return selections

    def _select_by_time(self, changed_files: list[str]) -> list[SelectionItem]:
        """Select recently modified tests first."""
        selections: list[SelectionItem] = []

        all_tests = self.discover_tests()
        current_time = time.time()

        # Sort by modification time
        sorted_tests = sorted(all_tests, key=lambda t: t.last_modified, reverse=True)

        # Select top 20% recently modified
        recent_count = max(1, len(sorted_tests) // 5)

        for test in sorted_tests[:recent_count]:
            age_days = (current_time - test.last_modified) / (24 * 3600)

            if age_days < 1:  # Modified within last day
                priority = 3
                reason = "Modified within last day"
            elif age_days < 7:  # Modified within last week
                priority = 4
                reason = "Modified within last week"
            else:
                continue  # Skip older tests

            selection = SelectionItem(
                test_file=test.test_file,
                test_function=test.test_function,
                selection_reason=reason,
                priority=priority,
                estimated_duration=test.estimated_duration,
                coverage_score=0.5,
                strategy="time",
            )
            selections.append(selection)

        return selections

    def _rank_and_deduplicate(
        self,
        selections: list[SelectionItem],
        max_tests: int | None,
        max_duration: float | None,
    ) -> list[SelectionItem]:
        """Rank by priority and remove duplicates."""
        # Create unique key for each selection
        seen: dict[str, SelectionItem] = {}

        for selection in selections:
            key = f"{selection.test_file}::{selection.test_function or ''}"

            if key in seen:
                # Keep the one with higher priority (lower number)
                existing = seen[key]
                if selection.priority < existing.priority:
                    seen[key] = selection
                elif selection.priority == existing.priority:
                    # Merge strategies and take higher coverage
                    selection.selection_reason = (
                        f"{existing.selection_reason}; {selection.selection_reason}"
                    )
                    selection.coverage_score = max(
                        selection.coverage_score, existing.coverage_score
                    )
                    seen[key] = selection
            else:
                seen[key] = selection

        # Sort by priority, then by coverage score
        unique_selections = sorted(
            seen.values(),
            key=lambda s: (s.priority, -s.coverage_score, s.estimated_duration),
        )

        # Apply max_tests constraint
        if max_tests:
            unique_selections = unique_selections[:max_tests]

        # Apply max_duration constraint
        if max_duration:
            total_duration = 0.0
            filtered: list[SelectionItem] = []
            for selection in unique_selections:
                if total_duration + selection.estimated_duration <= max_duration:
                    filtered.append(selection)
                    total_duration += selection.estimated_duration
            unique_selections = filtered

        return unique_selections

    def _calculate_coverage(
        self, selections: list[SelectionItem], changed_entities: list[Entity]
    ) -> float:
        """Calculate coverage percentage for changed entities."""
        if not changed_entities:
            return 1.0

        covered_entities: set[str] = set()

        for selection in selections:
            # Get entities covered by this test
            with self._get_history_connection() as conn:
                cursor = conn.execute(
                    "SELECT entity_id FROM entity_coverage WHERE test_file = ?",
                    (selection.test_file,),
                )
                for row in cursor.fetchall():
                    covered_entities.add(row["entity_id"])

        # Calculate percentage
        changed_ids = {e.entity_id for e in changed_entities}
        covered_changed = changed_ids & covered_entities

        return len(covered_changed) / max(len(changed_ids), 1)

    def _ensure_coverage(
        self,
        current_selections: list[SelectionItem],
        changed_entities: list[Entity],
        min_coverage: float,
        max_tests: int | None,
        max_duration: float | None,
    ) -> list[SelectionItem]:
        """Ensure minimum coverage by adding more tests."""
        all_tests = self.discover_tests()
        current_ids = {f"{s.test_file}::{s.test_function or ''}" for s in current_selections}

        # Add tests until coverage is met or limits reached
        for test in all_tests:
            if max_tests and len(current_selections) >= max_tests:
                break

            key = f"{test.test_file}::{test.test_function or ''}"
            if key in current_ids:
                continue

            # Check duration constraint
            if max_duration:
                current_duration = sum(s.estimated_duration for s in current_selections)
                if current_duration + test.estimated_duration > max_duration:
                    continue

            # Add as coverage filler
            selection = SelectionItem(
                test_file=test.test_file,
                test_function=test.test_function,
                selection_reason="Added to meet coverage requirements",
                priority=5,
                estimated_duration=test.estimated_duration,
                coverage_score=0.3,
                strategy="coverage_filler",
            )
            current_selections.append(selection)
            current_ids.add(key)

            # Check if coverage is now sufficient
            coverage = self._calculate_coverage(current_selections, changed_entities)
            if coverage >= min_coverage:
                break

        return current_selections

    def _create_parallel_groups(self, selections: list[SelectionItem]) -> list[list[SelectionItem]]:
        """Create groups of tests that can run in parallel."""
        # Group by test file first (tests in same file should run sequentially)
        file_groups: dict[str, list[SelectionItem]] = {}
        for selection in selections:
            if selection.test_file not in file_groups:
                file_groups[selection.test_file] = []
            file_groups[selection.test_file].append(selection)

        # Create parallel groups based on estimated duration balance
        parallel_groups: list[list[SelectionItem]] = []
        target_duration = sum(s.estimated_duration for s in selections) / max(len(file_groups), 1)

        current_group: list[SelectionItem] = []
        current_duration = 0.0

        for file_selections in file_groups.values():
            file_duration = sum(s.estimated_duration for s in file_selections)

            # Start new group if current would exceed target
            if current_group and current_duration + file_duration > target_duration * 1.5:
                parallel_groups.append(current_group)
                current_group = []
                current_duration = 0.0

            current_group.extend(file_selections)
            current_duration += file_duration

        if current_group:
            parallel_groups.append(current_group)

        return parallel_groups

    def _estimate_test_duration(self, test_file: str) -> float:
        """Estimate test duration based on historical data or file size."""
        with self._get_history_connection() as conn:
            cursor = conn.execute(
                "SELECT AVG(duration) as avg_duration FROM test_history WHERE test_file = ?",
                (test_file,),
            )
            row = cursor.fetchone()
            if row and row["avg_duration"]:
                return max(row["avg_duration"], 0.1)

        # Fallback: estimate based on file size
        try:
            file_path = Path(os.environ.get("BOS_ROOT", ".")) / test_file
            if file_path.exists():
                lines = len(file_path.read_text().splitlines())
                # Rough estimate: 0.01s per line
                return max(lines * 0.01, 1.0)
        except (OSError, TypeError, ValueError):
            pass

        return 5.0  # Default 5 seconds

    def discover_tests(
        self, test_directory: str = "tests", pattern: str = "test_*.py"
    ) -> list[SelectionTestInfo]:
        """
        Discover all tests in the codebase.

        Args:
            test_directory: Root directory for tests
            pattern: Glob pattern for test files

        Returns:
            List of SelectionTestInfo objects
        """
        # Check cache
        if self._test_discovery_cache is not None:
            return self._test_discovery_cache

        tests: list[SelectionTestInfo] = []
        root_path = Path(os.environ.get("BOS_ROOT", "."))
        tests_dir = root_path / test_directory

        if not tests_dir.exists():
            self._test_discovery_cache = tests
            return tests

        # Find test files
        for test_pattern in self._test_patterns:
            for test_file in tests_dir.rglob(test_pattern):
                tests.extend(self._parse_test_file(test_file, root_path))

        self._test_discovery_cache = tests

        # Metabolic tax for discovery
        self._deduct_metabolic_tax(amount=0.5 + len(tests) * 0.01)

        return tests

    def _parse_test_file(self, file_path: Path, root_path: Path) -> list[SelectionTestInfo]:
        """Parse a test file to extract test functions."""
        tests: list[SelectionTestInfo] = []
        relative_path = str(file_path.relative_to(root_path))

        try:
            content = file_path.read_text()
            lines = content.splitlines()

            # Get file modification time
            last_modified = file_path.stat().st_mtime

            current_class: str | None = None
            decorators: list[str] = []

            for line_num, line in enumerate(lines, 1):
                stripped = line.strip()

                # Track class definitions
                if stripped.startswith("class "):
                    class_match = stripped.split("class ")[1].split("(")[0].split(":")[0]
                    current_class = class_match.strip()
                    continue

                # Track decorators
                if stripped.startswith("@"):
                    decorators.append(stripped)
                    continue

                # Find test function definitions
                if stripped.startswith("def test_"):
                    func_name = stripped.split("def ")[1].split("(")[0].strip()

                    test_info = SelectionTestInfo(
                        test_file=relative_path,
                        test_function=func_name,
                        test_class=current_class,
                        line_number=line_num,
                        decorators=decorators.copy(),
                        estimated_duration=5.0,  # Default
                        last_modified=last_modified,
                        entity_mappings=[],  # To be populated later
                    )

                    tests.append(test_info)
                    decorators = []

        except (SyntaxError, TypeError, ValueError):
            if os.environ.get("BOS_DEBUG"):
                _log.info("⚠️ [SmartTestSelector] Failed to parse {file_path}: {e}")

        # If no test functions found, treat the file itself as a test
        if not tests:
            tests.append(
                SelectionTestInfo(
                    test_file=relative_path,
                    test_function=None,
                    test_class=None,
                    line_number=0,
                    decorators=[],
                    estimated_duration=5.0,
                    last_modified=last_modified,
                    entity_mappings=[],
                )
            )

        return tests

    def update_test_history(
        self,
        test_results: dict[str, dict],  # test_file -> {passed, duration, timestamp}
    ) -> bool:
        """
        Update test execution history for future selections.

        Args:
            test_results: Dictionary mapping test files to result details

        Returns:
            True if successful
        """
        with self._get_history_connection() as conn:
            for test_file, result in test_results.items():
                conn.execute(
                    """
                    INSERT INTO test_history
                    (test_file, test_function, passed, duration, timestamp, changed_files, failure_reason)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        test_file,
                        result.get("test_function"),
                        1 if result.get("passed", False) else 0,
                        result.get("duration", 0.0),
                        result.get("timestamp", time.time()),
                        json.dumps(result.get("changed_files", [])),
                        result.get("failure_reason"),
                    ),
                )

            conn.commit()

        # Metabolic tax for history update
        self._deduct_metabolic_tax(amount=0.1 + len(test_results) * 0.01)

        return True

    def get_test_coverage_for_entity(self, entity_id: str) -> list[str]:
        """
        Get tests that cover a specific entity.

        Args:
            entity_id: Entity identifier

        Returns:
            List of test file paths
        """
        test_files: set[str] = set()

        with self._get_history_connection() as conn:
            cursor = conn.execute(
                "SELECT test_file FROM entity_coverage WHERE entity_id = ?",
                (entity_id,),
            )
            for row in cursor.fetchall():
                test_files.add(row["test_file"])

        # Also infer from naming patterns
        entity = self.store.get_entity(entity_id)
        if entity:
            entity_name = entity.name.lower()
            root_path = Path(os.environ.get("BOS_ROOT", "."))
            tests_dir = root_path / "tests"

            if tests_dir.exists():
                for pattern in self._test_patterns:
                    for test_file in tests_dir.rglob(pattern):
                        test_name = test_file.stem.lower()
                        # Check if test name contains entity name
                        if (
                            entity_name in test_name
                            or test_name.replace("test_", "") in entity_name
                        ):
                            test_files.add(str(test_file.relative_to(root_path)))

        return sorted(test_files)

    def register_test_coverage(
        self,
        test_file: str,
        test_function: str | None,
        entity_ids: list[str],
        coverage_type: str = "direct",
    ) -> bool:
        """
        Register that a test covers certain entities.

        Args:
            test_file: Path to test file
            test_function: Test function name (optional)
            entity_ids: List of entity IDs covered
            coverage_type: 'direct' or 'indirect'

        Returns:
            True if successful
        """
        with self._get_history_connection() as conn:
            for entity_id in entity_ids:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO entity_coverage
                    (entity_id, test_file, test_function, coverage_type)
                    VALUES (?, ?, ?, ?)
                    """,
                    (entity_id, test_file, test_function, coverage_type),
                )

            conn.commit()

        return True

    def analyze_test_failure_patterns(self, test_file: str) -> dict:
        """
        Analyze failure patterns for a specific test.

        Args:
            test_file: Path to test file

        Returns:
            Dictionary with failure pattern analysis
        """
        with self._get_history_connection() as conn:
            cursor = conn.execute(
                """
                SELECT passed, duration, timestamp, changed_files
                FROM test_history
                WHERE test_file = ?
                ORDER BY timestamp DESC
                LIMIT 100
                """,
                (test_file,),
            )

            runs = cursor.fetchall()

            if not runs:
                return {"error": "No history found"}

            total_runs = len(runs)
            failures = sum(1 for r in runs if not r["passed"])

            # Find common changed files in failures
            failure_files: dict[str, int] = {}
            for run in runs:
                if not run["passed"]:
                    files = json.loads(run["changed_files"])
                    for f in files:
                        failure_files[f] = failure_files.get(f, 0) + 1

            # Sort by frequency
            common_failure_files = sorted(failure_files.items(), key=lambda x: x[1], reverse=True)[
                :10
            ]

            return {
                "total_runs": total_runs,
                "failures": failures,
                "failure_rate": failures / max(total_runs, 1),
                "avg_duration": sum(r["duration"] for r in runs) / max(total_runs, 1),
                "common_failure_files": common_failure_files,
                "is_flaky": failures > 0 and failures < total_runs * 0.5,
            }

    def ping(self) -> bool:
        """Health check for SmartTestSelector."""
        try:
            # Check graph store
            if not self.store.ping():
                return False

            # Check history database
            with self._get_history_connection() as conn:
                conn.execute("SELECT 1").fetchone()

            return True
        except (sqlite3.Error, OSError, TypeError):
            return False

    def _handle_select(self, params: dict) -> dict:
        """Handle 'select' action via BOS-URI protocol."""
        changed_files = params.get("changed_files", [])
        strategies = params.get("strategies")
        max_tests = params.get("max_tests")
        max_duration = params.get("max_duration")
        min_coverage = params.get("min_coverage", 0.8)

        report = self.select_tests(
            changed_files=changed_files,
            strategies=strategies,
            max_tests=max_tests,
            max_duration=max_duration,
            min_coverage=min_coverage,
        )

        return {"status": "success", "report": report.to_dict()}

    def _handle_history(self, params: dict) -> dict:
        """Handle 'history' action via BOS-URI protocol."""
        test_results = params.get("test_results", {})
        success = self.update_test_history(test_results)
        return {"status": "success" if success else "error"}

    def _handle_coverage(self, params: dict) -> dict:
        """Handle 'coverage' action via BOS-URI protocol."""
        entity_id = params.get("entity_id")
        if not entity_id:
            return {"status": "error", "message": "entity_id required"}

        test_files = self.get_test_coverage_for_entity(entity_id)
        return {"status": "success", "test_files": test_files}

    def _handle_discover(self, params: dict) -> dict:
        """Handle 'discover' action via BOS-URI protocol."""
        test_directory = params.get("test_directory", "tests")
        pattern = params.get("pattern", "test_*.py")

        tests = self.discover_tests(test_directory, pattern)
        return {
            "status": "success",
            "tests": [
                {
                    "test_file": t.test_file,
                    "test_function": t.test_function,
                    "test_class": t.test_class,
                    "line_number": t.line_number,
                    "estimated_duration": t.estimated_duration,
                    "last_modified": t.last_modified,
                }
                for t in tests
            ],
        }
