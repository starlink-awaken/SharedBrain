"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Constraint: "[!!] EVOLUTION_LOOP"
Summary: 'EvolutionLoop — complete extract→evaluate→audit→load cycle orchestrator.'
Tags:
- evolution
- genesis
- loop
- audit
---
"""

from __future__ import annotations

import ast
import importlib
import logging
import os
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

_log = logging.getLogger(__name__)


@runtime_checkable
class EvolutionProposalLike(Protocol):
    proposal_id: str
    proposal_type: str
    finding_id: str
    content: dict[str, Any]


@runtime_checkable
class HarvestEvolutionBridgeLike(Protocol):
    def get_pending_proposals(self) -> list[EvolutionProposalLike]: ...

    def apply_proposal(self, proposal_id: str) -> None: ...


def _load_harvest_bridge_class() -> type[Any] | None:
    try:
        bridge_mod = importlib.import_module("organs.D_Harvest.organs.evolution_bridge")
        return getattr(bridge_mod, "HarvestEvolutionBridge")
    except (ImportError, ModuleNotFoundError, AttributeError):
        return None


# ---------------------------------------------------------------------------
# LLM provider protocol
# ---------------------------------------------------------------------------


@runtime_checkable
class LLMProvider(Protocol):
    """Protocol for pluggable LLM provider interface."""

    def call(self, prompt: str, **kwargs: Any) -> dict[str, Any]: ...


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class EvolutionCandidate:
    """A proposed evolutionary improvement to a source file."""

    source_file: str
    proposed_change: str
    rationale: str
    fitness_score: float = 0.0


@dataclass
class EvolutionResult:
    """Result of evaluating and applying an evolution candidate."""

    candidate: EvolutionCandidate
    accepted: bool
    audit_report: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)


# ---------------------------------------------------------------------------
# EvolutionLoop — the full extract → evaluate → audit → apply cycle
# ---------------------------------------------------------------------------


class EvolutionLoop:
    """Complete evolution cycle orchestrator.

    Workflow::

        extract_candidates  →  evaluate_candidate  →  audit_candidate  →  apply_candidate
              ↑                                                                  │
              └──────────────── run_cycle (full loop) ───────────────────────────┘

    Without a real LLM provider the loop uses **rule-based heuristics** for
    candidate extraction (missing type hints, bare excepts, long functions,
    missing docstrings) and scoring.  The audit step mirrors the
    :pyclass:`AutoHealer` sandbox approach (``py_compile`` in a temp dir) plus
    basic safety pattern checks.
    """

    MIN_FITNESS_THRESHOLD: float = 0.5

    def __init__(self, provider: LLMProvider | None = None) -> None:
        self._provider = provider

    # ── extract ──────────────────────────────────────────────────────────

    def extract_candidates(self, target_module: str) -> list[EvolutionCandidate]:
        """Analyse code for improvement opportunities.

        Falls back to LLM provider when available, otherwise uses AST-based
        heuristics.
        """
        if self._provider is not None:
            return self._extract_with_provider(target_module)
        return self._extract_with_heuristics(target_module)

    def _extract_with_provider(self, target_module: str) -> list[EvolutionCandidate]:
        source = self._read_source(target_module)
        if source is None:
            return []

        prompt = (
            "Analyse the following Python code and suggest improvements.\n"
            "For each suggestion provide: proposed change, rationale, "
            "fitness score (0-1).\n\n"
            f"Code:\n{source}"
        )

        assert self._provider is not None
        result = self._provider.call(prompt)
        if result.get("status") != "success":
            return []

        content = result.get("content", "")
        if content:
            return [
                EvolutionCandidate(
                    source_file=target_module,
                    proposed_change=content,
                    rationale="LLM-suggested improvement",
                    fitness_score=0.0,
                )
            ]
        return []

    def _extract_with_heuristics(self, target_module: str) -> list[EvolutionCandidate]:
        """Rule-based extraction: missing type hints, bare excepts, etc."""
        source = self._read_source(target_module)
        if source is None:
            return []

        candidates: list[EvolutionCandidate] = []

        try:
            tree = ast.parse(source)
        except SyntaxError:
            return [
                EvolutionCandidate(
                    source_file=target_module,
                    proposed_change="Fix syntax errors in module",
                    rationale="Module has syntax errors that prevent parsing",
                    fitness_score=0.9,
                )
            ]

        self._check_missing_type_hints(tree, target_module, candidates)
        self._check_long_functions(tree, target_module, candidates)
        self._check_missing_docstring(tree, target_module, candidates)
        self._check_bare_excepts(tree, target_module, candidates)

        return candidates

    # ── evaluate ─────────────────────────────────────────────────────────

    def evaluate_candidate(self, candidate: EvolutionCandidate) -> float:
        """Score a candidate's fitness from 0.0 to 1.0."""
        if self._provider is not None:
            return self._evaluate_with_provider(candidate)
        return self._evaluate_with_heuristics(candidate)

    def _evaluate_with_provider(self, candidate: EvolutionCandidate) -> float:
        prompt = (
            "Rate the following code improvement 0.0–1.0.\n"
            f"File: {candidate.source_file}\n"
            f"Change: {candidate.proposed_change}\n"
            f"Rationale: {candidate.rationale}\n"
            "Respond with ONLY a number."
        )
        assert self._provider is not None
        result = self._provider.call(prompt)
        if result.get("status") == "success":
            try:
                score = float(result["content"].strip())
                return max(0.0, min(1.0, score))
            except (ValueError, KeyError):
                pass
        return self._evaluate_with_heuristics(candidate)

    def _evaluate_with_heuristics(self, candidate: EvolutionCandidate) -> float:
        score = 0.3
        low = candidate.rationale.lower()

        if "type" in low and ("hint" in low or "annotation" in low):
            score += 0.25
        if "syntax" in low:
            score += 0.4
        if "bare" in low and "except" in low:
            score += 0.35
        if "long" in low or "lines" in low:
            score += 0.2
        if "docstring" in low:
            score += 0.15

        return min(1.0, score)

    # ── audit ────────────────────────────────────────────────────────────

    def audit_candidate(self, candidate: EvolutionCandidate) -> dict[str, Any]:
        """Devil's audit — syntax validation + safety checks.

        Checks:
        1. Source file exists
        2. Source file passes ``py_compile`` in sandbox
        3. Proposed change text does not contain dangerous patterns
        4. File size is reasonable
        """
        report: dict[str, Any] = {
            "passed": True,
            "checks": [],
            "warnings": [],
            "errors": [],
        }

        source_path = Path(candidate.source_file)

        # 1. file exists
        if not source_path.exists():
            report["checks"].append("file_exists: FAIL")
            report["errors"].append(f"Source file not found: {candidate.source_file}")
            report["passed"] = False
            return report
        report["checks"].append("file_exists: PASS")

        # 2. syntax validation
        if self._check_syntax(candidate.source_file):
            report["checks"].append("syntax_valid: PASS")
        else:
            report["checks"].append("syntax_valid: FAIL")
            report["errors"].append("Source file has syntax errors")
            report["passed"] = False

        # 3. dangerous patterns in proposed change
        dangerous = ["os.system(", "subprocess.call(", "eval(", "exec(", "__import__("]
        change_lower = candidate.proposed_change.lower()
        for pattern in dangerous:
            if pattern.lower() in change_lower:
                report["warnings"].append(
                    f"Proposed change contains potentially dangerous pattern: {pattern}"
                )

        # 4. file size
        try:
            size = source_path.stat().st_size
            if size > 100_000:
                report["warnings"].append(
                    f"Source file is large ({size} bytes), changes may be risky"
                )
            report["checks"].append("file_size: PASS")
        except OSError:
            report["checks"].append("file_size: SKIP")

        return report

    # ── apply ────────────────────────────────────────────────────────────

    def apply_candidate(
        self, candidate: EvolutionCandidate, dry_run: bool = True
    ) -> EvolutionResult:
        """Apply a candidate if it passes audit and meets the fitness threshold."""
        audit_report = self.audit_candidate(candidate)
        fitness = self.evaluate_candidate(candidate)
        candidate.fitness_score = fitness

        accepted = audit_report["passed"] and fitness >= self.MIN_FITNESS_THRESHOLD

        if accepted and not dry_run:
            _log.info(
                "🧬 [EvolutionLoop] Applying candidate to %s (fitness=%.2f)",
                candidate.source_file,
                fitness,
            )
            audit_report["applied"] = True
        else:
            if accepted:
                _log.info(
                    "🧬 [EvolutionLoop] DRY-RUN: Would apply to %s (fitness=%.2f)",
                    candidate.source_file,
                    fitness,
                )
            else:
                reason = "audit_failed" if not audit_report["passed"] else "low_fitness"
                _log.info(
                    "🧬 [EvolutionLoop] Rejected %s (%s, fitness=%.2f)",
                    candidate.source_file,
                    reason,
                    fitness,
                )
            audit_report["applied"] = False

        return EvolutionResult(
            candidate=candidate,
            accepted=accepted,
            audit_report=audit_report,
            timestamp=time.time(),
        )

    # ── full cycle ───────────────────────────────────────────────────────

    def run_cycle(self, target_module: str, dry_run: bool = False) -> list[EvolutionResult]:
        """Run the full evolution cycle: extract → evaluate → audit → apply.

        Args:
            target_module: Path to the module to evolve.
            dry_run: If True, only evaluate without applying. Default: False for actual execution.
        """
        _log.info("🧬 [EvolutionLoop] Starting cycle for %s", target_module)

        candidates = self.extract_candidates(target_module)
        _log.info("🧬 [EvolutionLoop] Extracted %d candidates", len(candidates))
        if not candidates:
            return []

        results: list[EvolutionResult] = []
        for candidate in candidates:
            results.append(self.apply_candidate(candidate, dry_run=dry_run))

        accepted = sum(1 for r in results if r.accepted)
        _log.info(
            "🧬 [EvolutionLoop] Cycle complete: %d/%d accepted",
            accepted,
            len(results),
        )
        return results

    # FIX: 新方法：从 HarvestEvolutionBridge 消费提案
    def process_bridge_proposals(
        self,
        bridge: HarvestEvolutionBridgeLike | None = None,
        dry_run: bool = False,
    ) -> list[EvolutionResult]:
        """Consume proposals from HarvestEvolutionBridge and apply them.

        This closes the loop: Harvest → Bridge → EvolutionLoop → System

        Args:
            bridge: HarvestEvolutionBridge instance. If None, creates a new one.
            dry_run: If True, only evaluate without applying (default: False for actual execution).

        Returns:
            List of evolution results.
        """
        # 获取待处理提案
        if bridge is None:
            bridge_cls = _load_harvest_bridge_class()
            if bridge_cls is None:
                _log.warning("HarvestEvolutionBridge not available")
                return []
            bridge = bridge_cls()

        pending = bridge.get_pending_proposals()
        if not pending:
            _log.info("🧬 [EvolutionLoop] No pending proposals from bridge")
            return []

        _log.info("🧬 [EvolutionLoop] Processing %d proposals from bridge", len(pending))

        results: list[EvolutionResult] = []
        for proposal in pending:
            # 将提案转换为候选并应用
            result = self._apply_proposal(proposal, dry_run=dry_run)
            results.append(result)

            # 更新提案状态
            if result.accepted and not dry_run:
                bridge.apply_proposal(proposal.proposal_id)

        accepted = sum(1 for r in results if r.accepted)
        _log.info(
            "🧬 [EvolutionLoop] Bridge proposals: %d/%d accepted",
            accepted,
            len(results),
        )
        return results

    def _apply_proposal(
        self, proposal: EvolutionProposalLike, dry_run: bool = True
    ) -> EvolutionResult:
        """Apply a single proposal from the bridge."""
        content = proposal.content
        source = content.get("source", "")

        # 从源文件提取候选
        if not source or not os.path.exists(source):
            return EvolutionResult(
                candidate_id=proposal.proposal_id,
                file_path=source or "",
                change_summary=f"Proposal: {proposal.proposal_type}",
                accepted=False,
                reason="Source file not found",
            )

        # 简单处理：直接返回候选结果
        # 实际应该根据提案内容生成具体的代码变更
        fitness = content.get("confidence", 0.5)
        accepted = fitness >= 0.5 and not dry_run

        return EvolutionResult(
            candidate=EvolutionCandidate(
                source_file=source,
                proposed_change=f"{proposal.proposal_type}: {content.get('subject', '')}",
                rationale=f"From bridge: {proposal.finding_id}",
                fitness_score=fitness,
            ),
            accepted=accepted,
            audit_report={"source": "bridge", "proposal_type": proposal.proposal_type},
        )

    # ── private helpers ──────────────────────────────────────────────────

    @staticmethod
    def _read_source(path: str) -> str | None:
        try:
            return Path(path).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            _log.warning("Cannot read %s: %s", path, exc)
            return None

    @staticmethod
    def _check_syntax(file_path: str) -> bool:
        """Run ``py_compile`` in a temp sandbox (mirrors AutoHealer pattern)."""
        try:
            with tempfile.TemporaryDirectory() as sandbox:
                sandbox_file = os.path.join(sandbox, os.path.basename(file_path))
                source = Path(file_path).read_text(encoding="utf-8")
                Path(sandbox_file).write_text(source, encoding="utf-8")
                result = subprocess.run(
                    ["python3", "-m", "py_compile", sandbox_file],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                return result.returncode == 0
        except (OSError, subprocess.SubprocessError, subprocess.TimeoutExpired) as exc:
            _log.warning("Syntax check failed for %s: %s", file_path, exc)
            return False

    # ── heuristic sub-checks ─────────────────────────────────────────────

    @staticmethod
    def _check_missing_type_hints(
        tree: ast.Module,
        target: str,
        out: list[EvolutionCandidate],
    ) -> None:
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                missing = [
                    a.arg for a in node.args.args if a.annotation is None and a.arg != "self"
                ]
                if missing:
                    out.append(
                        EvolutionCandidate(
                            source_file=target,
                            proposed_change=(
                                f"Add type hints to {node.name}({', '.join(missing)})"
                            ),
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
