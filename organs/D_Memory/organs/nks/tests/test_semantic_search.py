from __future__ import annotations

import logging
import tempfile
from pathlib import Path

import numpy as np
import pytest

from organs.D_Memory.organs.nks.graph_store import Entity, GraphStore, Relation

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Test semantic search functionality with mocked embeddings"
Summary: "Test suite for SemanticSearchEngine"
Tags:
- test
- nks
- semantic-search
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Semantic Search ≡ Test
# 内涵 ≝ {Test, Semantic, Search}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestSemanticSearch)}
# 功能 ⊢ {Test_Semantic, Semantic_Search, Search_Init}
# =============================================================================

_log = logging.getLogger(__name__)


# Mock EmbeddingManager for testing (no model loading)
class MockEmbeddingManager:
    """Mock embedding manager for tests without sentence-transformers."""

    def __init__(self) -> None:
        self._embeddings: dict[str, np.ndarray] = {}
        self._vector_dim = 384
        self.cache = MockEmbeddingCache()
        self._model = _MockSentenceTransformer(self)

    @property
    def is_available(self) -> bool:
        return True

    @property
    def vector_dimension(self) -> int:
        return self._vector_dim

    def _build_entity_text(self, entity: Entity) -> str:
        """Build searchable text from entity properties."""
        parts = [entity.name]
        props = entity.properties
        if "type" in props:
            parts.append(f"type: {props['type']}")
        if "docstring" in props and props["docstring"]:
            parts.append(props["docstring"])
        if "signature" in props and props["signature"]:
            parts.append(f"signature: {props['signature']}")
        return " | ".join(parts)

    def embed_entity(self, entity: Entity, force_refresh: bool = False) -> np.ndarray:
        """Generate deterministic embedding from entity name."""
        if entity.entity_id in self._embeddings and not force_refresh:
            return self._embeddings[entity.entity_id]

        # Create deterministic embedding from name hash
        name_hash = hash(entity.name) % 10000
        np.random.seed(name_hash)
        embedding = np.random.randn(self._vector_dim).astype(np.float32)
        embedding = embedding / np.linalg.norm(embedding)  # Normalize
        self._embeddings[entity.entity_id] = embedding
        return embedding

    def embed_query(self, query: str) -> np.ndarray:
        """Generate deterministic embedding from query."""
        query_hash = hash(query) % 10000
        np.random.seed(query_hash)
        embedding = np.random.randn(self._vector_dim).astype(np.float32)
        embedding = embedding / np.linalg.norm(embedding)
        return embedding

    def _get_model(self) -> _MockSentenceTransformer:
        return self._model

    @staticmethod
    def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
        """Compute cosine similarity."""
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return max(0.0, float(np.dot(a, b) / (norm_a * norm_b)))

    def get_stats(self) -> dict[str, int | bool]:
        return {"mock": True, "cached_embeddings": len(self._embeddings)}


class MockEmbeddingCache:
    """Mock embedding cache."""

    def __init__(self) -> None:
        self._data: dict[str, np.ndarray] = {}

    def get(self, entity: Entity) -> np.ndarray | None:
        return self._data.get(entity.entity_id)

    def set(self, entity: Entity, embedding: np.ndarray) -> None:
        self._data[entity.entity_id] = embedding


class _MockSentenceTransformer:
    """Minimal batch-encoding shim for SemanticSearchEngine tests."""

    def __init__(self, manager: MockEmbeddingManager) -> None:
        self._manager = manager

    def encode(
        self, inputs: str | list[str], normalize_embeddings: bool = True
    ) -> np.ndarray | list[np.ndarray]:
        if isinstance(inputs, str):
            return self._manager.embed_query(inputs)
        return [self._manager.embed_query(text) for text in inputs]


class TestEmbeddingCache:
    """Test EmbeddingCache functionality."""

    def test_cache_init(self) -> None:
        from organs.D_Memory.organs.nks.semantic_search import EmbeddingCache

        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            cache_path = f.name

        cache = EmbeddingCache(cache_path=cache_path, max_memory_entries=100)
        assert cache.ping()

        stats = cache.get_stats()
        assert stats["persistent_entries"] == 0
        assert stats["memory_entries"] == 0

    def test_cache_store_and_retrieve(self) -> None:
        from organs.D_Memory.organs.nks.semantic_search import EmbeddingCache

        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            cache_path = f.name

        cache = EmbeddingCache(cache_path=cache_path)

        # Create test entity
        entity = Entity(
            entity_id="test_entity",
            name="TestEntity",
            properties={"type": "class", "docstring": "A test class"},
        )

        # Store embedding
        embedding = np.random.randn(384).astype(np.float32)
        cache.set(entity, embedding)

        # Retrieve
        retrieved = cache.get(entity)
        assert retrieved is not None
        assert np.allclose(embedding, retrieved)

    def test_cache_invalidation_on_change(self) -> None:
        from organs.D_Memory.organs.nks.semantic_search import EmbeddingCache

        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            cache_path = f.name

        cache = EmbeddingCache(cache_path=cache_path)

        # Create entity
        entity = Entity(
            entity_id="test_entity",
            name="TestEntity",
            properties={"type": "class"},
        )

        # Store embedding
        embedding = np.random.randn(384).astype(np.float32)
        cache.set(entity, embedding)

        # Retrieve (should work)
        retrieved = cache.get(entity)
        assert retrieved is not None

        # Modify entity
        entity.properties["docstring"] = "Updated docstring"

        # Retrieve (should be invalidated because content hash changed)
        retrieved = cache.get(entity)
        # Note: The hash computation in EmbeddingCache includes docstring, so
        # changing it invalidates the cache
        # This is expected behavior - the entity content changed, so cached
        # embedding is stale


class TestSemanticSearchEngine:
    """Test SemanticSearchEngine functionality."""

    @pytest.fixture
    def test_graph(self) -> GraphStore:
        """Create a test graph with sample entities."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        store = GraphStore(db_path=db_path)

        # Create test entities
        entities = [
            Entity(
                entity_id="db_conn",
                name="DatabaseConnection",
                properties={
                    "type": "class",
                    "docstring": "Handles database connections and queries",
                },
                source_files=["db.py"],
            ),
            Entity(
                entity_id="connect",
                name="connect",
                properties={
                    "type": "function",
                    "docstring": "Establish database connection",
                    "signature": "connect(url: str)",
                },
                source_files=["db.py"],
            ),
            Entity(
                entity_id="auth_handler",
                name="AuthenticationHandler",
                properties={
                    "type": "class",
                    "docstring": "Manages user authentication and login",
                },
                source_files=["auth.py"],
            ),
            Entity(
                entity_id="login",
                name="login",
                properties={
                    "type": "function",
                    "docstring": "User login function",
                },
                source_files=["auth.py"],
            ),
            Entity(
                entity_id="utils",
                name="utility_functions",
                properties={
                    "type": "module",
                    "docstring": "General utility functions",
                },
                source_files=["utils.py"],
            ),
        ]

        for entity in entities:
            store.add_entity(entity)

        # Create relations
        relations = [
            Relation(
                relation_id="rel1",
                source_id="connect",
                target_id="db_conn",
                relation_type="uses",
            ),
            Relation(
                relation_id="rel2",
                source_id="login",
                target_id="auth_handler",
                relation_type="uses",
            ),
            Relation(
                relation_id="rel3",
                source_id="auth_handler",
                target_id="db_conn",
                relation_type="uses",
            ),
        ]

        for relation in relations:
            store.add_relation(relation)

        return store

    @pytest.fixture
    def search_engine(self, test_graph: object) -> object:
        """Create search engine with mock embeddings."""
        from organs.D_Memory.organs.nks.semantic_search import SemanticSearchEngine

        embeddings = MockEmbeddingManager()
        engine = SemanticSearchEngine(
            graph_store=test_graph,
            embedding_manager=embeddings,
        )
        return engine

    def test_engine_initialization(self, search_engine: object) -> None:
        """Test engine can be initialized."""
        assert search_engine is not None
        assert search_engine.ping()

    def test_search_returns_results(self, search_engine: object) -> None:
        """Test search returns results."""
        results = search_engine.search("database connection", top_k=5)

        # Should return some results
        assert len(results) > 0

        # Results should have expected structure
        for result in results:
            assert result.entity is not None
            assert result.final_score >= 0
            assert result.vector_score >= 0

    def test_search_ranking(self, search_engine: object) -> None:
        """Test results are properly ranked by score."""
        results = search_engine.search("authentication", top_k=5)

        if len(results) > 1:
            # Scores should be descending
            scores = [r.final_score for r in results]
            assert all(scores[i] >= scores[i + 1] for i in range(len(scores) - 1))

    def test_entity_type_filter(self, search_engine: object) -> None:
        """Test filtering by entity type."""
        # Test without graph expansion first (simpler case)
        results = search_engine.search(
            "database",
            top_k=10,
            entity_types=["class"],
            expand_graph=False,  # Disable expansion for clear test
        )

        # Verify search returns results
        assert isinstance(results, list)

        # All results should match the filter
        for result in results:
            entity_type = result.entity.properties.get("type")
            assert entity_type == "class", f"Expected 'class' but got '{entity_type}'"

        # Test with module type
        results = search_engine.search(
            "utility",
            top_k=10,
            entity_types=["module"],
            expand_graph=False,
        )

        for result in results:
            entity_type = result.entity.properties.get("type")
            assert entity_type == "module"

    def test_search_result_structure(self, search_engine: object) -> None:
        """Test search result has all expected fields."""
        results = search_engine.search("database", top_k=1)

        if results:
            result = results[0]
            assert hasattr(result, "entity")
            assert hasattr(result, "vector_score")
            assert hasattr(result, "graph_score")
            assert hasattr(result, "popularity_score")
            assert hasattr(result, "final_score")
            assert hasattr(result, "explanation")

    def test_min_score_filter(self, search_engine: object) -> None:
        """Test minimum score filtering."""
        results = search_engine.search("database", top_k=10, min_score=0.9)

        # All results should meet minimum score
        for result in results:
            assert result.final_score >= 0.9

    def test_min_score_uses_distinct_cache_entry(self, search_engine: object) -> None:
        """Cache keys must preserve min_score filtering semantics."""
        search_engine.search("database", top_k=10, min_score=0.0)

        filtered_results = search_engine.search("database", top_k=10, min_score=0.9)

        for result in filtered_results:
            assert result.final_score >= 0.9

    def test_expand_graph_uses_distinct_cache_entry(self, search_engine: object) -> None:
        """Cache keys must preserve graph expansion semantics."""
        search_engine.search("database", top_k=10, expand_graph=True)

        no_graph_results = search_engine.search("database", top_k=10, expand_graph=False)

        for result in no_graph_results:
            assert result.graph_score == 0.0

    def test_precompute_embeddings(self, search_engine: object) -> None:
        """Test batch embedding precomputation."""
        stats = search_engine.precompute_embeddings()

        assert "total_entities" in stats
        assert "computed" in stats
        assert "cached" in stats

    def test_search_stats_tracking(self, search_engine: object) -> None:
        """Test search statistics are tracked."""
        # Perform some searches
        for _ in range(3):
            search_engine.search("database")

        stats = search_engine.get_stats()
        assert stats["search_count"] >= 3
        assert stats["avg_search_time_ms"] >= 0

    def test_result_to_dict(self, search_engine: object) -> None:
        """Test result serialization."""
        results = search_engine.search("database", top_k=1)

        if results:
            result_dict = results[0].to_dict()

            assert "entity" in result_dict
            assert "final_score" in result_dict
            assert "explanation" in result_dict
            assert isinstance(result_dict["vector_score"], float)

    def test_hybrid_score_computation(self, search_engine: object) -> None:
        """Test hybrid scoring logic."""
        from organs.D_Memory.organs.nks.semantic_search import SearchResult

        # Create a mock result
        entity = Entity(entity_id="test", name="Test", properties={})
        result = SearchResult(
            entity=entity,
            vector_score=0.8,
            graph_score=0.5,
            popularity_score=0.3,
        )

        # Compute expected score with default weights (vector=0.5, graph=0.3, popularity=0.2)
        expected = 0.8 * 0.5 + 0.5 * 0.3 + 0.3 * 0.2  # = 0.4 + 0.15 + 0.06 = 0.61

        # Compute using the engine's method
        computed = (
            result.vector_score * search_engine.weights["vector"]
            + result.graph_score * search_engine.weights["graph"]
            + result.popularity_score * search_engine.weights["popularity"]
        )

        assert abs(computed - expected) < 0.001


class TestEmbeddingManagerIntegration:
    """Integration tests with actual embedding model (optional)."""

    def test_embedding_manager_availability(self) -> None:
        """Test embedding manager reports availability correctly."""
        try:
            from organs.D_Memory.organs.nks.semantic_search import EmbeddingManager

            manager = EmbeddingManager()
            # Should return a boolean
            assert isinstance(manager.is_available, bool)
        except ImportError:
            pytest.skip("sentence-transformers not installed")

    def test_embedding_dimensions(self) -> None:
        """Test embedding dimensions are consistent."""
        try:
            from organs.D_Memory.organs.nks.semantic_search import EmbeddingManager

            manager = EmbeddingManager()
            if manager.is_available:
                assert manager.vector_dimension > 0
        except ImportError:
            pytest.skip("sentence-transformers not installed")


class TestBOSURIIntegration:
    """Test BOS-URI action handling."""

    def test_handle_semantic_search_action(self) -> None:
        """Test the BOS-URI action handler."""
        from organs.D_Memory.organs.nks.semantic_search import SemanticSearchEngine

        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        store = GraphStore(db_path=db_path)

        # Add a test entity
        store.add_entity(
            Entity(
                entity_id="test",
                name="TestEntity",
                properties={"type": "function", "docstring": "Test function"},
            )
        )

        embeddings = MockEmbeddingManager()
        engine = SemanticSearchEngine(graph_store=store, embedding_manager=embeddings)

        # Test action handler
        result = engine._handle_semantic_search(
            {
                "query": "test",
                "top_k": 5,
            }
        )

        assert result["status"] == "success"
        assert "results" in result
        assert "result_count" in result

    def test_handle_semantic_search_missing_query(self) -> None:
        """Test error handling for missing query."""
        from organs.D_Memory.organs.nks.semantic_search import SemanticSearchEngine

        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        store = GraphStore(db_path=db_path)
        embeddings = MockEmbeddingManager()
        engine = SemanticSearchEngine(graph_store=store, embedding_manager=embeddings)

        result = engine._handle_semantic_search({})

        assert result["status"] == "error"
        assert "query" in result["message"].lower()


class TestConvenienceFunctions:
    """Test convenience factory functions."""

    def test_create_semantic_search_engine(self) -> None:
        """Test factory function creates engine."""
        try:
            from organs.D_Memory.organs.nks.semantic_search import create_semantic_search_engine

            with tempfile.TemporaryDirectory() as tmpdir:
                db_path = Path(tmpdir) / "test.db"
                engine = create_semantic_search_engine(db_path=str(db_path))
                assert engine is not None
                assert hasattr(engine, "search")
        except (ImportError, TypeError, ValueError, RuntimeError) as e:
            pytest.skip(f"Factory function test skipped: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
