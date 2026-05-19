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
# Test Hybrid Classifier Performance ≡ Test
# 内涵 ≝ {Test, Hybrid, Classifier, Performance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHybridClassifierPerformance)}
# 功能 ⊢ {Test_Hybrid, Hybrid_Classifier, Classifier_Init}
# =============================================================================

import os
import time

import pytest

from organs.D_Execution.organs.hybrid_classifier import HybridIntentClassifier


def _has_ollama() -> bool:
    """Check if Ollama service is configured via BOS_OLLAMA_URL."""
    return bool(os.environ.get("BOS_OLLAMA_URL"))


class TestHybridClassifierPerformance:
    """Performance tests for hybrid intent classifier."""

    def test_l1_path_latency(self):
        """Test that L1 (rule-based) path completes in <50ms."""
        classifier = HybridIntentClassifier(enable_llm=False)

        test_queries = [
            "show status",
            "list tasks",
            "What is my balance?",
        ]

        for query in test_queries:
            start = time.time()
            result = classifier.classify(query)
            duration_ms = (time.time() - start) * 1000

            assert duration_ms < 50, f"L1 path too slow: {duration_ms}ms for: {query}"
            assert result.path.value == "l1_rules"

    def test_cache_hit_latency(self):
        """Test that cache hits complete in <10ms."""
        classifier = HybridIntentClassifier(enable_llm=False)

        query = "show status"

        # First call - cache miss
        _ = classifier.classify(query)

        # Second call - cache hit
        start = time.time()
        result = classifier.classify(query)
        duration_ms = (time.time() - start) * 1000

        assert duration_ms < 10, f"Cache hit too slow: {duration_ms}ms"
        assert result.cache_hit is True

    def test_concurrent_classification(self):
        """Test that concurrent requests are handled correctly."""
        import concurrent.futures

        classifier = HybridIntentClassifier(enable_llm=False)

        queries = [
            "show status",
            "list tasks",
            "What is my balance?",
            "analyze logs",
            "perform audit",
        ] * 10  # 50 total queries

        start = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(classifier.classify, q) for q in queries]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        duration = time.time() - start

        # All should complete successfully
        assert len(results) == len(queries)
        assert duration < 5.0, f"Concurrent processing too slow: {duration}s"

        # Calculate QPS
        qps = len(queries) / duration
        assert qps > 10, f"Throughput too low: {qps} QPS"

    @pytest.mark.skipif(not _has_ollama(), reason="Requires Ollama (set BOS_OLLAMA_URL)")
    def test_l2_path_latency_with_llm(self):
        """Test that L2 (LLM) path completes in <500ms P50."""
        classifier = HybridIntentClassifier(enable_llm=True)

        test_query = "Perform comprehensive security audit"

        # Run multiple times to get P50
        latencies = []
        for _ in range(10):
            start = time.time()
            classifier.classify(test_query)
            duration_ms = (time.time() - start) * 1000
            latencies.append(duration_ms)

        # Calculate P50
        latencies.sort()
        p50_latency = latencies[len(latencies) // 2]

        assert p50_latency < 500, f"P50 latency too high: {p50_latency}ms"

    def test_cache_size_limit(self):
        """Test that cache respects max size limit."""
        classifier = HybridIntentClassifier(enable_llm=False)

        # Fill cache beyond max size
        for i in range(1500):
            classifier.classify(f"test query {i}")

        # Cache should not exceed max size
        assert len(classifier._cache) <= 1000, "Cache exceeded max size"
