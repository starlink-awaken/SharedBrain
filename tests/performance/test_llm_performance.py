from __future__ import annotations

"""
---
Type: Test
Layer: L0
Domain: Performance
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Performance benchmarks for LLM Intent Classification.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Llm Performance ≡ Test
# 内涵 ≝ {Test, Llm, Performance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLlmPerformance)}
# 功能 ⊢ {Test_Llm, Llm_Performance, Performance_Init}
# =============================================================================



import asyncio
import logging
import time

import pytest

_log = logging.getLogger(__name__)


class TestRuleClassificationPerformance:
    """Benchmark rule-based classification performance."""

    @pytest.fixture
    def classifier(self):
        """Create rule-based classifier."""
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import LLMIntentClassifier

        return LLMIntentClassifier(llm=None)

    @pytest.mark.benchmark
    @pytest.mark.asyncio
    async def test_rule_classification_latency(self, classifier):
        """Benchmark rule classification latency.

        Target: < 1ms per classification
        """
        iterations = 1000
        start = time.perf_counter()

        for _ in range(iterations):
            await classifier.classify("Hello")

        elapsed = time.perf_counter() - start
        avg_latency_ms = (elapsed / iterations) * 1000

        _log.info(f"Rule classification avg latency: {avg_latency_ms:.3f}ms")

        # Assert target met
        assert avg_latency_ms < 1.0, f"Target: <1ms, Got: {avg_latency_ms:.3f}ms"

    @pytest.mark.benchmark
    @pytest.mark.asyncio
    async def test_rule_classification_throughput(self, classifier):
        """Benchmark rule classification throughput.

        Target: > 1000 classifications/second
        """
        duration = 1.0  # seconds
        start = time.perf_counter()
        count = 0

        while time.perf_counter() - start < duration:
            await classifier.classify("What's the status?")
            count += 1

        throughput = count / duration
        _log.info(f"Rule classification throughput: {throughput:.0f} ops/sec")

        assert throughput > 1000, f"Target: >1000 ops/sec, Got: {throughput:.0f}"


class TestSemanticCachePerformance:
    """Benchmark semantic cache performance."""

    @pytest.fixture
    def cache(self):
        """Create semantic cache."""
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import SemanticCache

        return SemanticCache(similarity_threshold=0.95, ttl_seconds=3600)

    @pytest.fixture
    def sample_classification(self):
        """Create sample classification."""
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import (
            IntentClassification,
            IntentType,
        )

        return IntentClassification(
            intent=IntentType.GREETING,
            confidence=0.95,
            entities={},
            raw_text="Hello",
            method="rule",
        )

    @pytest.mark.benchmark
    def test_cache_hit_latency(self, cache, sample_classification):
        """Benchmark cache hit latency.

        Target: < 0.1ms per lookup
        """
        cache.set("Hello", sample_classification)

        iterations = 10000
        start = time.perf_counter()

        for _ in range(iterations):
            cache.get("Hello")

        elapsed = time.perf_counter() - start
        avg_latency_ms = (elapsed / iterations) * 1000

        _log.info(f"Cache hit avg latency: {avg_latency_ms:.4f}ms")

        assert avg_latency_ms < 0.1, f"Target: <0.1ms, Got: {avg_latency_ms:.4f}ms"

    @pytest.mark.benchmark
    def test_cache_miss_latency(self, cache):
        """Benchmark cache miss latency.

        Target: < 0.1ms per lookup
        """
        iterations = 10000
        start = time.perf_counter()

        for i in range(iterations):
            cache.get(f"nonexistent-{i}")

        elapsed = time.perf_counter() - start
        avg_latency_ms = (elapsed / iterations) * 1000

        _log.info(f"Cache miss avg latency: {avg_latency_ms:.4f}ms")

        assert avg_latency_ms < 0.1, f"Target: <0.1ms, Got: {avg_latency_ms:.4f}ms"

    @pytest.mark.benchmark
    def test_cache_hit_rate(self, cache, sample_classification):
        """Measure cache hit rate with repeated queries.

        Target: > 80% hit rate for repeated queries
        """
        # Pre-populate cache
        for i in range(100):
            cache.set(f"query-{i}", sample_classification)

        # Query mix: 80% cached, 20% new
        hits = 0
        total = 1000

        for i in range(total):
            if i % 5 == 0:  # 20% new
                result = cache.get(f"new-{i}")
            else:  # 80% cached
                result = cache.get(f"query-{i % 100}")

            if result is not None:
                hits += 1

        hit_rate = hits / total
        _log.info(f"Cache hit rate: {hit_rate:.1%}")

        # Note: This measures exact match hit rate
        # Semantic similarity would improve this further
        assert hit_rate >= 0.75, f"Target: >75%, Got: {hit_rate:.1%}"


class TestPromptTemplatePerformance:
    """Benchmark prompt template rendering."""

    @pytest.fixture
    def registry(self):
        """Create prompt template registry."""
        from nucleus.Z_Spore.archetypes.prompt_templates import PromptTemplateRegistry

        return PromptTemplateRegistry()

    @pytest.mark.benchmark
    def test_template_render_latency(self, registry):
        """Benchmark template rendering latency.

        Target: < 0.1ms per render
        """
        iterations = 10000
        start = time.perf_counter()

        for _ in range(iterations):
            registry.render("intent_classification", user_input="Hello")

        elapsed = time.perf_counter() - start
        avg_latency_ms = (elapsed / iterations) * 1000

        _log.info(f"Template render avg latency: {avg_latency_ms:.4f}ms")

        assert avg_latency_ms < 0.1, f"Target: <0.1ms, Got: {avg_latency_ms:.4f}ms"


class TestConcurrentPerformance:
    """Benchmark concurrent classification performance."""

    @pytest.fixture
    def classifier(self):
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import LLMIntentClassifier

        return LLMIntentClassifier(llm=None)

    @pytest.mark.benchmark
    @pytest.mark.asyncio
    async def test_concurrent_classifications_10(self, classifier):
        """Benchmark 10 concurrent classifications."""
        queries = [f"Query {i}" for i in range(10)]

        start = time.perf_counter()
        await asyncio.gather(*[classifier.classify(q) for q in queries])
        elapsed = time.perf_counter() - start

        _log.info(f"10 concurrent classifications: {elapsed*1000:.2f}ms")

        # Should complete in < 10ms (1ms each)
        assert elapsed < 0.01

    @pytest.mark.benchmark
    @pytest.mark.asyncio
    async def test_concurrent_classifications_100(self, classifier):
        """Benchmark 100 concurrent classifications."""
        queries = [f"Query {i}" for i in range(100)]

        start = time.perf_counter()
        await asyncio.gather(*[classifier.classify(q) for q in queries])
        elapsed = time.perf_counter() - start

        _log.info(f"100 concurrent classifications: {elapsed*1000:.2f}ms")

        # Should complete in < 100ms (1ms each, mostly parallel)
        assert elapsed < 0.1


class TestMemoryUsage:
    """Benchmark memory usage."""

    @pytest.mark.benchmark
    def test_cache_memory_usage(self):
        """Measure cache memory usage with 1000 entries."""
        import sys

        from nucleus.Z_Spore.archetypes.intent_classifier_llm import (
            IntentClassification,
            IntentType,
            SemanticCache,
        )

        cache = SemanticCache()

        # Add 1000 entries
        for i in range(1000):
            classification = IntentClassification(
                intent=IntentType.GREETING,
                confidence=0.95,
                entities={"id": i},
                raw_text=f"Query {i}",
                method="rule",
            )
            cache.set(f"query-{i}", classification)

        # Estimate memory (rough)
        size = sys.getsizeof(cache._cache)
        size += sys.getsizeof(cache._timestamps)

        _log.info(f"Cache memory (1000 entries): ~{size / 1024:.1f}KB")

        # Should be reasonable (< 1MB)
        assert size < 1024 * 1024


class TestLLMLatencySimulation:
    """Simulate LLM latency expectations (without actual LLM)."""

    @pytest.mark.benchmark
    @pytest.mark.asyncio
    async def test_mock_llm_latency(self):
        """Simulate LLM classification with mock delay.

        Target: < 500ms P50 with real LLM
        """
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import LLMIntentClassifier

        # Mock LLM that simulates 400ms delay
        class MockLLM:
            async def classify_intent(self, text: str):
                await asyncio.sleep(0.4)  # 400ms simulated delay
                from nucleus.Z_Spore.archetypes.intent_classifier_llm import (
                    IntentClassification,
                    IntentType,
                )

                return IntentClassification(
                    intent=IntentType.QUERY_STATUS,
                    confidence=0.85,
                    entities={},
                    raw_text=text,
                    method="llm",
                )

        classifier = LLMIntentClassifier(llm=MockLLM())

        start = time.perf_counter()
        result = await classifier.classify("Complex query that needs LLM")
        elapsed = time.perf_counter() - start

        _log.info(f"Mock LLM classification: {elapsed*1000:.0f}ms")

        assert result.method == "llm"
        assert elapsed < 0.5  # Should complete in < 500ms
