#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for demo_smart_test_selector.py'
Tags:
- auto-metadata
---
"""

"""
Demo script for SmartTestSelector functionality.

This demonstrates the key features of SmartTestSelector:
1. Test discovery
2. Intelligent test selection based on code changes
3. History-based selection
4. Risk-based selection
5. Parallel execution planning
"""

import os
import sys
import tempfile
import time
from pathlib import Path

# Inject paths
sys.path.insert(
    0, str(Path(__file__).parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs")
)
sys.path.insert(
    0, str(Path(__file__).parent.parent.parent / "organs" / "D-Memory" / "organs" / "nks")
)

from graph_store import Entity, GraphStore
from query_engine import GraphQueryEngine
from smart_test_selector import SmartTestSelector


def create_mock_environment(temp_dir: str):
    """Create a mock B-OS environment for demonstration."""
    # Create directory structure
    tests_dir = Path(temp_dir) / "tests"
    tests_dir.mkdir(parents=True, exist_ok=True)

    organs_dir = Path(temp_dir) / "organs" / "D-Auth" / "organs"
    organs_dir.mkdir(parents=True, exist_ok=True)

    # Create test files
    (tests_dir / "test_auth.py").write_text(
        """
def test_login():
    '''Test user login functionality'''
    pass

def test_logout():
    '''Test user logout functionality'''
    pass

def test_invalid_credentials():
    '''Test login with invalid credentials'''
    pass
"""
    )

    (tests_dir / "test_session.py").write_text(
        """
def test_create_session():
    '''Test session creation'''
    pass

def test_destroy_session():
    '''Test session destruction'''
    pass
"""
    )

    (tests_dir / "test_integration.py").write_text(
        """
def test_full_auth_flow():
    '''Integration test: full authentication flow'''
    pass
"""
    )

    # Create source files
    (organs_dir / "auth.py").write_text(
        """
def login(username, password):
    pass

def logout(session_id):
    pass
"""
    )

    (organs_dir / "session.py").write_text(
        """
def create_session(user_id):
    pass

def destroy_session(session_id):
    pass
"""
    )

    return temp_dir


def demo():
    """Run SmartTestSelector demonstration."""
    print("=" * 70)
    print("SMART TEST SELECTOR DEMONSTRATION")
    print("=" * 70)
    print()

    with tempfile.TemporaryDirectory() as temp_dir:
        # Setup environment
        os.environ["BOS_ROOT"] = temp_dir
        create_mock_environment(temp_dir)

        # Initialize NKS components
        graph_db = Path(temp_dir) / "nks_graph.db"
        history_db = Path(temp_dir) / "test_history.db"

        store = GraphStore(str(graph_db))
        engine = GraphQueryEngine(store)
        selector = SmartTestSelector(
            graph_store=store,
            query_engine=engine,
            test_history_db=str(history_db),
        )

        # Add entities to graph store
        entities = [
            Entity(
                entity_id="func_login",
                name="login",
                properties={"type": "function", "domain": "D-Auth"},
                source_files=["organs/D-Auth/organs/auth.py"],
            ),
            Entity(
                entity_id="func_logout",
                name="logout",
                properties={"type": "function", "domain": "D-Auth"},
                source_files=["organs/D-Auth/organs/auth.py"],
            ),
            Entity(
                entity_id="func_create_session",
                name="create_session",
                properties={"type": "function", "domain": "D-Auth"},
                source_files=["organs/D-Auth/organs/session.py"],
            ),
        ]

        for entity in entities:
            store.add_entity(entity)

        # Register test coverage
        selector.register_test_coverage(
            test_file="tests/test_auth.py",
            test_function="test_login",
            entity_ids=["func_login"],
            coverage_type="direct",
        )

        selector.register_test_coverage(
            test_file="tests/test_session.py",
            test_function="test_create_session",
            entity_ids=["func_create_session"],
            coverage_type="direct",
        )

        # 1. Test Discovery
        print("1. TEST DISCOVERY")
        print("-" * 70)
        all_tests = selector.discover_tests()
        print(f"Discovered {len(all_tests)} tests:")
        for test in all_tests:
            func = f"::{test.test_function}" if test.test_function else ""
            print(f"  - {test.test_file}{func}")
        print()

        # 2. Add some test history
        print("2. TEST HISTORY")
        print("-" * 70)
        test_results = {
            "tests/test_auth.py": {
                "passed": False,
                "duration": 2.5,
                "timestamp": time.time(),
                "changed_files": ["organs/D-Auth/organs/auth.py"],
                "failure_reason": "AssertionError: expected True but got False",
            },
            "tests/test_session.py": {
                "passed": True,
                "duration": 1.8,
                "timestamp": time.time(),
                "changed_files": ["organs/D-Auth/organs/auth.py"],
            },
        }
        selector.update_test_history(test_results)
        print(f"Added {len(test_results)} test results to history")
        print()

        # 3. Direct Impact Selection
        print("3. DIRECT IMPACT SELECTION")
        print("-" * 70)
        changed_files = ["organs/D-Auth/organs/auth.py"]
        report = selector.select_tests(
            changed_files=changed_files,
            strategies=["direct"],
        )
        print(f"Changed files: {changed_files}")
        print(f"Selected {len(report.selected_tests)} tests by direct impact")
        for test in report.selected_tests:
            print(f"  - {test.test_file}: {test.selection_reason}")
        print()

        # 4. History-based Selection
        print("4. HISTORY-BASED SELECTION")
        print("-" * 70)
        report = selector.select_tests(
            changed_files=changed_files,
            strategies=["history"],
        )
        print(f"Selected {len(report.selected_tests)} tests by history")
        for test in report.selected_tests:
            print(f"  - {test.test_file}: {test.selection_reason}")
        print()

        # 5. Combined Selection with Constraints
        print("5. COMBINED SELECTION WITH CONSTRAINTS")
        print("-" * 70)
        report = selector.select_tests(
            changed_files=changed_files,
            strategies=["direct", "history", "time"],
            max_tests=10,
            max_duration=60.0,
            min_coverage=0.5,
        )
        print(f"Changed files: {changed_files}")
        print(f"Total tests in suite: {report.total_tests_in_suite}")
        print(f"Selected: {len(report.selected_tests)} tests ({report.selection_ratio:.1%})")
        print(f"Estimated duration: {report.estimated_duration:.1f}s")
        print(f"Coverage: {report.coverage_percentage:.1%}")
        print()
        print("Selection breakdown:")
        for strategy, count in report.selection_breakdown.items():
            print(f"  - {strategy}: {count}")
        print()
        print("Selected tests:")
        for test in report.selected_tests:
            func = f"::{test.test_function}" if test.test_function else ""
            print(f"  [{test.priority}] {test.test_file}{func}")
            print(f"       Strategy: {test.strategy}, Duration: {test.estimated_duration:.1f}s")
        print()

        # 6. Parallel Execution Planning
        print("6. PARALLEL EXECUTION PLANNING")
        print("-" * 70)
        print(f"Number of parallel groups: {len(report.parallel_groups)}")
        for i, group in enumerate(report.parallel_groups):
            duration = sum(t.estimated_duration for t in group)
            print(f"  Group {i+1}: {len(group)} tests, {duration:.1f}s")
        print()

        # 7. Test Failure Pattern Analysis
        print("7. TEST FAILURE PATTERN ANALYSIS")
        print("-" * 70)
        analysis = selector.analyze_test_failure_patterns("tests/test_auth.py")
        print("Test: tests/test_auth.py")
        print(f"  Total runs: {analysis['total_runs']}")
        print(f"  Failures: {analysis['failures']}")
        print(f"  Failure rate: {analysis['failure_rate']:.1%}")
        print(f"  Is flaky: {'Yes' if analysis['is_flaky'] else 'No'}")
        print()

    print("=" * 70)
    print("DEMONSTRATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    demo()
