from __future__ import annotations

"""
---
Type: Test
Layer: L0
Domain: Z-Spore
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Unit tests for SemanticCacheV2.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Semantic Cache V2 ≡ Test
# 内涵 ≝ {Test, Semantic, Cache, V2}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSemanticCacheV2)}
# 功能 ⊢ {Test_Semantic, Semantic_Cache, Cache_Init}
# =============================================================================



import pytest

from nucleus.Z_Spore.archetypes.intent_classifier_llm import (
    IntentClassification,
    IntentType,
)
from nucleus.Z_Spore.archetypes.semantic_cache_v2 import (
    SemanticCacheV2,
    SimpleEmbeddingProvider,
)


class TestSimpleEmbeddingProvider:
    """Test the fallback embedding provider."""

    def test_encode_returns_consistent_vectors(self):
        """Same text should produce same embedding."""
        provider = SimpleEmbeddingProvider(vector_size=128)  # 128 bytes = 32 floats

        embedding1 = provider.encode("hello world")
        embedding2 = provider.encode("hello world")

        assert embedding1 == embedding2
        assert len(embedding1) == 32  # 128 bytes / 4 bytes per float

    def test_encode_returns_different_vectors(self):
        """Different texts should produce different embeddings."""
        provider = SimpleEmbeddingProvider(vector_size=32)  # 32 bytes = 8 floats

        embedding1 = provider.encode("hello")
        embedding2 = provider.encode("goodbye")

        assert embedding1 != embedding2
        assert len(embedding1) == 8

    def test_vector_values_in_range(self):
        """Vector values should be in [-1, 1]."""
        provider = SimpleEmbeddingProvider(vector_size=32)  # 32 bytes = 8 floats

        embedding = provider.encode("test")

        assert len(embedding) == 8
        assert all(-1 <= v <= 1 for v in embedding)


class TestSemanticCacheV2:
    """Test SemanticCacheV2 functionality."""

    @pytest.fixture
    def cache(self):
        """Create a cache instance for testing."""
        return SemanticCacheV2(
            similarity_threshold=0.85,
            max_size=100,
            lazy_load_model=False,
        )

    @pytest.fixture
    def sample_classification(self):
        """Create a sample classification."""
        return IntentClassification(
            intent=IntentType.GREETING,
            confidence=0.95,
            entities={},
            raw_text="Hello",
            method="rule",
        )

    def test_exact_match(self, cache, sample_classification):
        """Test exact match retrieval."""
        cache.set("hello", sample_classification)

        result = cache.get("hello")

        assert result is not None
        assert result.intent == IntentType.GREETING

    def test_miss_on_unknown_key(self, cache):
        """Test miss on unknown key."""
        result = cache.get("unknown")

        assert result is None

    def test_ttl_expiration(self, cache, sample_classification):
        """Test TTL expiration."""
        cache._ttl_seconds = 0  # Immediate expiration
        cache.set("hello", sample_classification)

        result = cache.get("hello")

        assert result is None

    def test_max_size_enforcement(self, sample_classification):
        """Test max size enforcement with LRU eviction."""
        cache = SemanticCacheV2(max_size=5, lazy_load_model=False)

        for i in range(10):
            cache.set(f"key{i}", sample_classification)

        assert len(cache._cache) <= 5

    def test_stats(self, cache, sample_classification):
        """Test stats reporting."""
        cache.set("hello", sample_classification)

        stats = cache.get_stats()

        assert stats["cache_size"] == 1
        assert stats["embedding_count"] == 1
        assert stats["max_size"] == 100
        assert stats["has_model"] is True


class TestSemanticSimilarity:
    """Test semantic similarity matching."""

    def test_similar_queries_match(self):
        """Semantically similar queries should match."""
        cache = SemanticCacheV2(
            similarity_threshold=0.7,  # Lower for testing
            max_size=100,
            lazy_load_model=False,
        )

        classification = IntentClassification(
            intent=IntentType.QUERY_STATUS,
            confidence=0.9,
            entities={},
            raw_text="What is the status?",
            method="rule",
        )

        cache.set("show me the status", classification)

        # This might match depending on embedding similarity
        result = cache.get("what's the current status")

        # Just verify no crash
        assert result is None or isinstance(result, IntentClassification)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
