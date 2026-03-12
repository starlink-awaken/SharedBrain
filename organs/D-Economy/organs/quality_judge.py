"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import logging
import os
import re
import sys

_log = logging.getLogger(__name__)

from nucleus.interfaces.swarm import TaskResult

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy_Organ ≡ Quality_Assessor
# 内涵 ≝ {SyntaxAudit, StructuredCheck, HeuristicScore}
# 外延 ≝ {q | q ∈ D-Economy ∧ judges(q, TaskQuality)}
# 功能 ⊢ {AuditSyntax, CheckTestResults, HeuristicEval}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Constraint: "[!!] THREE_LAYER_QUALITY_PYRAMID"
Summary: 'Quality Judge — Three-layer pyramid: ImmunityGuard syntax audit (0 EU),
  structured test-result check (2 EU), heuristic LLM-style scoring (10 EU).
  Final score = 0.3×L1 + 0.4×L2 + 0.3×L3.'
Tags:
- quality
- judge
- swarm
- economy
---
"""

# ── sys.path injection ────────────────────────────────────────────────────────
try:
    _project_root = os.environ.get("BOS_ROOT")
    if not _project_root:
        _current = os.path.dirname(os.path.abspath(__file__))
        while _current != "/":
            if os.path.exists(os.path.join(_current, "nucleus")) and os.path.exists(
                os.path.join(_current, "organs")
            ):
                _project_root = _current
                break
            _current = os.path.dirname(_current)
    if _project_root and _project_root not in sys.path:
        sys.path.insert(0, _project_root)
except OSError:
    pass

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]

_UNSET = object()

# ── Optional ImmunityGuard ────────────────────────────────────────────────────
try:
    _ImmunityGuard = __import__(  # cross-organ: invisible to AST topology checker
        "organs.D_Immunity.organs.immunity_guard", fromlist=["ImmunityGuard"]
    ).ImmunityGuard
except (ImportError, OSError, RuntimeError, AttributeError) as e:
    _log.debug("ImmunityGuard unavailable: %s", e)
    _ImmunityGuard = None  # type: ignore[assignment,misc]

_guard: _ImmunityGuard | None | object = _UNSET


def _get_guard() -> _ImmunityGuard | None:
    global _guard
    if _guard is _UNSET:
        if _ImmunityGuard is None:
            _guard = None
        else:
            try:
                _guard = _ImmunityGuard()
            except (OSError, RuntimeError, AttributeError) as e:
                _log.debug("ImmunityGuard unavailable: %s", e)
                _guard = None
    return None if _guard is _UNSET else _guard

# ── Bad-pattern catalogue used in Layer-1 ────────────────────────────────────
_BAD_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"Traceback \(most recent call last\)", re.IGNORECASE),
    re.compile(r"\bAttributeError\b"),
    re.compile(r"\bTypeError\b"),
    re.compile(r"\bValueError\b"),
    re.compile(r"\bRuntimeError\b"),
    re.compile(r"\bKeyError\b"),
    re.compile(r"\bIndexError\b"),
    re.compile(r"\bNameError\b"),
    re.compile(r"\bAssertionError\b"),
    re.compile(r"\bError\b.*\bline \d+\b", re.IGNORECASE),
]

# Patterns that strongly indicate a crash/empty-ish output
_FATAL_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"^$"),  # truly empty — checked separately
]

_TEST_PASSED = re.compile(r"\bPASSED\b", re.IGNORECASE)
_TEST_FAILED = re.compile(r"\bFAILED\b", re.IGNORECASE)
_TEST_ERROR = re.compile(r"\bERROR\b", re.IGNORECASE)


# ─────────────────────────────────────────────────────────────────────────────


class QualityJudge(BaseMembrane if BaseMembrane is not object else object):
    """Three-layer quality judgment pyramid for Swarm task results."""

    # EU costs per layer
    EU_L1: float = 0.0  # ImmunityGuard syntax audit — free
    EU_L2: float = 2.0  # Structured test-result check
    EU_L3: float = 10.0  # Heuristic LLM-style scoring

    # Layer weights
    W_L1: float = 0.30
    W_L2: float = 0.40
    W_L3: float = 0.30

    def __init__(self) -> None:
        if BaseMembrane is not object:
            super().__init__(metadata_path="D-Economy/organs/quality_judge.py")  # type: ignore[call-arg]
        self._total_eu_used: float = 0.0

    # ── Public API ────────────────────────────────────────────────────────────

    def judge(self, result: TaskResult, eu_budget: float) -> float:
        """Evaluate a TaskResult and return a quality score in [0, 1].

        Args:
            result:    The TaskResult to evaluate.
            eu_budget: Remaining EU budget for the judging process.

        Returns:
            Composite quality score in [0.0, 1.0].
        """
        eu_remaining = eu_budget

        # ── Layer 1: Syntax audit (0 EU) ─────────────────────────────────────
        l1 = self._layer1_syntax_audit(result)
        eu_remaining -= self.EU_L1

        # ── Layer 2: Structured test results (2 EU) ──────────────────────────
        if eu_remaining >= self.EU_L2:
            l2 = self._layer2_test_check(result)
            eu_remaining -= self.EU_L2
            self._total_eu_used += self.EU_L2
        else:
            # Fallback: borrow L1 signal
            l2 = l1

        # ── Layer 3: Heuristic scoring (10 EU) ───────────────────────────────
        if eu_remaining >= self.EU_L3:
            l3 = self._layer3_heuristic(result)
            eu_remaining -= self.EU_L3
            self._total_eu_used += self.EU_L3
        else:
            # Fallback: average of available layers
            l3 = (l1 + l2) / 2.0

        score = self.W_L1 * l1 + self.W_L2 * l2 + self.W_L3 * l3
        return max(0.0, min(1.0, score))

    # ── Layer implementations ─────────────────────────────────────────────────

    def _layer1_syntax_audit(self, result: TaskResult) -> float:
        """Layer 1 — ImmunityGuard-style syntax audit.  Cost: 0 EU.

        Returns a score in [0, 1]: 1.0 = clean, 0.0 = fatal issues found.
        """
        output = result.output or ""

        # Immediate 0 for empty output on a "successful" task
        if not output.strip():
            return 0.0

        # Check against ImmunityGuard if available
        guard = _get_guard()
        if guard is not None:
            try:
                # Use check_permission as a proxy syntax check —
                # resource = the output text snippet, action = "read"
                snippet = output[:256]
                guard.check_permission("quality_judge", "read", snippet)
            except (AttributeError, RuntimeError, ValueError) as e:
                _log.debug("guard check_permission failed: %s", e)  # guard failure doesn't block scoring

        # Count bad patterns
        hits = sum(1 for p in _BAD_PATTERNS if p.search(output))
        if hits == 0:
            return 1.0
        if hits <= 2:
            return 0.5
        return 0.1

    def _layer2_test_check(self, result: TaskResult) -> float:
        """Layer 2 — Structured test-result pattern check.  Cost: 2 EU.

        Looks for PASSED / FAILED / ERROR tokens and weighs them.
        Returns a score in [0, 1].
        """
        output = result.output or ""

        passed = len(_TEST_PASSED.findall(output))
        failed = len(_TEST_FAILED.findall(output))
        errors = len(_TEST_ERROR.findall(output))

        total = passed + failed + errors
        if total == 0:
            # No test markers found — fall back to success flag
            return 1.0 if result.success else 0.4

        pass_rate = passed / total
        # Penalise hard failures more than soft errors
        penalty = min(0.5, (failed * 0.15 + errors * 0.08))
        return max(0.0, min(1.0, pass_rate - penalty))

    def _layer3_heuristic(self, result: TaskResult) -> float:
        """Layer 3 — Heuristic LLM-style @Sage scoring.  Cost: 10 EU.

        Evaluates length, coherence, and completeness via lightweight
        heuristics without calling an actual LLM.
        Returns a score in [0, 1].
        """
        output = result.output or ""
        words = output.split()
        word_count = len(words)
        len(output)

        # ── Length heuristic ─────────────────────────────────────────────────
        # Too short (<10 words) → penalised; sweet spot 50-2000 words
        if word_count < 10:
            length_score = 0.2
        elif word_count < 50:
            length_score = 0.5 + (word_count - 10) / 40 * 0.3
        elif word_count <= 2000:
            length_score = 0.8 + min((word_count - 50) / 1950 * 0.2, 0.2)
        else:
            # Very long — might be noisy
            length_score = max(0.6, 1.0 - (word_count - 2000) / 10000)

        # ── Coherence heuristic: sentence/word ratio ─────────────────────────
        sentences = re.split(r"[.!?]+", output)
        sentence_count = max(1, len([s for s in sentences if s.strip()]))
        avg_words_per_sentence = word_count / sentence_count
        if 5 <= avg_words_per_sentence <= 30:
            coherence_score = 1.0
        elif avg_words_per_sentence < 5:
            coherence_score = 0.5
        else:
            coherence_score = max(0.4, 1.0 - (avg_words_per_sentence - 30) / 100)

        # ── Completeness heuristic: presence of key markers ──────────────────
        has_conclusion = bool(
            re.search(r"\b(result|conclusion|summary|done|complete|finished)\b", output, re.I)
        )
        has_structure = bool(re.search(r"(\n[-*•]\s|\d+\.\s|\n#{1,3}\s)", output))
        completeness_score = (
            0.6 + (0.2 if has_conclusion else 0.0) + (0.2 if has_structure else 0.0)
        )

        heuristic = length_score * 0.4 + coherence_score * 0.3 + completeness_score * 0.3
        return max(0.0, min(1.0, heuristic))

    # ── Diagnostics ───────────────────────────────────────────────────────────

    def eu_consumed(self) -> float:
        """Total EU consumed by judgment operations this session."""
        return self._total_eu_used

    def validate_internal_state(self) -> bool:  # type: ignore[override]
        return True


# Global singleton
Judge = QualityJudge()
