#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Impact scanner - modification requires architecture review"
Summary: Scanner for high-impact files based on reference analysis
Tags:
- governance
- scanner
- impact
- reference
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Impact Scanner ≡ Scanner
# 内涵 ≝ {Impact, Scanner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ImpactScanner)}
# 功能 ⊢ {Impact_Scanner, Init_Impact, Validate_Scanner}
# =============================================================================


from __future__ import annotations

import ast
import uuid
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import ScanContext

from . import BaseScanner, Issue


class ImpactScanner(BaseScanner):
    """Scanner for high-impact files based on reference analysis."""

    def __init__(self):
        super().__init__(name="impact_scanner")
        self.impact_threshold = 10.0  # Files with cumulative impact > 10.0 are high-impact

    def _do_scan(self, context: ScanContext) -> list[Issue]:
        """Scan for high-impact files."""
        issues = []

        # Determine root directory
        root = Path.cwd()

        # Build file map and track impacts
        impact_scores = self._calculate_impact_scores(root, context)

        # Find files with high impact scores
        for file_path, score in impact_scores.items():
            if score > self.impact_threshold:
                severity = self._determine_severity(score)
                issues.append(
                    Issue(
                        id=str(uuid.uuid4()),
                        scanner="",
                        type="high_impact",
                        severity=severity,
                        file_path=file_path,
                        line_number=0,
                        description=f"High impact file: {score:.2f} cumulative impact score",
                        suggestion="Consider adding tests and documentation for this high-impact file",
                        context={"impact_score": score, "threshold": self.impact_threshold},
                    )
                )

        return issues

    def _calculate_impact_scores(self, root: Path, context: ScanContext) -> dict[str, float]:
        """Calculate impact scores for all files."""
        import ast

        impact_scores = {}
        referrers: dict[str, set[str]] = {}  # file -> files that reference it
        file_paths = set()

        # Collect all Python files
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

            file_paths.add(file_path)
            referrers[str(file_path.relative_to(root))] = set()

        # Analyze dependencies
        for file_path in file_paths:
            try:
                with open(file_path, encoding="utf-8") as f:
                    content = f.read()

                tree = ast.parse(content, filename=str(file_path))
                imports = self._extract_imports(tree)

                for imp in imports:
                    # Find the file that provides this import
                    target_file = self._resolve_import(imp, file_path, root)
                    if target_file and target_file != str(file_path.relative_to(root)):
                        rel_source = str(file_path.relative_to(root))
                        if rel_source not in referrers:
                            referrers[rel_source] = set()
                        if target_file not in referrers:
                            referrers[target_file] = set()
                        referrers[target_file].add(rel_source)

            except Exception:  # noqa: BLE001
                continue

        # Calculate impact scores using BFS
        for file_path in referrers:
            impact_scores[file_path] = self._calculate_single_impact(file_path, referrers, set())

        return impact_scores

    def _extract_imports(self, tree: ast.AST) -> list[str]:
        """Extract import statements from AST."""
        imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.append(node.module)

        return imports

    def _resolve_import(self, import_name: str, file_path: Path, root: Path) -> str | None:
        """Resolve an import statement to a file path."""
        parts = import_name.split(".")

        # Try to find a matching directory
        for i in range(len(parts), 0, -1):
            test_path = root / "/".join(parts[:i])
            if test_path.is_dir():
                return "/".join(parts[:i])

        # Try to find as a file
        test_file = root / f"{import_name.replace('.', '/')}.py"
        if test_file.exists():
            return import_name.replace(".", "/")

        return None

    def _calculate_single_impact(
        self, file_path: str, referrers: dict[str, set[str]], visited: set[str]
    ) -> float:
        """Calculate impact score for a single file."""
        if file_path in visited:
            return 0.0

        visited.add(file_path)

        # Base impact
        impact = 1.0

        # Add impact from referrers
        for referrer in referrers.get(file_path, set()):
            impact += self._calculate_single_impact(referrer, referrers, visited.copy())

        return impact

    def _determine_severity(self, score: float) -> str:
        """Determine severity based on impact score."""
        if score > 50.0:
            return "critical"
        elif score > 25.0:
            return "high"
        elif score > 10.0:
            return "medium"
        else:
            return "low"
