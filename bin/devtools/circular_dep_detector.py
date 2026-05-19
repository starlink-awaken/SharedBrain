from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Summary: Detect circular dependencies in the SharedBrain Python import graph
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Circular Dep Detector ≡ Module
# 内涵 ≝ {Circular, Dep, Detector}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CircularDepDetector)}
# 功能 ⊢ {Circular_Dep, Dep_Detector, Detector_Init}
# =============================================================================



"""
Circular Dependency Detector for SharedBrain B-OS.

Detects circular dependencies in the Python import graph using AST analysis
and reports dependency cycles, hotspots, and reverse imports.
"""

import argparse
import ast
import json
import sys
from collections import defaultdict
from pathlib import Path


class ImportVisitor(ast.NodeVisitor):
    """AST visitor to extract all imports from a Python file."""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.imports: set[str] = set()

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self.imports.add(alias.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module:
            self.imports.add(node.module)
        self.generic_visit(node)


class DependencyGraph:
    """Builds and analyzes dependency graph."""

    def __init__(self, root_path: Path):
        self.root_path = root_path
        self.dependencies: dict[str, set[str]] = defaultdict(set)
        self.module_to_file: dict[str, Path] = {}
        self.known_modules: set[str] = set()

    def build_graph(self) -> None:
        """Build dependency graph from all Python files."""
        python_files = [
            file_path for file_path in self.root_path.rglob("*.py") if ".runtime" not in file_path.parts
        ]

        self.module_to_file = {
            self._module_name_for_file(file_path): file_path for file_path in python_files
        }
        self.known_modules = set(self.module_to_file)

        for file_path in python_files:
            try:
                self._process_file(file_path)
            except SyntaxError as exc:
                print(f"Warning: Syntax error in {file_path}: {exc}", file=sys.stderr)
            except (OSError, UnicodeError, ValueError) as exc:
                print(f"Warning: Error processing {file_path}: {exc}", file=sys.stderr)

    def _process_file(self, file_path: Path) -> None:
        """Process a single Python file and extract imports."""
        module_name = self._module_name_for_file(file_path)

        with file_path.open(encoding="utf-8") as handle:
            try:
                tree = ast.parse(handle.read(), filename=str(file_path))
            except SyntaxError:
                return

        visitor = ImportVisitor(file_path)
        visitor.visit(tree)

        for imported_module in visitor.imports:
            if self._is_project_import(imported_module):
                self.dependencies[module_name].add(imported_module)

    def _module_name_for_file(self, file_path: Path) -> str:
        """Convert a file path under root_path into a Python module name."""
        rel_path = file_path.relative_to(self.root_path)
        parts = list(rel_path.parts[:-1])
        if rel_path.stem != "__init__":
            parts.append(rel_path.stem)
        return ".".join(parts)

    def _is_project_import(self, import_name: str) -> bool:
        """Check if import is within the project."""
        if import_name in self.known_modules:
            return True
        return any(module.startswith(f"{import_name}.") for module in self.known_modules)

    def find_cycles(self) -> list[list[str]]:
        """Find circular dependencies using DFS cycle detection."""
        cycles: list[list[str]] = []
        visited: set[str] = set()
        rec_stack: set[str] = set()
        path: list[str] = []

        def dfs(node: str) -> bool:
            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            for neighbor in self.dependencies.get(node, set()):
                if neighbor not in visited:
                    if dfs(neighbor):
                        return True
                elif neighbor in rec_stack:
                    cycle_start = path.index(neighbor)
                    cycles.append(path[cycle_start:] + [neighbor])
                    return True

            path.pop()
            rec_stack.remove(node)
            return False

        for node in list(self.dependencies):
            if node not in visited:
                dfs(node)

        return cycles

    def get_complexity_hotspots(self) -> list[tuple[str, int]]:
        """Identify complexity hotspots by coupling density."""
        complexity_scores: list[tuple[str, int]] = []

        for module, deps in self.dependencies.items():
            dependents = sum(1 for other_deps in self.dependencies.values() if module in other_deps)
            complexity_scores.append((module, len(deps) + dependents))

        complexity_scores.sort(key=lambda item: item[1], reverse=True)
        return complexity_scores[:10]


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect circular dependencies in SharedBrain B-OS")
    parser.add_argument(
        "--path",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="Root path of the project",
    )
    parser.add_argument(
        "--output",
        type=str,
        choices=["text", "json"],
        default="text",
        help="Output format",
    )
    args = parser.parse_args()

    print("Building dependency graph...")
    graph = DependencyGraph(args.path)
    graph.build_graph()

    print(f"\nAnalyzing {len(graph.dependencies)} modules...")
    cycles = graph.find_cycles()

    if args.output == "text":
        print("\n" + "=" * 80)
        print("CIRCULAR DEPENDENCY ANALYSIS REPORT")
        print("=" * 80)

        if cycles:
            print(f"\n🔄 Found {len(cycles)} circular dependencies:\n")
            for index, cycle in enumerate(cycles, 1):
                print(f"{index}. {' -> '.join(cycle)}")
        else:
            print("\n✅ No circular dependencies detected!")

        print("\n" + "=" * 80)
        print("TOP 10 COMPLEXITY HOTSPOTS")
        print("=" * 80)

        for index, (module, score) in enumerate(graph.get_complexity_hotspots(), 1):
            print(f"{index}. {module} (coupling score: {score})")

        print("\n" + "=" * 80)
        print("CROSS-DOMAIN IMPORT VIOLATIONS")
        print("=" * 80)

        violations = [
            (module, dependency)
            for module, dependencies in graph.dependencies.items()
            for dependency in dependencies
            if module.startswith("nucleus") and dependency.startswith("organs")
        ]

        if violations:
            print(f"\n⚠️  Found {len(violations)} reverse dependencies:\n")
            for index, (module, dependency) in enumerate(violations[:10], 1):
                print(f"{index}. {module} -> {dependency}")
            if len(violations) > 10:
                print(f"\n... and {len(violations) - 10} more")
        else:
            print("\n✅ No reverse dependencies detected!")
    else:
        report = {
            "circular_dependencies": cycles,
            "complexity_hotspots": [
                {"module": module, "score": score}
                for module, score in graph.get_complexity_hotspots()
            ],
            "cross_domain_violations": [
                {"from": module, "to": dependency}
                for module, dependencies in graph.dependencies.items()
                for dependency in dependencies
                if module.startswith("nucleus") and dependency.startswith("organs")
            ],
        }
        print(json.dumps(report, indent=2))

    return 0 if not cycles else 1


if __name__ == "__main__":
    sys.exit(main())
