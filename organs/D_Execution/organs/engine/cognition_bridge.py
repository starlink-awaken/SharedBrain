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
# Cognition Bridge ≡ Module
# 内涵 ≝ {Cognition, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, CognitionBridge)}
# 功能 ⊢ {Cognition_Bridge, Init_Cognition, Validate_Bridge}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

"""
Bridge between the control-plane cognition loop and the execution engine.

Emits structured events to EventBus at each cognition phase:
  - cognition.task.received   — task enters the planning pipeline
  - cognition.decision.made   — approve / reject / escalate decision rendered
  - cognition.context.compressed — long-running context was summarised

All cross-organ imports are lazy to avoid circular dependencies.
"""

import logging
import time
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------


@dataclass
class ComplexityAnalysis:
    """Result of intent complexity analysis."""

    level: str  # "low" | "medium" | "high"
    estimated_steps: int
    requires_approval: bool
    reasoning: str


@dataclass
class CognitionDecision:
    """Outcome of a single cognition cycle."""

    task_id: str
    decision: str  # "approve" | "reject" | "escalate"
    analysis: ComplexityAnalysis
    timestamp: float = field(default_factory=time.time)
    trace_id: str = field(default_factory=lambda: str(uuid4())[:8])


@dataclass
class ContextCompressResult:
    """Result of context compression for a long-running task."""

    task_id: str
    original_token_count: int
    compressed_token_count: int
    summary: str
    compression_ratio: float


# ---------------------------------------------------------------------------
# Bridge
# ---------------------------------------------------------------------------


class CognitionBridge:
    """Bridge between control-plane cognition loop and execution engine.

    Produces structured :class:`CognitionDecision` records and emits
    lifecycle events to the EventBus for SSE observability.
    """

    COMPLEXITY_THRESHOLDS: dict[str, int] = {
        "low": 3,
        "medium": 7,
    }

    def __init__(
        self,
        *,
        event_publisher: object | None = None,
    ) -> None:
        self._event_publisher = event_publisher

    # ── Public API ────────────────────────────────────────────────────────

    async def on_task_received(
        self,
        task_id: str,
        intent: dict[str, Any],
    ) -> CognitionDecision:
        """Process incoming task through the cognition loop.

        Analyses intent complexity, decides routing, and emits a
        ``cognition.task.received`` event followed by a
        ``cognition.decision.made`` event.
        """
        self._emit(
            "cognition.task.received",
            {
                "task_id": task_id,
                "intent": intent,
            },
        )

        analysis = self._analyze_complexity(intent)

        if analysis.level == "high" and analysis.requires_approval:
            decision_str = "escalate"
        elif analysis.level == "high":
            decision_str = "approve"
        elif analysis.estimated_steps <= 0:
            decision_str = "reject"
        else:
            decision_str = "approve"

        decision = CognitionDecision(
            task_id=task_id,
            decision=decision_str,
            analysis=analysis,
        )

        self._emit(
            "cognition.decision.made",
            {
                "task_id": task_id,
                "decision": decision_str,
                "complexity": analysis.level,
                "requires_approval": analysis.requires_approval,
                "trace_id": decision.trace_id,
            },
        )

        _log.info(
            "[CognitionBridge] task=%s decision=%s complexity=%s",
            task_id,
            decision_str,
            analysis.level,
        )
        return decision

    async def on_context_compress(
        self,
        task_id: str,
        context: dict[str, Any],
    ) -> ContextCompressResult:
        """Compress context for a long-running task.

        Produces a summary and emits ``cognition.context.compressed``.
        """
        original_tokens = self._estimate_tokens(context)
        summary = self._summarise_context(context)
        compressed_tokens = len(summary.split())

        ratio = compressed_tokens / original_tokens if original_tokens > 0 else 0.0

        result = ContextCompressResult(
            task_id=task_id,
            original_token_count=original_tokens,
            compressed_token_count=compressed_tokens,
            summary=summary,
            compression_ratio=round(ratio, 4),
        )

        self._emit(
            "cognition.context.compressed",
            {
                "task_id": task_id,
                "original_tokens": original_tokens,
                "compressed_tokens": compressed_tokens,
                "compression_ratio": result.compression_ratio,
            },
        )

        _log.debug(
            "[CognitionBridge] context compressed task=%s ratio=%.2f",
            task_id,
            result.compression_ratio,
        )
        return result

    # ── Complexity analysis ───────────────────────────────────────────────

    def _analyze_complexity(self, intent: dict[str, Any]) -> ComplexityAnalysis:
        """Score an intent dict and return a structured complexity analysis."""
        steps = int(intent.get("steps", intent.get("estimated_steps", 1)))
        requires_approval = bool(intent.get("requires_approval", False))
        domains = intent.get("domains", [])

        if steps > self.COMPLEXITY_THRESHOLDS["medium"]:
            level = "high"
        elif steps > self.COMPLEXITY_THRESHOLDS["low"]:
            level = "medium"
        else:
            level = "low"

        # Multi-domain tasks are always at least medium
        if isinstance(domains, list) and len(domains) > 1 and level == "low":
            level = "medium"

        reasoning = (
            f"{steps} step(s), {len(domains) if isinstance(domains, list) else 0} domain(s) "
            f"→ {level} complexity"
        )

        return ComplexityAnalysis(
            level=level,
            estimated_steps=steps,
            requires_approval=requires_approval,
            reasoning=reasoning,
        )

    # ── Context helpers ───────────────────────────────────────────────────

    @staticmethod
    def _estimate_tokens(context: dict[str, Any]) -> int:
        """Rough token estimate from dict by counting words in repr."""
        return len(str(context).split())

    @staticmethod
    def _summarise_context(context: dict[str, Any]) -> str:
        """Produce a one-line summary of context keys and sizes."""
        parts: list[str] = []
        for key, val in context.items():
            if isinstance(val, str):
                parts.append(f"{key}({len(val)} chars)")
            elif isinstance(val, list):
                parts.append(f"{key}({len(val)} items)")
            elif isinstance(val, dict):
                parts.append(f"{key}({len(val)} keys)")
            else:
                parts.append(str(key))
        return "context: " + ", ".join(parts) if parts else "context: empty"

    # ── Event emission ────────────────────────────────────────────────────

    def _emit(self, event_type: str, payload: dict[str, Any]) -> None:
        """Emit event to EventBus (lazy import) and optional publisher."""
        if self._event_publisher is not None:
            self._event_publisher(event_type, payload)

        try:
            from organs.D_Execution.organs.engine.event_bus import EventBus, make_event

            bus = EventBus.get_instance()
            bus.publish(make_event(event_type, "cognition_bridge", payload))
        except (ImportError, RuntimeError):
            _log.debug("[CognitionBridge] EventBus unavailable — event dropped: %s", event_type)


__all__ = [
    "CognitionBridge",
    "CognitionDecision",
    "ComplexityAnalysis",
    "ContextCompressResult",
]
