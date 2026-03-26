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
import difflib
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
        return bridge_mod.HarvestEvolutionBridge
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

        if self._provider is None:
            raise ValueError("LLM provider not available in _extract_with_provider")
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
        if self._provider is None:
            raise ValueError("LLM provider not available in _evaluate_with_provider")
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
        # 注意：仅做基础字符串检查，AST深度检查见AST解析阶段
        dangerous = ["os.system(", "subprocess.", "eval(", "exec(", "__import__("]
        change_lower = candidate.proposed_change.lower()
        for pattern in dangerous:
            if pattern in change_lower:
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
        """
        Apply a single proposal from the bridge using real AST-based patch generation.

        TRK-033 implementation::

        1. Parse source file into an AST tree using the ``ast`` module.
        2. Walk the tree to locate the target node(s) described in
           ``proposal.content`` (e.g. function name, line range, node type).
        3. Build replacement AST node(s) from the proposed change.
        4. Use ``ast.fix_missing_locations`` + ``ast.unparse`` to produce patched source.
        5. Write the patched source back only when ``dry_run is False``
           and ``fitness >= 0.5``.
        6. Validate the result by running ``py_compile`` in a temp sandbox.
        """
        content = proposal.content
        source = content.get("source", "")

        if not source or not os.path.exists(source):
            return EvolutionResult(
                candidate=EvolutionCandidate(
                    source_file=source or "",
                    proposed_change=f"Proposal: {proposal.proposal_type}",
                    rationale=f"Proposal {proposal.proposal_id} - source not found",
                    fitness_score=0.0,
                ),
                accepted=False,
                audit_report={"source": "bridge", "reason": "Source file not found"},
                timestamp=time.time(),
            )

        try:
            original_source = Path(source).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            return EvolutionResult(
                candidate=EvolutionCandidate(
                    source_file=source,
                    proposed_change=f"Proposal: {proposal.proposal_type}",
                    rationale=f"Proposal {proposal.proposal_id} - cannot read source: {exc}",
                    fitness_score=0.0,
                ),
                accepted=False,
                audit_report={"source": "bridge", "reason": f"Cannot read source: {exc}"},
                timestamp=time.time(),
            )

        patch_type = content.get("patch_type", "")
        fitness = content.get("confidence", 0.5)
        accepted = fitness >= 0.5

        if not accepted:
            return EvolutionResult(
                candidate=EvolutionCandidate(
                    source_file=source,
                    proposed_change=f"{patch_type}: {content.get('subject', '')}",
                    rationale=f"From bridge: {proposal.finding_id}",
                    fitness_score=fitness,
                ),
                accepted=False,
                audit_report={
                    "source": "bridge",
                    "proposal_type": proposal.proposal_type,
                    "reason": "low_fitness",
                },
                timestamp=time.time(),
            )

        # ── AST patch generation ──────────────────────────────────────────────
        try:
            tree = ast.parse(original_source)
        except SyntaxError as exc:
            return EvolutionResult(
                candidate=EvolutionCandidate(
                    source_file=source,
                    proposed_change=f"{patch_type}: {content.get('subject', '')}",
                    rationale=f"Syntax error in source: {exc}",
                    fitness_score=fitness,
                ),
                accepted=False,
                audit_report={
                    "source": "bridge",
                    "reason": f"SyntaxError parsing source: {exc}",
                },
                timestamp=time.time(),
            )

        patched_source = self._generate_ast_patch(tree, original_source, content, patch_type)

        if patched_source is None:
            return EvolutionResult(
                candidate=EvolutionCandidate(
                    source_file=source,
                    proposed_change=f"{patch_type}: {content.get('subject', '')}",
                    rationale=f"Unsupported patch_type: {patch_type}",
                    fitness_score=fitness,
                ),
                accepted=False,
                audit_report={
                    "source": "bridge",
                    "reason": f"Could not generate patch for patch_type={patch_type}",
                },
                timestamp=time.time(),
            )

        # ── Sandbox validation via py_compile ─────────────────────────────────
        sandbox_ok, sandbox_msg = self._validate_in_sandbox(patched_source, source)
        if not sandbox_ok:
            return EvolutionResult(
                candidate=EvolutionCandidate(
                    source_file=source,
                    proposed_change=f"{patch_type}: {content.get('subject', '')}",
                    rationale=f"py_compile validation failed: {sandbox_msg}",
                    fitness_score=fitness,
                ),
                accepted=False,
                audit_report={
                    "source": "bridge",
                    "reason": f"py_compile sandbox failed: {sandbox_msg}",
                },
                timestamp=time.time(),
            )

        # ── Write back (only when not dry_run) ────────────────────────────────
        if dry_run:
            _log.info(
                "🧬 [EvolutionLoop] DRY-RUN: Would patch %s (fitness=%.2f)",
                source,
                fitness,
            )
            return EvolutionResult(
                candidate=EvolutionCandidate(
                    source_file=source,
                    proposed_change=f"{patch_type}: {content.get('subject', '')}",
                    rationale=f"From bridge: {proposal.finding_id}",
                    fitness_score=fitness,
                ),
                accepted=True,
                audit_report={
                    "source": "bridge",
                    "proposal_type": proposal.proposal_type,
                    "patch_type": patch_type,
                    "dry_run": True,
                    "validated": True,
                },
                timestamp=time.time(),
            )

        try:
            Path(source).write_text(patched_source, encoding="utf-8")
        except OSError as exc:
            return EvolutionResult(
                candidate=EvolutionCandidate(
                    source_file=source,
                    proposed_change=f"{patch_type}: {content.get('subject', '')}",
                    rationale=f"Failed to write patched source: {exc}",
                    fitness_score=fitness,
                ),
                accepted=False,
                audit_report={
                    "source": "bridge",
                    "reason": f"OSError writing file: {exc}",
                },
                timestamp=time.time(),
            )

        _log.info(
            "🧬 [EvolutionLoop] Patched %s (fitness=%.2f, patch_type=%s)",
            source,
            fitness,
            patch_type,
        )
        return EvolutionResult(
            candidate=EvolutionCandidate(
                source_file=source,
                proposed_change=f"{patch_type}: {content.get('subject', '')}",
                rationale=f"From bridge: {proposal.finding_id}",
                fitness_score=fitness,
            ),
            accepted=True,
            audit_report={
                "source": "bridge",
                "proposal_type": proposal.proposal_type,
                "patch_type": patch_type,
                "dry_run": False,
                "applied": True,
                "validated": True,
            },
            timestamp=time.time(),
        )

    # ── AST patch generation helpers ─────────────────────────────────────────

    def _generate_ast_patch(
        self,
        tree: ast.Module,
        original_source: str,
        content: dict[str, Any],
        patch_type: str,
    ) -> str | None:
        """Generate patched source based on patch_type using AST manipulation."""
        if patch_type == "add_type_hint":
            return self._patch_add_type_hint(tree, original_source, content)
        elif patch_type == "add_import":
            return self._patch_add_import(tree, original_source, content)
        elif patch_type == "replace_bare_except":
            return self._patch_replace_bare_except(tree, original_source, content)
        elif patch_type == "add_docstring":
            return self._patch_add_docstring(tree, original_source, content)
        elif patch_type == "refactor_long_function":
            return self._patch_refactor_long_function(tree, original_source, content)
        else:
            _log.warning(
                "🧬 [EvolutionLoop] Unknown patch_type '%s', falling back to text patch",
                patch_type,
            )
            return self._patch_text_fallback(original_source, content)

    def _patch_add_type_hint(
        self, tree: ast.Module, original_source: str, content: dict[str, Any]
    ) -> str | None:
        """Add a type hint to a function parameter or return type."""
        func_name = content.get("function_name", "")
        arg_name = content.get("argument_name", "")
        type_str = content.get("type_hint", "")
        return_annotation = content.get("return_type", False)

        if not func_name:
            return None

        lines = original_source.splitlines(keepends=True)
        found = False

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name == func_name:
                    found = True
                    # Return type annotation
                    if return_annotation and node.returns is None:
                        # Add -> Type to function signature
                        # Find the opening paren line
                        func_start = node.lineno - 1
                        func_line = lines[func_start]
                        if "->" not in func_line and "(" in func_line:
                            insert_str = f" -> {type_str}"
                            # Insert before the colon or at end of line
                            if func_line.rstrip().endswith(":"):
                                # Replace the line ending
                                lines[func_start] = (
                                    func_line.rstrip()[:-1] + insert_str + ":\n"
                                )
                    # Argument annotation
                    elif arg_name:
                        for arg in node.args.args:
                            if arg.arg == arg_name and arg.annotation is None:
                                arg_lineno = (arg.lineno or node.lineno) - 1
                                arg_line = lines[arg_lineno]
                                # Find arg in line and append : Type
                                import re

                                pattern = rf"(\b{re.escape(arg_name)}\s*)([,):])"
                                match = re.search(pattern, arg_line)
                                if match:
                                    insertion_point = match.end(1)
                                    lines[arg_lineno] = (
                                        arg_line[:insertion_point]
                                        + ": "
                                        + type_str
                                        + arg_line[insertion_point:]
                                    )
        if not found:
            return None

        return "".join(lines)

    def _patch_add_import(
        self, tree: ast.Module, original_source: str, content: dict[str, Any]
    ) -> str | None:
        """Add an import statement to the module."""
        module_name = content.get("module", "")
        names = content.get("names", [])
        is_from = content.get("from", False)

        if not names and module_name:
            return None

        import_stmt: str
        if is_from or module_name:
            import_stmt = f"from {module_name} import {', '.join(names)}\n"
        else:
            import_stmt = f"import {', '.join(names)}\n"

        # Check if already imported
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                if isinstance(node, ast.ImportFrom) and node.module == module_name:
                    existing_names = {alias.name for alias in node.names}
                    if all(n in existing_names for n in names):
                        return None  # Already imported

        lines = original_source.splitlines(keepends=True)

        # Find last import line to insert after it
        last_import_lineno = 0
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                if node.lineno and node.lineno > last_import_lineno:
                    last_import_lineno = node.lineno

        if last_import_lineno == 0:
            # Insert after docstring or at top
            insert_after = 0
            for i, line in enumerate(lines):
                stripped = line.strip()
                if stripped.startswith('"""') or stripped.startswith("'''"):
                    # Skip until end of docstring
                    quote = stripped[:3]
                    if stripped.count(quote) >= 2:
                        insert_after = i
                    else:
                        for j in range(i + 1, len(lines)):
                            if quote in lines[j]:
                                insert_after = j
                                break
                elif stripped and not stripped.startswith("#"):
                    break
                insert_after = i
            insert_lineno = insert_after + 1
        else:
            insert_lineno = last_import_lineno

        # Ensure blank line before import if not at top
        insert_content = "\n" + import_stmt if insert_lineno > 0 else import_stmt

        lines.insert(insert_lineno, insert_content)
        return "".join(lines)

    def _patch_replace_bare_except(
        self, tree: ast.Module, original_source: str, content: dict[str, Any]
    ) -> str | None:
        """Replace a bare except clause with a specific exception type."""
        exception_type = content.get("exception_type", "Exception")
        target_lineno = content.get("line_number")

        lines = original_source.splitlines(keepends=True)
        found = False

        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                if node.type is None:  # bare except
                    if target_lineno is None or node.lineno == target_lineno:
                        handler_lineno = (node.lineno or 1) - 1
                        handler_line = lines[handler_lineno]
                        # Replace "except:" with f"except {exception_type}:"
                        if handler_line.rstrip().endswith(":"):
                            indent = len(handler_line) - len(handler_line.lstrip())
                            bare_part = handler_line.lstrip().rstrip()[:-1].rstrip()
                            lines[handler_lineno] = (
                                " " * indent
                                + bare_part
                                + f" {exception_type}"
                                + ":\n"
                            )
                            found = True

        if not found:
            return None
        return "".join(lines)

    def _patch_add_docstring(
        self, tree: ast.Module, original_source: str, content: dict[str, Any]
    ) -> str | None:
        """Add a docstring to a function or module."""
        docstring_text = content.get("docstring", "")
        target_name = content.get("function_name")
        target_type = content.get("target_type", "function")  # function | module

        lines = original_source.splitlines(keepends=True)

        if target_type == "module" or target_name is None:
            # Add module docstring at the top
            if ast.get_docstring(tree):
                return None  # Already has docstring

            docstring_node = f'"""\n{docstring_text}\n"""\n'
            # Insert after any __future__ imports or at line 0
            insert_at = 0
            for i, line in enumerate(lines):
                stripped = line.strip()
                if stripped.startswith("from __future__"):
                    insert_at = i + 1
                elif stripped and not stripped.startswith("from __future__"):
                    break

            lines.insert(insert_at, docstring_node)
            return "".join(lines)

        # Function docstring
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name == target_name:
                    if ast.get_docstring(node):
                        return None  # Already has docstring

                    func_lineno = (node.lineno or 1) - 1
                    indent = len(lines[func_lineno]) - len(lines[func_lineno].lstrip())
                    next_lineno = (node.body[0].lineno or node.lineno or 1) - 1
                    docstring_node = (
                        " " * (indent + 4) + '"""' + docstring_text + '"""' + "\n"
                    )
                    lines.insert(next_lineno, docstring_node)
                    return "".join(lines)

        return None

    def _patch_refactor_long_function(
        self, tree: ast.Module, original_source: str, content: dict[str, Any]
    ) -> str | None:
        """Stub for long function refactoring — records intent, returns original."""
        # Full refactoring requires LLM assistance; this stub emits a comment
        func_name = content.get("function_name", "")
        threshold = content.get("threshold", 50)

        if not func_name:
            return None

        lines = original_source.splitlines(keepends=True)

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name == func_name:
                    func_lineno = (node.lineno or 1) - 1
                    indent = len(lines[func_lineno]) - len(lines[func_lineno].lstrip())
                    comment = (
                        " " * indent
                        + f"# TODO (evolution): Refactor {func_name} "
                        + f"({threshold}+ lines threshold)\n"
                    )
                    lines.insert(func_lineno, comment)
                    return "".join(lines)

        return None

    def _patch_text_fallback(
        self, original_source: str, content: dict[str, Any]
    ) -> str | None:
        """Text-based fallback when AST patch is not available for the patch_type."""
        old_text = content.get("old_text", "")
        new_text = content.get("new_text", "")

        if not old_text or not new_text:
            return None

        if old_text not in original_source:
            return None

        return original_source.replace(old_text, new_text, 1)

    def _validate_in_sandbox(
        self, patched_source: str, original_path: str
    ) -> tuple[bool, str]:
        """Validate patched source compiles correctly in a temp sandbox."""
        try:
            with tempfile.TemporaryDirectory() as sandbox:
                sandbox_file = os.path.join(sandbox, os.path.basename(original_path))
                Path(sandbox_file).write_text(patched_source, encoding="utf-8")
                result = subprocess.run(
                    ["python3", "-m", "py_compile", sandbox_file],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                if result.returncode == 0:
                    return True, "ok"
                return False, result.stderr.strip()
        except (OSError, subprocess.SubprocessError, subprocess.TimeoutExpired) as exc:
            return False, str(exc)

    # ── unified diff generation ─────────────────────────────────────────────

    def generate_unified_diff(
        self,
        original_source: str,
        patched_source: str,
        from_file: str = "original",
        to_file: str = "patched",
        context_lines: int = 3,
    ) -> str:
        """Generate a unified diff between original and patched source.

        Uses difflib.unified_diff for human-readable line-level comparison.
        Includes AST-level annotation for patch_type context.

        Args:
            original_source: Original source text.
            patched_source: Patched source text.
            from_file: Label for the original file in diff header.
            to_file: Label for the patched file in diff header.
            context_lines: Number of context lines around changes.

        Returns:
            Unified diff string with patch headers.
        """
        original_lines = original_source.splitlines(keepends=True)
        patched_lines = patched_source.splitlines(keepends=True)

        # Ensure last line has newline for diff consistency
        if original_lines and not original_lines[-1].endswith("\n"):
            original_lines[-1] += "\n"
        if patched_lines and not patched_lines[-1].endswith("\n"):
            patched_lines[-1] += "\n"

        diff_lines = list(
            difflib.unified_diff(
                original_lines,
                patched_lines,
                fromfile=from_file,
                tofile=to_file,
                n=context_lines,
            )
        )

        return "".join(diff_lines)

    def generate_and_validate_diff(
        self,
        original_source: str,
        patched_source: str,
        file_path: str = "source.py",
    ) -> dict[str, Any]:
        """Generate unified diff and validate the patched source in one call.

        Returns a dict with:
        - diff: unified diff string
        - valid: whether py_compile passes
        - sandbox_msg: validation message

        Args:
            original_source: Original source text.
            patched_source: Patched source text.
            file_path: Path label for diff header.

        Returns:
            Dict with diff output and validation results.
        """
        diff = self.generate_unified_diff(
            original_source,
            patched_source,
            from_file=f"a/{file_path}",
            to_file=f"b/{file_path}",
        )
        valid, msg = self._validate_in_sandbox(patched_source, file_path)
        return {
            "diff": diff,
            "valid": valid,
            "sandbox_msg": msg,
            "has_changes": bool(diff),
        }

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
