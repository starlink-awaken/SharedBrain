from __future__ import annotations

"""
---
Type: Archetype
Layer: L0
Domain: Z-Spore
Status: PLANNED
Version: 1.0.0
Owner: '@Prime'
Summary: 'Hybrid intent classifier using rules for SIMPLE cases and LLM for COMPLEX cases.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Intent Classifier Llm ≡ Module
# 内涵 ≝ {Intent, Classifier, Llm}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IntentClassifierLlm)}
# 功能 ⊢ {Intent_Classifier, Classifier_Llm, Llm_Init}
# =============================================================================



import logging
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, Protocol

_log = logging.getLogger(__name__)


class IntentType(Enum):
    """Supported intent types for B-OS commands."""

    GREETING = auto()
    QUERY_STATUS = auto()
    QUERY_INFO = auto()
    EXECUTE_ACTION = auto()
    CONFIGURE = auto()
    HELP = auto()
    UNKNOWN = auto()


class ConfidenceLevel(Enum):
    """Confidence levels for intent classification."""

    HIGH = 0.9  # Rule-based, >90%
    MEDIUM = 0.7  # LLM-based, 70-90%
    LOW = 0.5  # Uncertain, <70%


@dataclass(frozen=True)
class IntentClassification:
    """Result of intent classification.

    Attributes:
        intent: The classified intent type.
        confidence: Confidence score (0.0-1.0).
        entities: Extracted entities from the input.
        raw_text: Original input text.
        method: Classification method used ("rule" or "llm").
    """

    intent: IntentType
    confidence: float
    entities: dict[str, Any]
    raw_text: str
    method: str

    def __post_init__(self) -> None:
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"Confidence must be in [0.0, 1.0], got {self.confidence}")


class LLMProvider(Protocol):
    """Protocol for LLM providers."""

    async def classify_intent(self, text: str) -> IntentClassification:
        """Classify intent using LLM.

        Args:
            text: Natural language input to classify.

        Returns:
            Intent classification result.
        """
        ...

    async def generate(self, prompt: str) -> str:
        """Generate text from prompt.

        Args:
            prompt: The prompt to send to the LLM.

        Returns:
            Generated text response.
        """
        ...


class SemanticCache:
    """Semantic cache for intent classifications.

    Caches classifications based on semantic similarity to avoid
    repeated LLM calls for similar inputs.

    Attributes:
        similarity_threshold: Minimum cosine similarity for cache hit.
        ttl_seconds: Time-to-live for cached entries.
    """

    def __init__(
        self,
        similarity_threshold: float = 0.95,
        ttl_seconds: int = 3600,
        max_size: int = 10000,
    ) -> None:
        self._similarity_threshold = similarity_threshold
        self._ttl_seconds = ttl_seconds
        self._max_size = max_size
        self._cache: dict[str, IntentClassification] = {}
        self._timestamps: dict[str, float] = {}
        _log.debug(f"[SemanticCache] Initialized with threshold={similarity_threshold}, max_size={max_size}")

    def get(self, text: str) -> IntentClassification | None:
        """Get cached classification if semantically similar.

        Args:
            text: Input text to look up.

        Returns:
            Cached classification if found and valid, None otherwise.
        """
        # Stub: semantic similarity via embeddings deferred — exact match only
        # For now, use exact match
        import time

        now = time.time()
        for key, classification in self._cache.items():
            if key == text:  # Replace with semantic similarity
                timestamp = self._timestamps.get(key, 0)
                if now - timestamp < self._ttl_seconds:
                    # Validate cached value is correct type
                    if isinstance(classification, IntentClassification):
                        _log.debug(f"[SemanticCache] Cache hit for: {text[:50]}...")
                        return classification
                    else:
                        # Corrupted entry - remove it
                        _log.warning(f"[SemanticCache] Corrupted entry for: {text[:50]}...")
                        del self._cache[key]
                        del self._timestamps[key]
                        return None
                else:
                    _log.debug(f"[SemanticCache] Cache expired for: {text[:50]}...")
                    return None
        return None

    def set(self, text: str, classification: IntentClassification) -> None:
        """Cache a classification result.

        Args:
            text: Input text.
            classification: Classification result to cache.
        """
        import time

        # Enforce size limit (LRU eviction)
        if len(self._cache) >= self._max_size:
            # Remove oldest entry
            oldest_key = min(self._timestamps, key=self._timestamps.get)
            del self._cache[oldest_key]
            del self._timestamps[oldest_key]
            _log.debug(f"[SemanticCache] Evicted oldest entry: {oldest_key[:50]}...")

        self._cache[text] = classification
        self._timestamps[text] = time.time()
        _log.debug(f"[SemanticCache] Cached classification for: {text[:50]}...")


class RuleIntentClassifier:
    """Rule-based intent classifier for simple, fast classification."""

    def __init__(self) -> None:
        self._patterns: dict[IntentType, list[str]] = {
            IntentType.GREETING: ["hello", "hi", "hey", "greetings"],
            IntentType.QUERY_STATUS: [
                "status",
                "how is",
                "what's the status",
                "check",
            ],
            IntentType.QUERY_INFO: [
                "what is",
                "what are",
                "tell me about",
                "explain",
            ],
            IntentType.EXECUTE_ACTION: [
                "start",
                "stop",
                "restart",
                "run",
                "execute",
            ],
            IntentType.CONFIGURE: ["set", "configure", "change", "update"],
            IntentType.HELP: ["help", "what can you do", "commands"],
        }

    def try_classify(self, text: str) -> IntentClassification | None:
        """Attempt to classify using rules.

        Args:
            text: Input text to classify.

        Returns:
            Classification if confident, None otherwise.
        """
        text_lower = text.lower().strip()

        for intent, patterns in self._patterns.items():
            for pattern in patterns:
                if pattern in text_lower:
                    return IntentClassification(
                        intent=intent,
                        confidence=0.92,  # High confidence for rule matches
                        entities=self._extract_entities(text, intent),
                        raw_text=text,
                        method="rule",
                    )

        return None

    def _extract_entities(self, text: str, intent: IntentType) -> dict[str, Any]:
        """Extract entities from text based on intent.

        Args:
            text: Input text.
            intent: Classified intent.

        Returns:
            Dictionary of extracted entities.
        """
        entities: dict[str, Any] = {}

        # Simple entity extraction - can be enhanced with NER
        if intent in (IntentType.QUERY_STATUS, IntentType.QUERY_INFO):
            # Look for organ names
            organs = [
                "D-Execution",
                "D-Harvest",
                "D-Gateway",
                "D-Voice",
                "D-Memory",
                "D-Immunity",
            ]
            for organ in organs:
                if organ.lower() in text.lower():
                    entities["organ"] = organ
                    break

        return entities


class LLMIntentClassifier:
    """Hybrid intent classifier using rules for SIMPLE, LLM for COMPLEX.

    This classifier implements a tiered approach:
    1. Check semantic cache for similar previous queries
    2. Use rule-based classifier for simple, common patterns
    3. Fall back to LLM for complex or ambiguous inputs

    Attributes:
        rule_engine: Rule-based classifier for fast simple cases.
        llm: LLM provider for complex classification.
        cache: Semantic cache to avoid repeated LLM calls.
    """

    def __init__(
        self,
        llm: LLMProvider | None = None,
        cache: SemanticCache | None = None,
    ) -> None:
        self._rule_engine = RuleIntentClassifier()
        self._llm = llm
        self._cache = cache or SemanticCache()
        _log.info("[LLMIntentClassifier] Initialized")

    async def classify(self, text: str) -> IntentClassification:
        """Classify intent using hybrid approach.

        Args:
            text: Natural language input to classify.

        Returns:
            Intent classification result.
        """
        # 1. Check cache
        if cached := self._cache.get(text):
            _log.debug(f"[LLMIntentClassifier] Cache hit for: {text[:50]}...")
            return cached

        # 2. Try rule-based classification
        if rule_result := self._rule_engine.try_classify(text):
            if rule_result.confidence >= ConfidenceLevel.HIGH.value:
                _log.debug(f"[LLMIntentClassifier] Rule-based classification: {rule_result.intent}")
                self._cache.set(text, rule_result)
                return rule_result

        # 3. Fall back to LLM
        if self._llm:
            _log.debug(f"[LLMIntentClassifier] Using LLM for: {text[:50]}...")
            llm_result = await self._llm.classify_intent(text)
            self._cache.set(text, llm_result)
            return llm_result

        # 4. Return rule result even if low confidence, or unknown
        if rule_result:
            return rule_result

        return IntentClassification(
            intent=IntentType.UNKNOWN,
            confidence=0.0,
            entities={},
            raw_text=text,
            method="fallback",
        )

    def get_cache_stats(self) -> dict[str, int]:
        """Get cache statistics.

        Returns:
            Dictionary with cache size and other stats.
        """
        return {
            "cache_size": len(self._cache._cache),
            "ttl_seconds": self._cache._ttl_seconds,
        }
