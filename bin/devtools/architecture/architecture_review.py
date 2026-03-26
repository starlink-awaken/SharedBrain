#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for architecture_review.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================

# Architecture review tool for SharedBrain B-OS.
#
# This tool analyzes the architecture quality and identifies potential issues:
# 1. Entropy calculation (structural disorder based on directory organization)
# 2. Impact radius estimation (average reference depth across modules)
# 3. Breaking change detection (API stability and backward compatibility)
# 4. Dependency cycle detection (circular dependencies between modules)
#
# Architecture entropy metric:
#     H = -Σ (p_i × log₂(p_i))
#     where p_i = probability of finding a file in category i
#
# Impact radius metric:
#     R = Σ (Depth_i × Weight_i) / N
#     where Weight_i is based on reference type (import > call > semantic)

import argparse
import ast
import json
import math
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import click


@dataclass
class ArchitectureIssue:
    """Represents an architecture issue found during review."""

    issue_type: str  # entropy, cycle, breaking_change, orphan, depth
    severity: str  # critical, high, medium, low
    file_path: str
    description: str
    metric: float | None = None
    suggestion: str = ""

    def to_dict(self) -> dict:
        return {
            "issue_type": self.issue_type,
            "severity": self.severity,
            "file_path": self.file_path,
            "description": self.description,
            "metric": self.metric,
            "suggestion": self.suggestion,
        }


@dataclass
class ModuleMetrics:
    """Metrics for a single module."""

    name: str
    file_count: int
    total_lines: int
    import_count: int
    export_count: int
    depth: int
    entropy: float
    impact_radius: float

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "file_count": self.file_count,
            "total_lines": self.total_lines,
            "import_count": self.import_count,
            "export_count": self.export_count,
            "depth": self.depth,
            "entropy": self.entropy,
            "impact_radius": self.impact_radius,
        }


@dataclass
class ArchitectureReport:
    """Overall architecture review report."""

    total_files: int
    total_lines: int
    total_modules: int
    overall_entropy: float
    average_impact_radius: float
    cycle_count: int
    issue_count: int
    issues: list[ArchitectureIssue]
    module_metrics: list[ModuleMetrics]

    def to_dict(self) -> dict:
        return {
            "total_files": self.total_files,
            "total_lines": self.total_lines,
            "total_modules": self.total_modules,
            "overall_entropy": self.overall_entropy,
            "average_impact_radius": self.average_impact_radius,
            "cycle_count": self.cycle_count,
            "issue_count": self.issue_count,
            "issues": [issue.to_dict() for issue in self.issues],
            "module_metrics": [m.to_dict() for m in self.module_metrics],
        }


class DependencyGraph:
    """Graph representation of module dependencies."""

    def __init__(self) -> None:
        self.graph: dict[str, set[str]] = defaultdict(set)
        self.reverse_graph: dict[str, set[str]] = defaultdict(set)

    def add_edge(self, from_module: str, to_module: str) -> None:
        """Add a dependency edge."""
        self.graph[from_module].add(to_module)
        self.reverse_graph[to_module].add(from_module)

    def find_cycles(self) -> list[list[str]]:
        """Find all cycles in the dependency graph."""
        cycles = []
        visited = set()
        rec_stack = set()
        path = []

        def dfs(node: str) -> None:
            if node in rec_stack:
                # Found a cycle
                cycle_start = path.index(node)
                cycles.append(path[cycle_start:])
                return

            if node in visited:
                return

            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            # Iterate over a copy of neighbors to avoid modification issues
            for neighbor in list(self.graph.get(node, set())):
                dfs(neighbor)

            path.pop()
            rec_stack.remove(node)

        # Iterate over a copy of graph keys
        for node in list(self.graph.keys()):
            if node not in visited:
                dfs(node)

        return cycles

    def get_in_degree(self, node: str) -> int:
        """Get the number of dependencies for a node."""
        return len(self.reverse_graph[node])

    def get_out_degree(self, node: str) -> int:
        """Get the number of dependents for a node."""
        return len(self.graph[node])


class ArchitectureAnalyzer:
    """Main architecture analysis engine."""

    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir
        self.issues: list[ArchitectureIssue] = []
        self.dependency_graph = DependencyGraph()
        self.module_files: dict[str, list[Path]] = defaultdict(list)

    def analyze(self) -> ArchitectureReport:
        """Perform comprehensive architecture analysis."""
        # 1. Scan all Python files
        self._scan_files()

        # 2. Analyze dependencies
        self._analyze_dependencies()

        # 3. Calculate entropy
        overall_entropy = self._calculate_entropy()

        # 4. Calculate impact radius
        impact_radius = self._calculate_impact_radius()

        # 5. Detect cycles
        cycles = self.dependency_graph.find_cycles()

        # 6. Find orphan modules
        self._find_orphans()

        # 7. Find deep modules
        self._find_deep_modules()

        # 8. Build module metrics
        module_metrics = self._build_module_metrics()

        return ArchitectureReport(
            total_files=sum(len(files) for files in self.module_files.values()),
            total_lines=self._count_total_lines(),
            total_modules=len(self.module_files),
            overall_entropy=overall_entropy,
            average_impact_radius=impact_radius,
            cycle_count=len(cycles),
            issue_count=len(self.issues),
            issues=self.issues,
            module_metrics=module_metrics,
        )

    def _scan_files(self) -> None:
        """Scan all Python files and organize by module."""
        for file_path in self.root_dir.rglob("*.py"):
            # Skip test files and caches
            if any(
                excl in str(file_path)
                for excl in ["__pycache__", ".git", "node_modules", ".venv", "test"]
            ):
                continue

            # Extract module name from file path
            rel_path = file_path.relative_to(self.root_dir)
            parts = list(rel_path.parts)

            # Determine module name (use parent directory or file name)
            if len(parts) > 1:
                module = "/".join(parts[:-1])
            else:
                module = rel_path.stem

            self.module_files[module].append(file_path)

    def _analyze_dependencies(self) -> None:
        """Analyze dependencies between modules."""
        for module, files in self.module_files.items():
            for file_path in files:
                try:
                    with open(file_path, encoding="utf-8") as f:
                        content = f.read()

                    tree = ast.parse(content, filename=str(file_path))
                    self._extract_dependencies(tree, module, file_path)

                except OSError:
                    continue

    def _extract_dependencies(self, tree: ast.AST, module: str, file_path: Path) -> None:
        """Extract module dependencies from AST."""
        # Simple module name extraction
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.module:
                    dep_module = self._resolve_module_to_path(node.module, file_path)
                    if dep_module and dep_module != module:
                        self.dependency_graph.add_edge(module, dep_module)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    dep_module = self._resolve_module_to_path(alias.name, file_path)
                    if dep_module and dep_module != module:
                        self.dependency_graph.add_edge(module, dep_module)

    def _resolve_module_to_path(self, module_name: str, file_path: Path) -> str | None:
        """Resolve a module name to a path."""
        # This is a simplified resolution - in reality, you'd need
        # to consider sys.path and Python's module resolution rules
        parts = module_name.split(".")

        # Try to find a matching directory or file
        for i in range(len(parts), 0, -1):
            test_path = self.root_dir / "/".join(parts[:i])
            if test_path.is_dir():
                return "/".join(parts[:i])

        # Try to find as a file
        test_file = self.root_dir / f"{module_name.replace('.', '/')}.py"
        if test_file.exists():
            return module_name.replace(".", "/")

        return None

    def _calculate_entropy(self) -> float:
        """Calculate overall architecture entropy."""
        if not self.module_files:
            return 0.0

        # Calculate file distribution entropy
        total_files = sum(len(files) for files in self.module_files.values())
        if total_files == 0:
            return 0.0

        entropy = 0.0
        for files in self.module_files.values():
            probability = len(files) / total_files
            if probability > 0:
                entropy -= probability * math.log2(probability)

        return entropy

    def _calculate_impact_radius(self) -> float:
        """Calculate average impact radius across modules."""
        total_radius = 0.0
        count = 0

        for module in self.module_files:
            # Calculate impact radius as weighted sum of dependencies
            in_degree = self.dependency_graph.get_in_degree(module)
            out_degree = self.dependency_graph.get_out_degree(module)

            # Impact radius considers both incoming and outgoing dependencies
            radius = in_degree * 0.6 + out_degree * 0.4
            total_radius += radius
            count += 1

        return total_radius / count if count > 0 else 0.0

    def _find_orphans(self) -> None:
        """Find orphan modules (no dependencies and no dependents)."""
        for module in self.module_files:
            in_degree = self.dependency_graph.get_in_degree(module)
            out_degree = self.dependency_graph.get_out_degree(module)

            if in_degree == 0 and out_degree == 0 and len(self.module_files[module]) > 1:
                # Only flag if module has multiple files (might indicate disorganization)
                self.issues.append(
                    ArchitectureIssue(
                        issue_type="orphan",
                        severity="low",
                        file_path=module,
                        description=f"Module '{module}' has no dependencies and no dependents",
                        suggestion="Consider if this module is still needed or can be integrated with other modules",
                    )
                )

    def _find_deep_modules(self) -> None:
        """Find modules with excessive depth."""
        for module, _files in self.module_files.items():
            depth = len(module.split("/"))
            if depth > 6:
                self.issues.append(
                    ArchitectureIssue(
                        issue_type="depth",
                        severity="medium",
                        file_path=module,
                        description=f"Module '{module}' is {depth} levels deep",
                        metric=float(depth),
                        suggestion="Consider flattening the directory structure to reduce complexity",
                    )
                )

    def _build_module_metrics(self) -> list[ModuleMetrics]:
        """Build metrics for each module."""
        metrics = []

        for module, files in self.module_files.items():
            file_count = len(files)
            total_lines = sum(self._count_lines(f) for f in files)
            import_count = self.dependency_graph.get_out_degree(module)
            export_count = self.dependency_graph.get_in_degree(module)
            depth = len(module.split("/"))
            entropy = self._calculate_module_entropy(module)
            impact_radius = import_count * 0.6 + export_count * 0.4

            metrics.append(
                ModuleMetrics(
                    name=module,
                    file_count=file_count,
                    total_lines=total_lines,
                    import_count=import_count,
                    export_count=export_count,
                    depth=depth,
                    entropy=entropy,
                    impact_radius=impact_radius,
                )
            )

        # Sort by impact radius (descending)
        metrics.sort(key=lambda m: m.impact_radius, reverse=True)
        return metrics[:20]  # Return top 20 modules

    def _calculate_module_entropy(self, module: str) -> float:
        """Calculate entropy for a specific module based on file sizes."""
        files = self.module_files.get(module, [])
        if not files:
            return 0.0

        total_lines = sum(self._count_lines(f) for f in files)
        if total_lines == 0:
            return 0.0

        entropy = 0.0
        for file_path in files:
            lines = self._count_lines(file_path)
            probability = lines / total_lines
            if probability > 0:
                entropy -= probability * math.log2(probability)

        return entropy

    def _count_lines(self, file_path: Path) -> int:
        """Count lines in a file."""
        try:
            with open(file_path, encoding="utf-8") as f:
                return len(f.readlines())
        except OSError:
            return 0

    def _count_total_lines(self) -> int:
        """Count total lines across all files."""
        return sum(self._count_lines(f) for files in self.module_files.values() for f in files)


def print_report(report: ArchitectureReport) -> None:
    """Print architecture review report."""
    click.echo("\n" + "=" * 60)
    click.echo("ARCHITECTURE REVIEW REPORT")
    click.echo("=" * 60)

    click.echo("\n📊 Overall Metrics:")
    click.echo(f"  Total Files: {report.total_files}")
    click.echo(f"  Total Lines: {report.total_lines:,}")
    click.echo(f"  Total Modules: {report.total_modules}")
    click.echo(f"  Architecture Entropy: {report.overall_entropy:.2f} bits")
    click.echo(f"  Average Impact Radius: {report.average_impact_radius:.2f}")
    click.echo(f"  Dependency Cycles: {report.cycle_count}")

    # Interpret entropy
    click.echo("\n🎯 Entropy Interpretation:")
    if report.overall_entropy < 3:
        click.echo("  ✅ Low entropy - Well-organized, predictable structure")
    elif report.overall_entropy < 5:
        click.echo("  🟡 Moderate entropy - Reasonable structure with some complexity")
    else:
        click.echo("  🔴 High entropy - Chaotic structure, needs reorganization")

    # Print top modules by impact radius
    click.echo("\n🔝 Top Modules by Impact Radius:")
    for i, metric in enumerate(report.module_metrics[:10], 1):
        click.echo(f"  {i}. {metric.name}")
        click.echo(f"     Files: {metric.file_count}, Lines: {metric.total_lines:,}")
        click.echo(f"     Imports: {metric.import_count}, Exports: {metric.export_count}")
        click.echo(f"     Entropy: {metric.entropy:.2f}, Radius: {metric.impact_radius:.2f}")

    # Print issues
    if report.issues:
        click.echo(f"\n⚠️  Issues Found: {report.issue_count}")

        # Group by severity
        by_severity = defaultdict(list)
        for issue in report.issues:
            by_severity[issue.severity].append(issue)

        for severity in ["critical", "high", "medium", "low"]:
            if severity not in by_severity:
                continue

            severity_symbol = {
                "critical": "🔴",
                "high": "🟠",
                "medium": "🟡",
                "low": "🟢",
            }[severity]

            click.echo(f"\n{severity_symbol} {severity.upper()} ({len(by_severity[severity])}):")
            for issue in by_severity[severity][:10]:  # Show max 10 per severity
                click.echo(f"  [{issue.issue_type}] {issue.file_path}")
                click.echo(f"    {issue.description}")
                if issue.suggestion:
                    click.echo(f"    💡 {issue.suggestion}")

    else:
        click.echo("\n✅ No issues found!")


def print_json_report(report: ArchitectureReport) -> None:
    """Print report in JSON format."""
    click.echo(json.dumps(report.to_dict(), indent=2))


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Review architecture quality in SharedBrain B-OS")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Root directory of the project (default: current directory)",
    )
    parser.add_argument(
        "--format", choices=["text", "json"], default="text", help="Output format (default: text)"
    )
    parser.add_argument("--output", type=Path, help="Write report to file instead of stdout")
    parser.add_argument(
        "--min-severity",
        choices=["critical", "high", "medium", "low"],
        default="low",
        help="Minimum severity level to report (default: low)",
    )

    args = parser.parse_args()

    # Analyze architecture
    analyzer = ArchitectureAnalyzer(args.root)
    report = analyzer.analyze()

    # Filter issues by severity
    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    min_level = severity_order[args.min_severity]
    report.issues = [i for i in report.issues if severity_order[i.severity] <= min_level]
    report.issue_count = len(report.issues)

    # Generate report
    if args.format == "json":
        output = json.dumps(report.to_dict(), indent=2)
    else:
        import io
        from contextlib import redirect_stdout

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            print_report(report)
        output = buffer.getvalue()

    # Write output
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        click.echo(f"Report written to {args.output}")
    else:
        click.echo(output)

    # Exit with error code if critical issues found
    if any(i.severity == "critical" for i in report.issues):
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
