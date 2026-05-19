from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Memory/AGENTS.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Smart Test Selector ≡ Test
# 内涵 ≝ {Test, Smart, Test, Selector}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestSmartTestSelector)}
# 功能 ⊢ {Test_Smart, Smart_Test, Test_Init}
# =============================================================================
import os
import tempfile
import time
from pathlib import Path

import pytest

from organs.D_Memory.organs.nks.smart_test_selector import (
    SelectionItem,
    SelectionReport,
    SelectionTestInfo,
    SmartTestSelector,
)

# Try to import GraphStore
try:
    from organs.D_Memory.organs.nks.graph_store import Entity, GraphStore
    from organs.D_Memory.organs.nks.query_engine import GraphQueryEngine

    HAS_GRAPHSTORE = True
except ImportError:
    HAS_GRAPHSTORE = False


@pytest.fixture
def temp_dir() -> object:
    """Create a temporary directory for test databases."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def mock_graph_store(temp_dir: object) -> object:
    """Create a mock GraphStore for testing."""
    if not HAS_GRAPHSTORE:
        pytest.skip("GraphStore not available")

    db_path = Path(temp_dir) / "test_graph.db"
    store = GraphStore(str(db_path))

    # Add some test entities
    entities = [
        Entity(
            entity_id="func_auth_login",
            name="auth_login",
            properties={"type": "function", "domain": "D-Immunity"},
            source_files=["organs/D-Immunity/organs/auth.py"],
        ),
        Entity(
            entity_id="func_session_create",
            name="session_create",
            properties={"type": "function", "domain": "D-Memory"},
            source_files=["organs/D-Memory/organs/session.py"],
        ),
        Entity(
            entity_id="class_user_manager",
            name="UserManager",
            properties={"type": "class", "domain": "D-Execution"},
            source_files=["organs/D-Execution/orgains/user.py"],
        ),
    ]

    for entity in entities:
        store.add_entity(entity)

    return store


@pytest.fixture
def mock_query_engine(mock_graph_store: object) -> object:
    """Create a mock GraphQueryEngine for testing."""
    if not HAS_GRAPHSTORE:
        pytest.skip("GraphStore not available")

    return GraphQueryEngine(mock_graph_store)


@pytest.fixture
def selector(mock_graph_store: object, mock_query_engine: object, temp_dir: object) -> object:
    """Create a SmartTestSelector instance for testing."""
    if not HAS_GRAPHSTORE:
        pytest.skip("GraphStore not available")

    history_db = Path(temp_dir) / "test_history.db"
    return SmartTestSelector(
        graph_store=mock_graph_store,
        query_engine=mock_query_engine,
        test_history_db=str(history_db),
    )


class TestSmartTestSelectorBasics:
    """Test basic SmartTestSelector functionality."""

    def test_initialization(self, selector: object) -> None:
        """Test that selector initializes correctly."""
        assert selector.store is not None
        assert selector.engine is not None
        assert selector.test_history_db is not None
        assert selector.impact_analyzer is not None

    def test_ping(self, selector: object) -> None:
        """Test health check."""
        assert selector.ping() is True


class TestTestSelection:
    """Test test selection functionality."""

    def test_select_tests_with_empty_changed_files(self, selector: object, temp_dir: object) -> None:
        """Test selection with no changed files and no strategies."""
        # Ensure we use an empty test directory
        os.environ["BOS_ROOT"] = temp_dir
        tests_dir = Path(temp_dir) / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)

        selector._test_discovery_cache = None

        # Select with no strategies - should return empty
        report = selector.select_tests(changed_files=[], strategies=[])

        assert isinstance(report, SelectionReport)
        assert report.selected_tests == []
        assert report.total_tests_in_suite == 0

    def test_select_tests_with_strategies(self, selector: object, temp_dir: object) -> None:
        """Test selection with specific strategies."""
        # Create a mock test directory
        os.environ["BOS_ROOT"] = temp_dir
        tests_dir = Path(temp_dir) / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)

        # Create a test file
        test_file = tests_dir / "test_auth.py"
        test_file.write_text(
            """
def test_login():
    pass

def test_logout():
    pass
"""
        )

        # Create a selector with the mock environment
        selector._test_discovery_cache = None

        report = selector.select_tests(
            changed_files=["organs/D-Immunity/organs/auth.py"],
            strategies=["direct", "time"],
            max_tests=10,
        )

        assert isinstance(report, SelectionReport)
        assert report.total_tests_in_suite >= 0
        assert len(report.selected_tests) <= 10

    def test_selection_with_max_duration(self, selector: object, temp_dir: object) -> None:
        """Test selection with max duration constraint."""
        os.environ["BOS_ROOT"] = temp_dir
        tests_dir = Path(temp_dir) / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)

        # Create multiple test files
        for i in range(5):
            test_file = tests_dir / f"test_module_{i}.py"
            test_file.write_text(
                f"""
def test_function_{i}():
    pass
"""
            )

        selector._test_discovery_cache = None

        report = selector.select_tests(
            changed_files=[],
            strategies=["time"],
            max_duration=10.0,  # 10 seconds max
        )

        total_duration = sum(t.estimated_duration for t in report.selected_tests)
        assert total_duration <= 10.0

    def test_selection_deduplication(self, selector: object) -> None:
        """Test that duplicate selections are removed."""
        # Create selections that would duplicate
        selections = [
            SelectionItem(
                test_file="test_auth.py",
                test_function="test_login",
                selection_reason="Direct",
                priority=1,
                estimated_duration=1.0,
                coverage_score=1.0,
                strategy="direct",
            ),
            SelectionItem(
                test_file="test_auth.py",
                test_function="test_login",
                selection_reason="History",
                priority=2,
                estimated_duration=1.0,
                coverage_score=0.8,
                strategy="history",
            ),
        ]

        result = selector._rank_and_deduplicate(selections, max_tests=None, max_duration=None)

        # Should deduplicate to single entry with priority 1
        assert len(result) == 1
        assert result[0].priority == 1


class TestTestHistory:
    """Test test history functionality."""

    def test_update_test_history(self, selector: object) -> None:
        """Test updating test history."""
        test_results = {
            "test_auth.py": {
                "passed": True,
                "duration": 2.5,
                "timestamp": time.time(),
                "changed_files": ["auth.py"],
            },
            "test_session.py": {
                "passed": False,
                "duration": 1.0,
                "timestamp": time.time(),
                "changed_files": ["session.py"],
                "failure_reason": "AssertionError",
            },
        }

        result = selector.update_test_history(test_results)
        assert result is True

    def test_select_by_history(self, selector: object) -> None:
        """Test history-based selection."""
        # Add some history
        test_results = {
            "test_auth.py": {
                "passed": False,
                "duration": 2.0,
                "timestamp": time.time(),
                "changed_files": ["organs/D-Immunity/organs/auth.py"],
                "failure_reason": "AssertionError",
            },
        }
        selector.update_test_history(test_results)

        # Select based on history
        selections = selector._select_by_history(["organs/D-Immunity/organs/auth.py"])

        assert len(selections) > 0
        assert selections[0].strategy == "history"
        assert "Failed" in selections[0].selection_reason


class TestTestDiscovery:
    """Test test discovery functionality."""

    def test_discover_tests(self, selector: object, temp_dir: object) -> None:
        """Test discovering tests in a directory."""
        os.environ["BOS_ROOT"] = temp_dir
        tests_dir = Path(temp_dir) / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)

        # Create test files
        test_file = tests_dir / "test_module.py"
        test_file.write_text(
            """
def test_function_one():
    pass

def test_function_two():
    pass

class TestClass:
    def test_method(self):
        pass
"""
        )

        selector._test_discovery_cache = None
        tests = selector.discover_tests(test_directory="tests")

        assert len(tests) > 0
        assert all(isinstance(t, SelectionTestInfo) for t in tests)

    def test_parse_test_file(self, selector: object, temp_dir: object) -> None:
        """Test parsing a test file."""
        os.environ["BOS_ROOT"] = temp_dir
        tests_dir = Path(temp_dir) / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)

        test_file = tests_dir / "test_example.py"
        test_file.write_text(
            """
import pytest
import logging

_log = logging.getLogger(__name__)


@pytest.fixture
def setup():
    pass

def test_simple():
    pass

def test_with_decorator():
    pass

class TestSuite:
    def test_method(self):
        pass
"""
        )

        tests = selector._parse_test_file(test_file, Path(temp_dir))

        assert len(tests) >= 3  # test_simple, test_with_decorator, test_method
        assert all(t.test_file.endswith("test_example.py") for t in tests)


class TestEntityCoverage:
    """Test entity coverage tracking."""

    def test_register_test_coverage(self, selector: object) -> None:
        """Test registering test coverage."""
        result = selector.register_test_coverage(
            test_file="test_auth.py",
            test_function="test_login",
            entity_ids=["func_auth_login", "func_session_create"],
            coverage_type="direct",
        )

        assert result is True

    def test_get_test_coverage_for_entity(self, selector: object) -> None:
        """Test getting test coverage for an entity."""
        # Register coverage
        selector.register_test_coverage(
            test_file="test_auth.py",
            test_function="test_login",
            entity_ids=["func_auth_login"],
            coverage_type="direct",
        )

        # Get coverage
        test_files = selector.get_test_coverage_for_entity("func_auth_login")

        assert "test_auth.py" in test_files


class TestParallelGroups:
    """Test parallel execution group creation."""

    def test_create_parallel_groups(self, selector: object) -> None:
        """Test creating parallel execution groups."""
        selections = [
            SelectionItem(
                test_file="tests/test_a.py",
                test_function="test_1",
                selection_reason="Direct",
                priority=1,
                estimated_duration=5.0,
                coverage_score=1.0,
                strategy="direct",
            ),
            SelectionItem(
                test_file="tests/test_a.py",
                test_function="test_2",
                selection_reason="Direct",
                priority=1,
                estimated_duration=3.0,
                coverage_score=1.0,
                strategy="direct",
            ),
            SelectionItem(
                test_file="tests/test_b.py",
                test_function="test_1",
                selection_reason="Transitive",
                priority=2,
                estimated_duration=4.0,
                coverage_score=0.7,
                strategy="transitive",
            ),
        ]

        groups = selector._create_parallel_groups(selections)

        assert len(groups) > 0
        # Tests from same file should be in same group
        assert any(len([s for s in g if s.test_file == "tests/test_a.py"]) == 2 for g in groups)


class TestRiskBasedSelection:
    """Test risk-based selection."""

    def test_select_by_risk_critical(self, selector: object, mock_graph_store: object) -> None:
        """Test risk-based selection for critical risk."""
        from organs.D_Memory.organs.nks.impact_analyzer import ImpactReport

        # Create a critical impact report
        report = ImpactReport(
            changed_entities=[
                Entity(
                    entity_id="func_critical",
                    name="critical_function",
                    properties={"type": "function"},
                    source_files=["critical.py"],
                )
            ],
            direct_impacts=[],
            transitive_impacts=[],
            risk_score=0.9,  # Critical risk
            suggested_tests=[],
            dependency_chains=[],
        )

        # Register coverage for the entity
        selector.register_test_coverage(
            test_file="test_critical.py",
            test_function=None,
            entity_ids=["func_critical"],
            coverage_type="direct",
        )

        selections = selector._select_by_risk(report)

        assert len(selections) > 0
        assert selections[0].priority == 1
        assert "Critical risk" in selections[0].selection_reason


class TestReportGeneration:
    """Test report generation."""

    def test_report_to_dict(self) -> None:
        """Test converting report to dictionary."""
        report = SelectionReport(
            selected_tests=[
                SelectionItem(
                    test_file="test.py",
                    test_function="test_func",
                    selection_reason="Direct",
                    priority=1,
                    estimated_duration=1.0,
                    coverage_score=1.0,
                    strategy="direct",
                )
            ],
            total_tests_in_suite=100,
            selection_ratio=0.01,
            estimated_duration=1.0,
            coverage_percentage=0.5,
            selection_breakdown={"direct": 1},
            parallel_groups=[],
        )

        result = report.to_dict()

        assert result["total_tests_in_suite"] == 100
        assert result["selection_ratio"] == 0.01
        assert len(result["selected_tests"]) == 1

    def test_report_summary(self) -> None:
        """Test report summary generation."""
        report = SelectionReport(
            selected_tests=[],
            total_tests_in_suite=100,
            selection_ratio=0.0,
            estimated_duration=0.0,
            coverage_percentage=0.0,
            selection_breakdown={},
            parallel_groups=[],
        )

        summary = report.get_summary()

        assert "SMART TEST SELECTION REPORT" in summary
        assert "Selected:" in summary


class TestTestInfo:
    """Test SelectionTestInfo dataclass."""

    def test_test_info_creation(self) -> None:
        """Test creating SelectionTestInfo objects."""
        info = SelectionTestInfo(
            test_file="test_example.py",
            test_function="test_something",
            test_class="TestSuite",
            line_number=10,
            decorators=["@pytest.fixture"],
            estimated_duration=5.0,
            last_modified=time.time(),
            entity_mappings=["entity_1"],
        )

        assert info.test_file == "test_example.py"
        assert info.test_function == "test_something"
        assert info.test_class == "TestSuite"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
