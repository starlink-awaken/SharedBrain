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
# Test Circular Import Guard ≡ Test
# 内涵 ≝ {Test, Circular, Import, Guard}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCircularImportGuard)}
# 功能 ⊢ {Test_Circular, Circular_Import, Import_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
"""Circular import detection guard.

Detects NEW circular import chains between organ domains.
Known accepted cycles are allowlisted with justification.
"""


import ast
import os
from collections import defaultdict
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ORGANS = ROOT / "organs"

# Known accepted circular dependencies (both directions must be listed).
# These are safe because they use lazy, function-scoped, try-guarded imports.
ACCEPTED_CYCLES: set[frozenset[str]] = {
    frozenset({"D_Economy", "D_Execution"}),
}


def _extract_organ_imports(filepath: Path) -> set[str]:
    """Extract organ domain names imported by a Python file."""
    try:
        tree = ast.parse(filepath.read_text(encoding="utf-8"), filename=str(filepath))
    except SyntaxError:
        return set()

    domains: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            if node.module.startswith("organs.D_"):
                parts = node.module.split(".")
                if len(parts) >= 2:
                    domains.add(parts[1])
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("organs.D_"):
                    parts = alias.name.split(".")
                    if len(parts) >= 2:
                        domains.add(parts[1])
    return domains


def _build_domain_graph() -> dict[str, set[str]]:
    """Build a directed graph of organ domain dependencies."""
    graph: dict[str, set[str]] = defaultdict(set)

    for domain_dir in sorted(ORGANS.iterdir()):
        if not domain_dir.is_dir() or not domain_dir.name.startswith("D_"):
            continue
        domain_name = domain_dir.name

        for root, _dirs, files in os.walk(domain_dir, followlinks=False):
            root_path = Path(root)
            if root_path.is_symlink():
                continue
            for fname in files:
                if not fname.endswith(".py"):
                    continue
                fpath = root_path / fname
                if fpath.is_symlink():
                    continue
                imported_domains = _extract_organ_imports(fpath)
                imported_domains.discard(domain_name)
                graph[domain_name].update(imported_domains)

    return dict(graph)


def _find_cycles(graph: dict[str, set[str]]) -> list[frozenset[str]]:
    """Find all 2-node cycles (A→B and B→A) in the domain graph."""
    cycles: list[frozenset[str]] = []
    seen: set[frozenset[str]] = set()

    for domain, deps in graph.items():
        for dep in deps:
            if dep in graph and domain in graph[dep]:
                pair = frozenset({domain, dep})
                if pair not in seen:
                    seen.add(pair)
                    cycles.append(pair)
    return sorted(cycles, key=lambda c: tuple(sorted(c)))


class TestCircularImportGuard:
    """Guard against new circular imports between organ domains."""

    def test_no_new_circular_imports(self) -> None:
        """All circular imports must be in ACCEPTED_CYCLES allowlist."""
        graph = _build_domain_graph()
        cycles = _find_cycles(graph)
        new_cycles = [c for c in cycles if c not in ACCEPTED_CYCLES]
        if new_cycles:
            report = "\n".join(
                f"  {sorted(c)[0]} ↔ {sorted(c)[1]}" for c in new_cycles
            )
            pytest.fail(
                f"New circular import(s) detected between organ domains:\n{report}\n\n"
                "If intentional, add to ACCEPTED_CYCLES with justification.\n"
                "Preferred fix: use lazy function-scoped imports inside try/except."
            )

    def test_accepted_cycles_still_exist(self) -> None:
        """Ensure accepted cycles haven't been resolved (clean up allowlist)."""
        graph = _build_domain_graph()
        cycles = _find_cycles(graph)
        cycle_set = set(cycles)
        for accepted in ACCEPTED_CYCLES:
            if accepted not in cycle_set:
                domains = sorted(accepted)
                pytest.fail(
                    f"Accepted cycle {domains[0]} ↔ {domains[1]} no longer exists. "
                    "Remove it from ACCEPTED_CYCLES."
                )

    def test_graph_has_expected_domains(self) -> None:
        """Sanity check: graph should contain core domains."""
        graph = _build_domain_graph()
        core = {"D_Execution", "D_Memory", "D_Gateway", "D_Immunity"}
        missing = core - set(graph.keys())
        assert not missing, f"Domain graph missing expected domains: {missing}"
