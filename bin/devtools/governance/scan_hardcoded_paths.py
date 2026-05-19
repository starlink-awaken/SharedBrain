from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for scan_hardcoded_paths.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================

"""
AST-based hardcoded path scanner for SharedBrain B-OS.

This tool scans Python files for hardcoded paths that violate the soft-coding axiom.
It uses AST analysis to avoid false positives from comments and test data.
"""

import argparse
import ast
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import click


@dataclass
class PathIssue:
    """Represents a hardcoded path issue found in the code."""

    file_path: str
    line_number: int
    column_number: int
    path_string: str
    context: str
    severity: str = "error"  # error, warning, info

    def to_dict(self) -> dict:
        return {
            "file": self.file_path,
            "line": self.line_number,
            "column": self.column_number,
            "path": self.path_string,
            "context": self.context,
            "severity": self.severity,
        }


class HardcodedPathScanner(ast.NodeVisitor):
    """AST visitor that detects hardcoded paths in Python code."""

    # Patterns that indicate a path string
    PATH_PATTERNS = [
        r"^[A-Za-z]:[/\\]",  # Windows absolute path (C:\, D:\)
        r"^/",  # Unix absolute path
        r"^\./",  # Relative path starting with ./
        r"^\.\./",  # Parent directory reference
        r"^\w+[/\\]",  # Relative path without explicit ./
        r"/Volumes/",  # macOS mounted volumes
        r"/home/",  # Linux home directory
        r"/Users/",  # macOS home directory
        r"/tmp/",  # Temporary directory
        r"/var/",  # Variable data
    ]

    # Patterns that should be excluded (false positives)
    EXCLUDE_PATTERNS = [
        r"^https?://",  # URLs
        r"^file://",  # File URLs
        r"^data://",  # Data URLs
        r"^\w+://",  # Any other protocol
        r"^\./__pycache__/",  # Standard __pycache__ reference
        r"^\.git/",  # Standard .git reference
        r"^\.venv/",  # Virtual environment
        r"^venv/",  # Virtual environment
        r"^env/",  # Virtual environment
        r"^\.mypy_cache/",  # Type checker cache
        r"^node_modules/",  # Node.js modules
        r"^dist/",  # Distribution directory
        r"^build/",  # Build directory
    ]

    # File paths to exclude
    EXCLUDE_FILES = {
        "__pycache__",
        "test_",
        "_test",
        "conftest",
        ".pyc",
    }

    def __init__(self, file_path: str, source_code: str):
        self.file_path = file_path
        self.source_code = source_code
        self.lines = source_code.split("\n")
        self.issues: list[PathIssue] = []

    def _is_path_string(self, value: str) -> bool:
        """Check if a string looks like a filesystem path."""
        if not value:
            return False

        # Check exclusion patterns first
        for pattern in self.EXCLUDE_PATTERNS:
            if re.match(pattern, value):
                return False

        # Check if it matches path patterns
        for pattern in self.PATH_PATTERNS:
            if re.match(pattern, value):
                return True

        return False

    def _get_context(self, node: ast.AST) -> str:
        """Get the source code context around the node."""
        line_num = getattr(node, "lineno", 1) - 1

        # Get the full line
        if 0 <= line_num < len(self.lines):
            return self.lines[line_num].strip()
        return ""

    def _check_string_value(self, node: ast.Constant, value: str) -> None:
        """Check if a constant string contains a hardcoded path."""
        if self._is_path_string(value):
            context = self._get_context(node)

            # Determine severity based on path patterns
            severity = "error"
            if any(
                pattern in value for pattern in ["/Volumes/", "/home/", "/Users/", "/tmp/", "/var/"]
            ):
                severity = "error"
            elif value.startswith("./") or value.startswith("../"):
                severity = "warning"
            else:
                severity = "warning"

            issue = PathIssue(
                file_path=self.file_path,
                line_number=getattr(node, "lineno", 0),
                column_number=getattr(node, "col_offset", 0),
                path_string=value,
                context=context,
                severity=severity,
            )
            self.issues.append(issue)

    def visit_Constant(self, node: ast.Constant) -> None:
        """Visit constant nodes (strings, numbers, etc.)."""
        if isinstance(node.value, str):
            self._check_string_value(node, node.value)
        self.generic_visit(node)

    def visit_JoinedStr(self, node: ast.JoinedStr) -> None:
        """Visit f-string nodes to detect paths in format strings."""
        # Extract the concatenated string if it's a simple path
        parts = []
        for value in node.values:
            if isinstance(value, ast.Constant) and isinstance(value.value, str):
                parts.append(value.value)
            elif isinstance(value, ast.FormattedValue):
                # Skip f-strings with expressions, as they might be legitimate path construction
                return

        full_string = "".join(parts)
        if full_string:
            self._check_string_value(node, full_string)

        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        """Visit function calls to check for paths in arguments."""
        # Check for common file operations
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr
        else:
            func_name = None

        if func_name in ["open", "Path", "pathlib.Path", "os.path.join", "join"]:
            # Check string arguments
            for arg in node.args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    self._check_string_value(arg, arg.value)

        self.generic_visit(node)


def should_scan_file(file_path: Path) -> bool:
    """Determine if a file should be scanned."""
    # Check filename patterns
    for exclude in HardcodedPathScanner.EXCLUDE_FILES:
        if exclude in file_path.name:
            return False

    # Only scan Python files
    if file_path.suffix != ".py":
        return False

    return True


def scan_directory(root_dir: Path) -> list[PathIssue]:
    """Scan all Python files in a directory recursively."""
    all_issues: list[PathIssue] = []

    if not root_dir.exists():
        click.echo(f"Error: Directory '{root_dir}' does not exist.", err=True)
        return all_issues

    # Find all Python files
    python_files = list(root_dir.rglob("*.py"))

    for file_path in python_files:
        # Convert to relative path for better readability
        rel_path = file_path.relative_to(root_dir)

        if not should_scan_file(rel_path):
            continue

        try:
            with open(file_path, encoding="utf-8") as f:
                source_code = f.read()

            # Parse the AST
            tree = ast.parse(source_code, filename=str(file_path))

            # Create scanner and visit the tree
            scanner = HardcodedPathScanner(str(rel_path), source_code)
            scanner.visit(tree)

            all_issues.extend(scanner.issues)

        except SyntaxError as e:
            click.echo(f"Warning: Could not parse {rel_path}: {e}", err=True)
        except (AttributeError, ValueError, RuntimeError) as e:
            click.echo(f"Warning: Error scanning {rel_path}: {e}", err=True)

    return all_issues


def print_report(issues: list[PathIssue], format: str = "text") -> None:
    """Print the scan report in the specified format."""
    if not issues:
        click.echo("No hardcoded paths found.")
        return

    if format == "json":
        report = [issue.to_dict() for issue in issues]
        click.echo(json.dumps(report, indent=2))

    elif format == "markdown":
        click.echo("# Hardcoded Path Scan Report\n")
        click.echo(f"Found {len(issues)} issue(s)\n")

        # Group by severity
        by_severity = {}
        for issue in issues:
            if issue.severity not in by_severity:
                by_severity[issue.severity] = []
            by_severity[issue.severity].append(issue)

        for severity in ["error", "warning", "info"]:
            if severity not in by_severity:
                continue

            click.echo(f"## {severity.upper()} ({len(by_severity[severity])})\n")
            for issue in by_severity[severity]:
                click.echo(f"### {issue.file_path}:{issue.line_number}")
                click.echo("```python")
                click.echo(issue.context)
                click.echo("```")
                click.echo(f"**Path**: `{issue.path_string}`\n")

    else:  # text format
        error_count = sum(1 for i in issues if i.severity == "error")
        warning_count = sum(1 for i in issues if i.severity == "warning")
        info_count = sum(1 for i in issues if i.severity == "info")

        click.echo(
            f"Found {len(issues)} issue(s): {error_count} errors, {warning_count} warnings, {info_count} info\n"
        )

        for issue in issues:
            severity_symbol = {
                "error": "❌",
                "warning": "⚠️ ",
                "info": "ℹ️ ",
            }[issue.severity]

            click.echo(
                f"{severity_symbol} {issue.file_path}:{issue.line_number}:{issue.column_number}"
            )
            click.echo(f"   {issue.context}")
            click.echo(f"   Path: {issue.path_string}")
            click.echo()


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Scan Python code for hardcoded paths")
    parser.add_argument("directory", type=Path, help="Directory to scan")
    parser.add_argument(
        "--format",
        choices=["text", "json", "markdown"],
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument("--output", type=Path, help="Write report to file instead of stdout")
    parser.add_argument(
        "--fail-on-issues", action="store_true", help="Exit with error code if issues are found"
    )
    parser.add_argument(
        "--min-severity",
        choices=["error", "warning", "info"],
        default="info",
        help="Minimum severity level to report (default: info)",
    )

    args = parser.parse_args()

    # Scan the directory
    issues = scan_directory(args.directory)

    # Filter by minimum severity
    severity_order = {"error": 0, "warning": 1, "info": 2}
    min_level = severity_order[args.min_severity]
    filtered_issues = [i for i in issues if severity_order[i.severity] <= min_level]

    # Generate report
    print_report.__wrapped__ if hasattr(print_report, "__wrapped__") else print_report

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            original_stdout = sys.stdout
            sys.stdout = f
            try:
                print_report(filtered_issues, args.format)
            finally:
                sys.stdout = original_stdout
        click.echo(f"Report written to {args.output}")
    else:
        print_report(filtered_issues, args.format)

    # Exit with appropriate code
    if args.fail_on_issues and filtered_issues:
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
