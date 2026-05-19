from __future__ import annotations

"""
---
Type: Test
Layer: L0
Domain: Chaos
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Chaos engineering tests for LLM Intent Classifier resilience.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Llm Classifier Chaos ≡ Test
# 内涵 ≝ {Test, Llm, Classifier, Chaos}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLlmClassifierChaos)}
# 功能 ⊢ {Test_Llm, Llm_Classifier, Classifier_Init}
# =============================================================================



import asyncio
import logging

import pytest

from nucleus.Z_Spore.archetypes.intent_classifier_llm import (
    IntentClassification,
    IntentType,
    LLMIntentClassifier,
    SemanticCache,
)

_log = logging.getLogger(__name__)


class FailingLLM:
    """Mock LLM that fails in various ways."""

    def __init__(self, failure_mode: str = "timeout"):
        self.failure_mode = failure_mode
        self.call_count = 0

    async def classify_intent(self, text: str) -> IntentClassification:
        self.call_count += 1

        if self.failure_mode == "timeout":
            await asyncio.sleep(10)  # Long timeout
            raise TimeoutError("LLM timeout")
        elif self.failure_mode == "exception":
            raise RuntimeError("LLM service unavailable")
        elif self.failure_mode == "invalid_json":
            return IntentClassification(
                intent=IntentType.UNKNOWN,
                confidence=0.0,
                entities={},
                raw_text=text,
                method="error",
            )
        else:
            raise ValueError(f"Unknown failure mode: {self.failure_mode}")


class SlowLLM:
    """Mock LLM with variable latency."""

    def __init__(self, delay_ms: float = 100):
        self.delay_ms = delay_ms
        self.call_count = 0

    async def classify_intent(self, text: str) -> IntentClassification:
        self.call_count += 1
        await asyncio.sleep(self.delay_ms / 1000)

        return IntentClassification(
            intent=IntentType.QUERY_STATUS,
            confidence=0.85,
            entities={},
            raw_text=text,
            method="llm",
        )


class TestLLMTimeoutHandling:
    """Test LLM timeout scenarios."""

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_llm_timeout_fallback(self):
        """Test graceful handling of LLM timeout.

        Should fall back to rule-based or return UNKNOWN.
        """
        failing_llm = FailingLLM(failure_mode="timeout")
        classifier = LLMIntentClassifier(llm=failing_llm)

        # Set a short timeout for the test
        result = await asyncio.wait_for(
            classifier.classify("Hello"),
            timeout=1.0,  # Short timeout
        )

        # Should get a result (rule-based fallback)
        assert result is not None
        assert isinstance(result, IntentClassification)

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_llm_exception_handling(self):
        """Test handling of LLM exceptions."""
        failing_llm = FailingLLM(failure_mode="exception")
        classifier = LLMIntentClassifier(llm=failing_llm)

        result = await classifier.classify("What's the status?")

        # Should get a result via fallback
        assert result is not None
        assert result.intent in [
            IntentType.GREETING,
            IntentType.QUERY_STATUS,
            IntentType.UNKNOWN,
        ]

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_llm_invalid_response_handling(self):
        """Test handling of invalid LLM responses."""
        failing_llm = FailingLLM(failure_mode="invalid_json")
        classifier = LLMIntentClassifier(llm=failing_llm)

        result = await classifier.classify("Complex query")

        # Should handle gracefully
        assert result is not None


class TestCacheCorruption:
    """Test cache corruption scenarios."""

    @pytest.mark.chaos
    def test_cache_corruption_recovery(self):
        """Test recovery from cache corruption."""
        cache = SemanticCache()

        # Add valid entry
        classification = IntentClassification(
            intent=IntentType.GREETING,
            confidence=0.95,
            entities={},
            raw_text="Hello",
            method="rule",
        )
        cache.set("Hello", classification)

        # Corrupt internal state (simulate)
        cache._cache["Hello"] = "corrupted"

        # Should handle gracefully
        try:
            result = cache.get("Hello")
            # If we get here, it should be None or valid
            assert result is None or isinstance(result, IntentClassification)
        except (AttributeError, TypeError):
            # Expected if corruption causes error
            pass

    @pytest.mark.chaos
    def test_cache_memory_pressure(self):
        """Test cache under memory pressure (large dataset)."""
        cache = SemanticCache()

        # Add many entries
        for i in range(10000):
            classification = IntentClassification(
                intent=IntentType.GREETING,
                confidence=0.95,
                entities={"id": i},
                raw_text=f"Query {i}",
                method="rule",
            )
            cache.set(f"query-{i}", classification)

        # Cache should still be responsive
        result = cache.get("query-5000")
        assert result is not None
        assert result.entities["id"] == 5000


class TestConcurrentClassification:
    """Test concurrent classification scenarios."""

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_concurrent_classifications_race(self):
        """Test race conditions in concurrent classifications."""
        slow_llm = SlowLLM(delay_ms=50)
        classifier = LLMIntentClassifier(llm=slow_llm)

        # Start many concurrent classifications
        tasks = [classifier.classify(f"Query {i}") for i in range(50)]

        # Execute all concurrently
        results = await asyncio.gather(*tasks)

        # All should succeed
        assert len(results) == 50
        assert all(isinstance(r, IntentClassification) for r in results)

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_cache_consistency_concurrent(self):
        """Test cache consistency under concurrent access."""
        classifier = LLMIntentClassifier(llm=None)  # Rule-based only

        # Same query many times concurrently
        tasks = [classifier.classify("Hello") for _ in range(100)]

        results = await asyncio.gather(*tasks)

        # All should return same result
        assert all(r.intent == IntentType.GREETING for r in results)


class TestMemoryLeakDetection:
    """Test for memory leaks."""

    @pytest.mark.chaos
    def test_cache_memory_bounded(self):
        """Test that cache memory usage is bounded (LRU eviction)."""
        cache = SemanticCache(max_size=100)

        # Add many entries exceeding max_size
        for i in range(200):
            classification = IntentClassification(
                intent=IntentType.GREETING,
                confidence=0.95,
                entities={},
                raw_text=f"Query {i}",
                method="rule",
            )
            cache.set(f"query-{i}", classification)

        # Cache should respect max_size
        assert len(cache._cache) <= 100
        assert len(cache._timestamps) <= 100

        # Verify recent entries are preserved
        recent = cache.get("query-199")
        assert recent is not None
        assert recent.raw_text == "Query 199"

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_classifier_memory_bounded(self):
        """Test that classifier doesn't leak memory."""
        classifier = LLMIntentClassifier(llm=None)

        # Get initial cache size
        len(classifier._cache._cache)

        # Do many classifications
        for i in range(1000):
            await classifier.classify(f"Query {i}")

        # Cache should respect max_size (default 10000)
        assert len(classifier._cache._cache) <= 10000
        assert len(classifier._cache._timestamps) <= 10000

        # Verify classifier still works
        result = await classifier.classify("hello")
        assert result is not None


class TestRateLimiting:
    """Test rate limiting behavior."""

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_classification_rate_limiting(self):
        """Test that high classification rates are handled."""
        slow_llm = SlowLLM(delay_ms=10)  # 10ms delay
        classifier = LLMIntentClassifier(llm=slow_llm)

        start = asyncio.get_event_loop().time()

        # Rapid classifications
        for i in range(100):
            await classifier.classify(f"Query {i}")

        elapsed = asyncio.get_event_loop().time() - start

        # Should complete in reasonable time
        # 100 * 10ms = 1s, but with caching should be faster
        assert elapsed < 5.0

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_burst_classification_handling(self):
        """Test handling of burst classification requests."""
        slow_llm = SlowLLM(delay_ms=5)
        classifier = LLMIntentClassifier(llm=slow_llm)

        # Burst of 50 concurrent requests
        tasks = [classifier.classify(f"Burst {i}") for i in range(50)]

        start = asyncio.get_event_loop().time()
        results = await asyncio.gather(*tasks)
        elapsed = asyncio.get_event_loop().time() - start

        # Should handle burst
        assert len(results) == 50
        assert elapsed < 3.0  # Should complete within timeout


class TestInvalidInputs:
    """Test handling of invalid inputs."""

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_empty_string_classification(self):
        """Test classification of empty string."""
        classifier = LLMIntentClassifier(llm=None)

        result = await classifier.classify("")

        # Should handle gracefully
        assert result is not None

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_very_long_input(self):
        """Test classification of very long input."""
        classifier = LLMIntentClassifier(llm=None)

        long_input = "A" * 10000  # 10KB input

        result = await classifier.classify(long_input)

        # Should handle without crashing
        assert result is not None

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_special_characters_input(self):
        """Test classification with special characters."""
        classifier = LLMIntentClassifier(llm=None)

        special_inputs = [
            "Hello\x00World",  # Null byte
            "Query\nWith\nNewlines",
            "Query\tWith\tTabs",
            "🔥 Unicode 🔥 Emoji 🔥",
            "<script>alert('xss')</script>",
        ]

        for input_text in special_inputs:
            result = await classifier.classify(input_text)
            assert result is not None, f"Failed for input: {input_text[:50]}"
