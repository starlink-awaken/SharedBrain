from __future__ import annotations

"""
---
Type: Archetype
Layer: L0
Domain: Z-Spore
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Summary: 'Semantic cache with embedding-based similarity for intent classifications.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Semantic Cache V2 ≡ Module
# 内涵 ≝ {Semantic, Cache, V2}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SemanticCacheV2)}
# 功能 ⊢ {Semantic_Cache, Cache_V2, V2_Init}
# =============================================================================



import hashlib
import logging
import time
from typing import Any, Protocol

from nucleus.Z_Microkernel.constants import SemanticCacheDefaults
from nucleus.Z_Spore.archetypes.intent_classifier_llm import (
    IntentClassification,
    SemanticCache,
)

_log = logging.getLogger(__name__)

# Optional embedding support
try:
    import numpy as np
    _HAS_NUMPY = True
except ImportError:
    _HAS_NUMPY = False
    np = None

try:
    from sentence_transformers import SentenceTransformer
    _HAS_SENTENCE_TRANSFORMERS = True
except ImportError:
    _HAS_SENTENCE_TRANSFORMERS = False
    SentenceTransformer = None


class EmbeddingProvider(Protocol):
    """Protocol for text embedding providers."""

    def encode(self, text: str) -> list[float] | Any:
        """Encode text into embedding vector."""
        ...


class SimpleEmbeddingProvider:
    """Simple fallback embedding using hash-based vectors.

    This is not semantically meaningful but provides consistent
    vectors for testing and fallback scenarios.
    """

    def __init__(self, vector_size: int = SemanticCacheDefaults.DEFAULT_VECTOR_SIZE) -> None:
        self._vector_size = vector_size

    def encode(self, text: str) -> list[float]:
        """Create a deterministic hash-based vector."""
        # Use multiple hash passes to create a vector
        import struct

        text_bytes = text.lower().strip().encode('utf-8')
        vector = []

        for i in range(self._vector_size // SemanticCacheDefaults.EMBEDDING_HASH_BYTES):
            # Mix in position-dependent salt
            salted = text_bytes + struct.pack('<I', i)
            hash_val = int(hashlib.sha256(salted).hexdigest()[:SemanticCacheDefaults.EMBEDDING_HASH_BYTES], SemanticCacheDefaults.EMBEDDING_HASH_BASE)
            # Normalize to [-1, 1]
            vector.append((hash_val / 0xFFFFFFFF) * 2 - 1)

        return vector


class SemanticCacheV2(SemanticCache):
    """Enhanced semantic cache with embedding-based similarity.

    Features:
    1. Embedding-based semantic similarity (when available)
    2. Configurable similarity threshold
    3. LRU eviction with max size limit
    4. TTL-based expiration
    5. Graceful fallback to exact match

    Attributes:
        similarity_threshold: Minimum cosine similarity for cache hit.
        ttl_seconds: Time-to-live for cached entries.
        max_size: Maximum number of cached entries.
    """

    def __init__(
        self,
        similarity_threshold: float = SemanticCacheDefaults.DEFAULT_SIMILARITY_THRESHOLD,
        ttl_seconds: int = SemanticCacheDefaults.DEFAULT_TTL_SECONDS,
        max_size: int = SemanticCacheDefaults.DEFAULT_MAX_SIZE,
        embedding_provider: EmbeddingProvider | None = None,
        lazy_load_model: bool = True,
    ) -> None:
        """Initialize semantic cache V2.

        Args:
            similarity_threshold: Minimum cosine similarity for cache hit.
            ttl_seconds: Time-to-live for cached entries.
            max_size: Maximum number of cached entries.
            embedding_provider: Optional custom embedding provider.
            lazy_load_model: If True, defer model loading until first use.
        """
        super().__init__(
            similarity_threshold=similarity_threshold,
            ttl_seconds=ttl_seconds,
            max_size=max_size,
        )

        self._embedding_threshold = similarity_threshold
        self._embeddings: dict[str, list[float]] = {}
        self._embedding_provider = embedding_provider
        self._lazy_load_model = lazy_load_model
        self._model: EmbeddingProvider | None = None

        if not lazy_load_model:
            self._load_model()

        _log.info(
            f"[SemanticCacheV2] Initialized with threshold={similarity_threshold}, "
            f"max_size={max_size}, lazy_load={lazy_load_model}"
        )

    def _load_model(self) -> None:
        """Load the embedding model."""
        if self._embedding_provider is not None:
            self._model = self._embedding_provider
        elif _HAS_SENTENCE_TRANSFORMERS and _HAS_NUMPY:
            try:
                # Use lightweight model
                self._model = SentenceTransformer('all-MiniLM-L6-v2')
                _log.info("[SemanticCacheV2] Loaded sentence-transformers model")
            except (OSError, ImportError, RuntimeError, ValueError) as e:
                _log.warning(f"[SemanticCacheV2] Failed to load model: {e}")
                self._model = SimpleEmbeddingProvider()
        else:
            _log.info("[SemanticCacheV2] Using simple hash-based embeddings")
            self._model = SimpleEmbeddingProvider()

    def _get_embedding(self, text: str) -> list[float]:
        """Get embedding for text, loading model if needed."""
        if self._model is None:
            self._load_model()

        embedding = self._model.encode(text)

        # Convert numpy array to list if needed
        if _HAS_NUMPY and hasattr(embedding, 'tolist'):
            embedding = embedding.tolist()

        return embedding

    def _cosine_similarity(self, a: list[float], b: list[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        if not _HAS_NUMPY:
            # Pure Python implementation
            dot_product = sum(x * y for x, y in zip(a, b, strict=True))
            norm_a = sum(x * x for x in a) ** 0.5
            norm_b = sum(x * x for x in b) ** 0.5

            if norm_a == 0 or norm_b == 0:
                return 0.0

            return dot_product / (norm_a * norm_b)
        else:
            # NumPy implementation
            a_arr = np.array(a)
            b_arr = np.array(b)
            return np.dot(a_arr, b_arr) / (np.linalg.norm(a_arr) * np.linalg.norm(b_arr))

    def get(self, text: str) -> IntentClassification | None:
        """Get cached classification using semantic similarity.

        Args:
            text: Input text to look up.

        Returns:
            Cached classification if found with sufficient similarity,
            None otherwise.
        """
        now = time.time()

        # First try exact match (fast path)
        exact = super().get(text)
        if exact is not None:
            return exact

        # Semantic similarity search
        if not self._embeddings:
            return None

        query_embedding = self._get_embedding(text)

        best_match = None
        best_score = 0.0

        for key, cached_embedding in self._embeddings.items():
            # Check TTL first
            timestamp = self._timestamps.get(key, 0)
            if now - timestamp >= self._ttl_seconds:
                continue

            # Calculate similarity
            score = self._cosine_similarity(query_embedding, cached_embedding)

            if score > best_score and score >= self._embedding_threshold:
                best_match = key
                best_score = score

        if best_match:
            _log.debug(
                f"[SemanticCacheV2] Semantic hit: '{text[:SemanticCacheDefaults.EMBEDDING_HASH_BYTES]}...' ~ "
                f"'{best_match[:SemanticCacheDefaults.EMBEDDING_DISPLAY_CHARS]}...' (score={best_score:.3f})"
            )
            return self._cache.get(best_match)

        return None

    def set(self, text: str, classification: IntentClassification) -> None:
        """Cache a classification with its embedding.

        Args:
            text: Input text.
            classification: Classification result to cache.
        """
        # Store in parent cache
        super().set(text, classification)

        # Store embedding for semantic search
        try:
            self._embeddings[text] = self._get_embedding(text)
        except (TypeError, ValueError, RuntimeError, OSError) as e:
            _log.warning(f"[SemanticCacheV2] Failed to compute embedding: {e}")

    def get_stats(self) -> dict[str, Any]:
        """Get cache statistics.

        Returns:
            Dictionary with cache metrics.
        """
        return {
            "cache_size": len(self._cache),
            "embedding_count": len(self._embeddings),
            "max_size": self._max_size,
            "ttl_seconds": self._ttl_seconds,
            "similarity_threshold": self._embedding_threshold,
            "has_model": self._model is not None,
            "using_sentence_transformers": (
                isinstance(self._model, SentenceTransformer)
                if _HAS_SENTENCE_TRANSFORMERS else False
            ),
        }
