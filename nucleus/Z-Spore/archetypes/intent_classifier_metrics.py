from __future__ import annotations

"""
---
Type: Archetype
Layer: L0
Domain: Z-Spore
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Metrics collection for LLM Intent Classifier.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Intent Classifier Metrics ≡ Module
# 内涵 ≝ {Intent, Classifier, Metrics}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IntentClassifierMetrics)}
# 功能 ⊢ {Intent_Classifier, Classifier_Metrics, Metrics_Init}
# =============================================================================



import logging
import time
from dataclasses import dataclass
from typing import Any

from nucleus.Z_Spore.archetypes.intent_classifier_llm import (
    IntentClassification,
    LLMIntentClassifier,
)

_log = logging.getLogger(__name__)


@dataclass
class IntentClassifierMetrics:
    """Metrics collector for Intent Classifier.

    Attributes:
        classification_count: Total classifications
        rule_based_count: Rule-based classifications
        llm_based_count: LLM-based classifications
        cache_hit_count: Cache hits
        cache_miss_count: Cache misses
        llm_latency_sum: Sum of LLM latencies
        confidence_sum: Sum of confidence scores
    """

    classification_count: int = 0
    rule_based_count: int = 0
    llm_based_count: int = 0
    cache_hit_count: int = 0
    cache_miss_count: int = 0
    llm_latency_sum: float = 0.0
    llm_latency_count: int = 0
    confidence_sum: float = 0.0
    high_confidence_count: int = 0  # > 0.9
    medium_confidence_count: int = 0  # 0.7 - 0.9
    low_confidence_count: int = 0  # < 0.7

    def record_classification(
        self,
        method: str,
        confidence: float,
        cache_hit: bool = False,
        llm_latency_ms: float = 0.0,
    ) -> None:
        """Record a classification metric.

        Args:
            method: Classification method ("rule" or "llm")
            confidence: Classification confidence
            cache_hit: Whether cache was used
            llm_latency_ms: LLM latency if applicable
        """
        self.classification_count += 1
        self.confidence_sum += confidence

        if method == "rule":
            self.rule_based_count += 1
        elif method == "llm":
            self.llm_based_count += 1
            self.llm_latency_sum += llm_latency_ms
            self.llm_latency_count += 1

        if cache_hit:
            self.cache_hit_count += 1
        else:
            self.cache_miss_count += 1

        # Confidence distribution
        if confidence >= 0.9:
            self.high_confidence_count += 1
        elif confidence >= 0.7:
            self.medium_confidence_count += 1
        else:
            self.low_confidence_count += 1

    @property
    def cache_hit_rate(self) -> float:
        """Cache hit rate (0.0 - 1.0)."""
        total = self.cache_hit_count + self.cache_miss_count
        if total == 0:
            return 0.0
        return self.cache_hit_count / total

    @property
    def avg_llm_latency(self) -> float:
        """Average LLM latency in milliseconds."""
        if self.llm_latency_count == 0:
            return 0.0
        return self.llm_latency_sum / self.llm_latency_count

    @property
    def avg_confidence(self) -> float:
        """Average classification confidence."""
        if self.classification_count == 0:
            return 0.0
        return self.confidence_sum / self.classification_count

    @property
    def rule_to_llm_ratio(self) -> float:
        """Ratio of rule-based to LLM-based classifications."""
        if self.llm_based_count == 0:
            return float('inf') if self.rule_based_count > 0 else 0.0
        return self.rule_based_count / self.llm_based_count

    def to_dict(self) -> dict[str, Any]:
        """Convert metrics to dictionary."""
        return {
            "classification_count": self.classification_count,
            "rule_based_count": self.rule_based_count,
            "llm_based_count": self.llm_based_count,
            "cache_hit_count": self.cache_hit_count,
            "cache_miss_count": self.cache_miss_count,
            "cache_hit_rate": round(self.cache_hit_rate, 4),
            "avg_llm_latency_ms": round(self.avg_llm_latency, 3),
            "avg_confidence": round(self.avg_confidence, 3),
            "rule_to_llm_ratio": round(self.rule_to_llm_ratio, 2),
            "confidence_distribution": {
                "high": self.high_confidence_count,
                "medium": self.medium_confidence_count,
                "low": self.low_confidence_count,
            },
        }


class InstrumentedLLMIntentClassifier(LLMIntentClassifier):
    """LLMIntentClassifier with built-in metrics collection."""

    def __init__(self, *args, **kwargs) -> None:
        """Initialize with metrics collection."""
        super().__init__(*args, **kwargs)
        self.metrics = IntentClassifierMetrics()

    async def classify(self, text: str) -> IntentClassification:
        """Classify with metrics."""
        start = time.perf_counter()

        # Check cache first
        cache_hit = self._cache.get(text) is not None

        result = await super().classify(text)

        # Calculate LLM latency if applicable
        llm_latency_ms = 0.0
        if result.method == "llm":
            llm_latency_ms = (time.perf_counter() - start) * 1000

        # Record metrics
        self.metrics.record_classification(
            method=result.method,
            confidence=result.confidence,
            cache_hit=cache_hit,
            llm_latency_ms=llm_latency_ms,
        )

        return result

    def get_metrics(self) -> dict[str, Any]:
        """Get current metrics."""
        return self.metrics.to_dict()


def get_classifier_metrics(classifier: LLMIntentClassifier) -> dict[str, Any] | None:
    """Get metrics from a classifier if instrumented.

    Args:
        classifier: LLMIntentClassifier instance

    Returns:
        Metrics dictionary or None if not instrumented
    """
    if isinstance(classifier, InstrumentedLLMIntentClassifier):
        return classifier.get_metrics()
    return None
