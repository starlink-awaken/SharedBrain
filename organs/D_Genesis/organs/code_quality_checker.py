from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Constraint: '[!!] REALIZED_SUBSTANCE'
Summary: 'CodeQualityChecker — AST heuristic extractor for evolution candidates.'
Tags:
- evolution
- quality
- ast
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Code Quality Checker ≡ Module
# 内涵 ≝ {Code, Quality, Checker}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, CodeQualityChecker)}
# 功能 ⊢ {Code_Quality, Quality_Checker, Checker_Init}
# =============================================================================



import ast
from dataclasses import dataclass


@dataclass
class EvolutionCandidate:
    """A proposed evolutionary improvement to a source file."""

    source_file: str
    proposed_change: str
    rationale: str
    fitness_score: float = 0.0


class CodeQualityChecker:
    """AST-based heuristic extractor for evolution candidates."""

    @classmethod
    def collect_candidates(cls, source: str, target: str) -> list[EvolutionCandidate]:
        """Return heuristic evolution candidates for a module source string."""
        try:
            tree = ast.parse(source)
        except SyntaxError:
            return [
                EvolutionCandidate(
                    source_file=target,
                    proposed_change="Fix syntax errors in module",
                    rationale="Module has syntax errors that prevent parsing",
                    fitness_score=0.9,
                )
            ]

        candidates: list[EvolutionCandidate] = []
        cls._check_missing_type_hints(tree, target, candidates)
        cls._check_long_functions(tree, target, candidates)
        cls._check_missing_docstring(tree, target, candidates)
        cls._check_bare_excepts(tree, target, candidates)
        return candidates

    @staticmethod
    def _check_missing_type_hints(
        tree: ast.Module,
        target: str,
        out: list[EvolutionCandidate],
    ) -> None:
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                missing = [a.arg for a in node.args.args if a.annotation is None and a.arg != "self"]
                if missing:
                    out.append(
                        EvolutionCandidate(
                            source_file=target,
                            proposed_change=f"Add type hints to {node.name}({', '.join(missing)})",
                            rationale=(
                                f"Function '{node.name}' has parameters without "
                                f"type annotations: {missing}"
                            ),
                        )
                    )

    @staticmethod
    def _check_long_functions(
        tree: ast.Module,
        target: str,
        out: list[EvolutionCandidate],
    ) -> None:
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if hasattr(node, "end_lineno") and node.end_lineno is not None:
                    length = node.end_lineno - node.lineno
                    if length > 50:
                        out.append(
                            EvolutionCandidate(
                                source_file=target,
                                proposed_change=(
                                    f"Refactor {node.name} ({length} lines) into smaller functions"
                                ),
                                rationale=(
                                    f"Function '{node.name}' is {length} lines long, "
                                    "exceeding 50-line threshold"
                                ),
                            )
                        )

    @staticmethod
    def _check_missing_docstring(
        tree: ast.Module,
        target: str,
        out: list[EvolutionCandidate],
    ) -> None:
        if not ast.get_docstring(tree):
            out.append(
                EvolutionCandidate(
                    source_file=target,
                    proposed_change="Add module-level docstring",
                    rationale="Module is missing a docstring",
                )
            )

    @staticmethod
    def _check_bare_excepts(
        tree: ast.Module,
        target: str,
        out: list[EvolutionCandidate],
    ) -> None:
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and node.type is None:
                out.append(
                    EvolutionCandidate(
                        source_file=target,
                        proposed_change=(
                            f"Replace bare except at line {node.lineno} "
                            "with specific exception type"
                        ),
                        rationale=(
                            "Bare 'except:' catches all exceptions including "
                            "KeyboardInterrupt and SystemExit"
                        ),
                    )
                )


__all__ = ["CodeQualityChecker", "EvolutionCandidate"]
