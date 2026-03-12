#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Entropy scanner - modification requires architecture review"
Summary: Scanner for architecture entropy and structural issues
Tags:
- governance
- scanner
- entropy
- architecture
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Entropy Scanner ≡ Scanner
# 内涵 ≝ {Entropy, Scanner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, EntropyScanner)}
# 功能 ⊢ {Entropy_Scanner, Init_Entropy, Validate_Scanner}
# =============================================================================


from __future__ import annotations

import ast
import math
import uuid
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import ScanContext

from . import BaseScanner, Issue


class DependencyGraph:
    """Graph representation of module dependencies."""

    def __init__(self):
        self.graph: dict[str, set[str]] = defaultdict(set)
        self.reverse_graph: dict[str, set[str]] = defaultdict(set)

    def add_edge(self, from_module: str, to_module: str):
        """Add a dependency edge."""
        self.graph[from_module].add(to_module)
        self.reverse_graph[to_module].add(from_module)

    def find_cycles(self) -> list[list[str]]:
        """Find all cycles in the dependency graph."""
        cycles = []
        visited = set()
        rec_stack = set()
        path = []

        def dfs(node: str):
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


class EntropyScanner(BaseScanner):
    """Scanner for architecture entropy and structural issues."""

    def __init__(self):
        super().__init__(name="entropy_scanner")
        self.issues: list[
            tuple[str, str, str, float | None]
        ] = []  # (issue_type, severity, description, metric)
        self.dependency_graph = DependencyGraph()
        self.module_files: dict[str, list[Path]] = defaultdict(list)

    def _do_scan(self, context: ScanContext) -> list[Issue]:
        """Scan for entropy and architecture issues."""
        issues = []

        # Determine root directory
        root = Path.cwd()

        # 1. Scan all Python files
        self._scan_files(root, context)

        # 2. Analyze dependencies
        self._analyze_dependencies()

        # 3. Calculate entropy and check for high entropy
        entropy_issues = self._check_entropy()
        issues.extend(entropy_issues)

        # 4. Detect dependency cycles
        cycle_issues = self._check_cycles()
        issues.extend(cycle_issues)

        # 5. Find orphan modules
        orphan_issues = self._find_orphans()
        issues.extend(orphan_issues)

        # 6. Find deep modules
        depth_issues = self._find_deep_modules()
        issues.extend(depth_issues)

        return issues

    def _scan_files(self, root: Path, context: ScanContext):
        """Scan all Python files and organize by module."""
        for file_path in root.rglob("*.py"):
            # Skip test files and caches
            if any(
                excl in str(file_path)
                for excl in ["__pycache__", ".git", "node_modules", ".venv", "test", "tests"]
            ):
                continue

            # If changed_files is specified, only scan those
            if context.changed_files:
                if str(file_path.relative_to(root)) not in context.changed_files:
                    continue

            # Extract module name from file path
            rel_path = file_path.relative_to(root)
            parts = list(rel_path.parts)

            # Determine module name (use parent directory or file name)
            if len(parts) > 1:
                module = "/".join(parts[:-1])
            else:
                module = rel_path.stem

            self.module_files[module].append(file_path)

    def _analyze_dependencies(self):
        """Analyze dependencies between modules."""
        for module, files in self.module_files.items():
            for file_path in files:
                try:
                    with open(file_path, encoding="utf-8") as f:
                        content = f.read()

                    tree = ast.parse(content, filename=str(file_path))
                    self._extract_dependencies(tree, module, file_path)

                except Exception:  # noqa: BLE001
                    continue

    def _extract_dependencies(self, tree: ast.AST, module: str, file_path: Path):
        """Extract module dependencies from AST."""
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
        parts = module_name.split(".")

        # Try to find a matching directory
        root = Path.cwd()
        for i in range(len(parts), 0, -1):
            test_path = root / "/".join(parts[:i])
            if test_path.is_dir():
                return "/".join(parts[:i])

        # Try to find as a file
        test_file = root / f"{module_name.replace('.', '/')}.py"
        if test_file.exists():
            return module_name.replace(".", "/")

        return None

    def _check_entropy(self) -> list[Issue]:
        """Check for high entropy in file distribution."""
        issues = []

        if not self.module_files:
            return issues

        # Calculate file distribution entropy
        total_files = sum(len(files) for files in self.module_files.values())
        if total_files == 0:
            return issues

        entropy = 0.0
        for files in self.module_files.values():
            probability = len(files) / total_files
            if probability > 0:
                entropy -= probability * math.log2(probability)

        # Check if entropy is too high (threshold: 4.0 bits)
        if entropy > 4.0:
            issues.append(
                Issue(
                    id=str(uuid.uuid4()),
                    scanner="",
                    type="entropy",
                    severity="medium",
                    file_path=".",
                    line_number=0,
                    description=f"High architecture entropy: {entropy:.2f} bits",
                    suggestion="Consider refactoring to reduce module coupling and improve organization",
                    context={"entropy": entropy, "threshold": 4.0},
                )
            )

        return issues

    def _check_cycles(self) -> list[Issue]:
        """Check for dependency cycles."""
        issues = []

        cycles = self.dependency_graph.find_cycles()
        for cycle in cycles:
            cycle_str = " -> ".join(cycle + [cycle[0]])
            issues.append(
                Issue(
                    id=str(uuid.uuid4()),
                    scanner="",
                    type="cycle",
                    severity="high",
                    file_path=".",
                    line_number=0,
                    description=f"Dependency cycle detected: {cycle_str}",
                    suggestion="Break the cycle by refactoring dependencies or introducing an abstraction layer",
                    context={"cycle": cycle},
                )
            )

        return issues

    def _find_orphans(self) -> list[Issue]:
        """Find orphan modules (no dependencies and no dependents)."""
        issues = []

        for module in self.module_files:
            in_degree = len(self.dependency_graph.reverse_graph[module])
            out_degree = len(self.dependency_graph.graph[module])

            if in_degree == 0 and out_degree == 0:
                issues.append(
                    Issue(
                        id=str(uuid.uuid4()),
                        scanner="",
                        type="orphan",
                        severity="low",
                        file_path=module,
                        line_number=0,
                        description=f"Orphan module: {module}",
                        suggestion="Consider removing this module if it's not used, or integrate it into the codebase",
                        context={"module": module},
                    )
                )

        return issues

    def _find_deep_modules(self) -> list[Issue]:
        """Find modules with deep directory structures."""
        issues = []

        for module in self.module_files:
            depth = len(module.split("/"))
            if depth > 5:
                issues.append(
                    Issue(
                        id=str(uuid.uuid4()),
                        scanner="",
                        type="depth",
                        severity="low",
                        file_path=module,
                        line_number=0,
                        description=f"Deep module structure: {module} (depth {depth})",
                        suggestion="Consider flattening the directory structure to improve navigability",
                        context={"module": module, "depth": depth, "threshold": 5},
                    )
                )

        return issues
