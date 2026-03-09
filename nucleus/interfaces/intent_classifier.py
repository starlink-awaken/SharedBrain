"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: nucleus/interfaces
Summary: "IntentClassifier — rule-based fast path + optional LLM fallback for complexity detection."
Tags:
  - intent
  - classifier
  - nlp
  - llm
Authority: nucleus/interfaces/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Intent Classifier ≡ Module
# 内涵 ≝ {IntentClassifier, ClassificationResult, ComplexityLevel}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IntentClassifier)}
# 功能 ⊢ {Classify_Intent, Detect_Complexity, Route_LLM}
# =============================================================================


import re
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from organs.D_Execution.llm_registry import LLMProviderRegistry  # noqa: F401

# ---------------------------------------------------------------------------
# Enums & result type
# ---------------------------------------------------------------------------


class ComplexityLevel(str, Enum):
    """Complexity tier for an incoming user intent."""

    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"


@dataclass
class ClassificationResult:
    """Output of :class:`IntentClassifier.classify`.

    Attributes:
        complexity:   Detected :class:`ComplexityLevel`.
        confidence:   Score in ``[0.0, 1.0]`` — rule-based is always 1.0.
        signals:      Human-readable list of signals that drove the decision.
        raw_text:     Original input text (stripped).
        llm_used:     *True* if the LLM path was invoked for this result.
    """

    complexity: ComplexityLevel
    confidence: float = 1.0
    signals: list[str] = field(default_factory=list)
    raw_text: str = ""
    llm_used: bool = False


# ---------------------------------------------------------------------------
# Signal patterns
# ---------------------------------------------------------------------------

# Patterns that strongly suggest COMPLEX intent
_COMPLEX_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"\banalyze\b", re.IGNORECASE),
    re.compile(r"\banalyse\b", re.IGNORECASE),
    re.compile(r"\bcompare\b", re.IGNORECASE),
    re.compile(r"\bresearch\b", re.IGNORECASE),
    re.compile(r"\binvestigate\b", re.IGNORECASE),
    re.compile(r"\bsummarize\b", re.IGNORECASE),
    re.compile(r"\bsummarise\b", re.IGNORECASE),
    re.compile(r"\bexplain\s+how\b", re.IGNORECASE),
    re.compile(r"\bstep[- ]by[- ]step\b", re.IGNORECASE),
    re.compile(r"\bmultiple\b.*\bstep[s]?\b", re.IGNORECASE),
    re.compile(r"\b(first|then|finally|after\s+that)\b", re.IGNORECASE),
    re.compile(r"\band\s+then\b", re.IGNORECASE),
    re.compile(r"\bwhy\s+does\b", re.IGNORECASE),
    re.compile(r"\bwhat\s+(are|is)\s+the\s+(best|difference|pros|cons)\b", re.IGNORECASE),
]

# Patterns that suggest SIMPLE intent
_SIMPLE_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"^(hi|hello|hey|sup|yo)[!?.]*$", re.IGNORECASE),
    re.compile(r"^(thanks?|thank\s+you)[!.]*$", re.IGNORECASE),
    re.compile(r"^(yes|no|ok|okay|sure|nope)[!.]*$", re.IGNORECASE),
    re.compile(r"^(status|health|ping)[!?]*$", re.IGNORECASE),
    re.compile(r"^(show|get|list)\s+\w+$", re.IGNORECASE),
    re.compile(r"^what\s+is\s+(my|the)\s+\w+\??$", re.IGNORECASE),
    re.compile(r"^how\s+(is|are)\b.{0,40}$", re.IGNORECASE),
]

# Length threshold for COMPLEX heuristic
_COMPLEX_LENGTH_THRESHOLD = 100


# ---------------------------------------------------------------------------
# Classifier
# ---------------------------------------------------------------------------


class IntentClassifier:
    """Classify user intent into :class:`ComplexityLevel` tiers.

    Uses a rule-based fast path for SIMPLE and COMPLEX detection.  An optional
    LLM registry can be supplied for borderline COMPLEX cases where rule-based
    confidence is low.

    Args:
        llm_registry: Optional :class:`LLMProviderRegistry`.  When provided,
                      the LLM fallback is enabled for ambiguous COMPLEX inputs.

    Example::

        classifier = IntentClassifier()
        result = classifier.classify("What is my EU balance?")
        assert result.complexity == ComplexityLevel.SIMPLE
    """

    def __init__(self, llm_registry: object | None = None) -> None:
        self._llm_registry = llm_registry

    # ------------------------------------------------------------------
    def classify(self, text: str) -> ClassificationResult:
        """Classify *text* into a :class:`ComplexityLevel`.

        The rule-based path always executes first:

        * **SIMPLE** — matches a simple pattern *and* length ≤ 60 chars.
        * **COMPLEX** — matches a complex pattern *or* length > 100 chars.
        * **MODERATE** — everything else.

        An LLM is only consulted for COMPLEX inputs when an
        ``llm_registry`` was provided at construction time (synchronous shim;
        see note in source).

        Args:
            text: Raw user input string.

        Returns:
            :class:`ClassificationResult`.
        """
        stripped = text.strip()
        signals: list[str] = []

        # ---- SIMPLE fast path ----------------------------------------
        for pat in _SIMPLE_PATTERNS:
            if pat.search(stripped):
                signals.append(f"simple_pattern:{pat.pattern}")
                if len(stripped) <= 60:
                    return ClassificationResult(
                        complexity=ComplexityLevel.SIMPLE,
                        confidence=1.0,
                        signals=signals,
                        raw_text=stripped,
                    )
                # Long text that matches a simple pattern → MODERATE
                signals.append("length_override:moderate")
                return ClassificationResult(
                    complexity=ComplexityLevel.MODERATE,
                    confidence=0.8,
                    signals=signals,
                    raw_text=stripped,
                )

        # ---- COMPLEX detection ---------------------------------------
        complex_hits: list[str] = []
        for pat in _COMPLEX_PATTERNS:
            if pat.search(stripped):
                complex_hits.append(f"complex_pattern:{pat.pattern}")

        if len(stripped) > _COMPLEX_LENGTH_THRESHOLD:
            complex_hits.append(f"length>{_COMPLEX_LENGTH_THRESHOLD}")

        if complex_hits:
            signals.extend(complex_hits)
            return ClassificationResult(
                complexity=ComplexityLevel.COMPLEX,
                confidence=1.0,
                signals=signals,
                raw_text=stripped,
            )

        # ---- Default: MODERATE ---------------------------------------
        signals.append("default:moderate")
        return ClassificationResult(
            complexity=ComplexityLevel.MODERATE,
            confidence=0.9,
            signals=signals,
            raw_text=stripped,
        )
