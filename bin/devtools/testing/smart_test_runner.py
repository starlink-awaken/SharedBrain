from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Smart test runner using NKS SmartTestSelector"
Summary: "CLI tool for intelligent test selection"
Tags:
- testing
- nks
- devtools
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Smart Test Runner ≡ Test
# 内涵 ≝ {Smart, Test, Runner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, SmartTestRunner)}
# 功能 ⊢ {Smart_Test, Test_Runner, Runner_Init}
# =============================================================================


"""
Smart Test Runner - CLI tool for intelligent test selection

Usage:
    python -m bin.devtools.smart_test_runner select --files auth.py,session.py
    python -m bin.devtools.smart_test_runner select --files auth.py --max-tests 20
    python -m bin.devtools.smart_test_runner history --results test_results.json
    python -m bin.devtools.smart_test_runner discover

This tool uses the NKS SmartTestSelector to intelligently select tests
based on code changes, avoiding the need to run the entire test suite.
"""

if __name__ == "__main__" and __package__ is None:
    import importlib.util as _importlib_util
    from pathlib import Path as _Path

    _bootstrap_path = _Path(__file__).resolve().parents[1] / "bootstrap.py"
    _bootstrap_spec = _importlib_util.spec_from_file_location(
        "bin_devtools_bootstrap",
        _bootstrap_path,
    )
    assert _bootstrap_spec is not None and _bootstrap_spec.loader is not None
    _bootstrap_module = _importlib_util.module_from_spec(_bootstrap_spec)
    _bootstrap_spec.loader.exec_module(_bootstrap_module)
    _bootstrap_module.ensure_project_root_on_sys_path()

import argparse
import json
import os
import sys
from pathlib import Path

import click

# [PB-5] Canonical imports — no more sys.path hacks.
from organs.D_Memory.organs.nks.graph_store import GraphStore
from organs.D_Memory.organs.nks.query_engine import GraphQueryEngine
from organs.D_Memory.organs.nks.smart_test_selector import SmartTestSelector


def get_default_paths():
    """Get default paths for B-OS system."""
    root_path = Path(os.environ.get("BOS_ROOT", "."))
    return {
        "graph_db": root_path / "organs" / "D-Memory" / "data" / "nks_graph.db",
        "history_db": root_path / "organs" / "D-Memory" / "data" / "test_history.db",
    }


def cmd_select(args):
    """Select tests for given changed files."""
    paths = get_default_paths()

    # Initialize components
    store = GraphStore(str(paths["graph_db"]))
    engine = GraphQueryEngine(store)
    selector = SmartTestSelector(
        graph_store=store,
        query_engine=engine,
        test_history_db=str(paths["history_db"]),
    )

    # Parse changed files
    changed_files = [f.strip() for f in args.files.split(",") if f.strip()]

    # Parse strategies
    strategies = None
    if args.strategies:
        strategies = [s.strip() for s in args.strategies.split(",") if s.strip()]

    # Select tests
    report = selector.select_tests(
        changed_files=changed_files,
        strategies=strategies,
        max_tests=args.max_tests,
        max_duration=args.max_duration,
        min_coverage=args.min_coverage,
    )

    # Output results
    if args.json:
        click.echo(json.dumps(report.to_dict(), indent=2))
    else:
        click.echo(report.get_summary())
        click.echo()
        click.echo("Selected Tests (top 10):")
        for test in report.selected_tests[:10]:
            func = f"::{test.test_function}" if test.test_function else ""
            click.echo(f"  [{test.priority}] {test.test_file}{func}")
            click.echo(f"      Reason: {test.selection_reason}")
            click.echo(
                f"      Duration: {test.estimated_duration:.1f}s, Coverage: {test.coverage_score:.1%}"
            )

        if len(report.selected_tests) > 10:
            click.echo(f"  ... and {len(report.selected_tests) - 10} more")

    return 0


def cmd_history(args):
    """Update test history with results."""
    paths = get_default_paths()

    selector = SmartTestSelector(
        graph_store=GraphStore(str(paths["graph_db"])),
        query_engine=GraphQueryEngine(GraphStore(str(paths["graph_db"]))),
        test_history_db=str(paths["history_db"]),
    )

    # Load test results from JSON file
    with open(args.results_file) as f:
        test_results = json.load(f)

    success = selector.update_test_history(test_results)

    if success:
        click.echo(f"✅ Updated history with {len(test_results)} test results")
        return 0
    else:
        click.echo("❌ Failed to update history")
        return 1


def cmd_discover(args):
    """Discover all tests in the codebase."""
    paths = get_default_paths()

    selector = SmartTestSelector(
        graph_store=GraphStore(str(paths["graph_db"])),
        query_engine=GraphQueryEngine(GraphStore(str(paths["graph_db"]))),
        test_history_db=str(paths["history_db"]),
    )

    tests = selector.discover_tests(
        test_directory=args.directory,
        pattern=args.pattern,
    )

    if args.json:
        result = {
            "test_count": len(tests),
            "tests": [
                {
                    "file": t.test_file,
                    "function": t.test_function,
                    "class": t.test_class,
                    "duration": t.estimated_duration,
                }
                for t in tests
            ],
        }
        click.echo(json.dumps(result, indent=2))
    else:
        click.echo(f"Discovered {len(tests)} tests:")
        for test in tests[:20]:
            func = f"::{test.test_function}" if test.test_function else ""
            cls = f" (in {test.test_class})" if test.test_class else ""
            click.echo(f"  {test.test_file}{func}{cls}")

        if len(tests) > 20:
            click.echo(f"  ... and {len(tests) - 20} more")

    return 0


def cmd_analyze(args):
    """Analyze failure patterns for a test."""
    paths = get_default_paths()

    selector = SmartTestSelector(
        graph_store=GraphStore(str(paths["graph_db"])),
        query_engine=GraphQueryEngine(GraphStore(str(paths["graph_db"]))),
        test_history_db=str(paths["history_db"]),
    )

    analysis = selector.analyze_test_failure_patterns(args.test_file)

    if "error" in analysis:
        click.echo(f"❌ {analysis['error']}")
        return 1

    click.echo(f"Failure Analysis for {args.test_file}:")
    click.echo(f"  Total Runs: {analysis['total_runs']}")
    click.echo(f"  Failures: {analysis['failures']}")
    click.echo(f"  Failure Rate: {analysis['failure_rate']:.1%}")
    click.echo(f"  Average Duration: {analysis['avg_duration']:.2f}s")
    click.echo(f"  Is Flaky: {'Yes' if analysis['is_flaky'] else 'No'}")

    if analysis["common_failure_files"]:
        click.echo("  Common Files in Failures:")
        for file, count in analysis["common_failure_files"][:5]:
            click.echo(f"    - {file}: {count} times")

    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Smart Test Runner - Intelligent test selection for B-OS",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Select tests for changed files
  python -m bin.devtools.smart_test_runner select --files auth.py,session.py

  # Select with specific strategies
  python -m bin.devtools.smart_test_runner select --files auth.py --strategies direct,history

  # Limit number of tests and duration
  python -m bin.devtools.smart_test_runner select --files auth.py --max-tests 20 --max-duration 300

  # Output as JSON for CI integration
  python -m bin.devtools.smart_test_runner select --files auth.py --json

  # Discover all tests
  python -m bin.devtools.smart_test_runner discover

  # Update test history
  python -m bin.devtools.smart_test_runner history --results results.json

  # Analyze test failure patterns
  python -m bin.devtools.smart_test_runner analyze --test-file test_auth.py
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # select command
    select_parser = subparsers.add_parser("select", help="Select tests for code changes")
    select_parser.add_argument(
        "--files", required=True, help="Comma-separated list of changed files"
    )
    select_parser.add_argument(
        "--strategies",
        help="Comma-separated list of strategies: direct,transitive,history,risk,time",
    )
    select_parser.add_argument("--max-tests", type=int, help="Maximum number of tests to select")
    select_parser.add_argument(
        "--max-duration", type=float, help="Maximum total test duration in seconds"
    )
    select_parser.add_argument(
        "--min-coverage",
        type=float,
        default=0.8,
        help="Minimum coverage target (default: 0.8)",
    )
    select_parser.add_argument("--json", action="store_true", help="Output as JSON")

    # history command
    history_parser = subparsers.add_parser("history", help="Update test history")
    history_parser.add_argument("--results-file", required=True, help="JSON file with test results")

    # discover command
    discover_parser = subparsers.add_parser("discover", help="Discover all tests")
    discover_parser.add_argument(
        "--directory", default="tests", help="Test directory (default: tests)"
    )
    discover_parser.add_argument(
        "--pattern", default="test_*.py", help="Test file pattern (default: test_*.py)"
    )
    discover_parser.add_argument("--json", action="store_true", help="Output as JSON")

    # analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Analyze test failure patterns")
    analyze_parser.add_argument("--test-file", required=True, help="Test file to analyze")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    commands = {
        "select": cmd_select,
        "history": cmd_history,
        "discover": cmd_discover,
        "analyze": cmd_analyze,
    }

    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
