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
# Test Knowledge Query Service Semantic Search ≡ Test
# 内涵 ≝ {Test, Knowledge, Query, Service, Semantic, Search}
# 外延 ≝ {e | e ∈ D-KnowledgeIntegration ∧ implements(e, TestKnowledgeQueryServiceSemanticSearch)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Query, Query_Init}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: test
# status: active
# ---
"""
Service-level regression tests for hybrid semantic search behavior.
"""


from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from organs.D_KnowledgeIntegration.services import knowledge_query_service as service_module


class _VectorFirstEmbeddingEngine:
    """Embedding stub that makes one candidate strongly similar to the query."""

    def get_embedding(self, text: str) -> np.ndarray | None:
        embeddings = {
            "smart retrieval": np.array([1.0, 0.0]),
            "Vector search retrieves meaning": np.array([1.0, 0.0]),
            "Keyword fallback only": np.array([0.0, 1.0]),
        }
        return embeddings.get(text)


class _NoMatchEmbeddingEngine:
    """Embedding stub that succeeds but produces no semantic hit."""

    def get_embedding(self, text: str) -> np.ndarray | None:
        embeddings = {
            "smart retrieval": np.array([1.0, 0.0]),
            "Keyword fallback only": np.array([0.0, 1.0]),
        }
        return embeddings.get(text)


class _FailingQueryEmbeddingEngine:
    """Embedding stub that fails on the query vectorization step."""

    def get_embedding(self, text: str) -> np.ndarray | None:
        if text == "smart retrieval":
            raise RuntimeError("embedding boom")
        return np.array([1.0, 0.0])


def _make_keyword_factgraph(rows: list[dict]) -> MagicMock:
    cursor = MagicMock()
    cursor.fetchall.return_value = rows

    connection = MagicMock()
    connection.execute.return_value = cursor

    factgraph = MagicMock()
    factgraph._get_connection.return_value = connection
    factgraph.fts_search.side_effect = RuntimeError("fts unavailable in keyword fallback fixture")
    return factgraph


@pytest.mark.asyncio
async def test_semantic_search_prefers_embedding_results_when_available() -> None:
    factgraph = MagicMock()
    factgraph.query.return_value = [
        {
            "sub": "Vector",
            "pred": "search",
            "obj": "retrieves meaning",
            "timestamp": "2026-03-23T00:00:00+00:00",
            "source_node_id": "vector-source",
        },
        {
            "sub": "Keyword",
            "pred": "fallback",
            "obj": "only",
            "timestamp": "2026-03-23T00:00:00+00:00",
            "source_node_id": "keyword-source",
        },
    ]
    factgraph._get_connection.side_effect = AssertionError("keyword fallback should not run")

    with (
        patch.object(service_module, "HAS_VECTOR_ADAPTER", False),
        patch.object(service_module, "VectorSearchAdapter", None),
        patch.object(service_module, "HAS_EMBEDDING", True),
        patch.object(service_module, "EmbeddingEngine", _VectorFirstEmbeddingEngine),
    ):
        service = service_module.KnowledgeQueryService(factgraph)

    results = await service.semantic_search("smart retrieval")

    assert [(triple.subject, triple.predicate, triple.obj) for triple in results] == [
        ("Vector", "search", "retrieves meaning")
    ]
    assert results[0].metadata["source"] == "vector-source"
    assert results[0].metadata["similarity"] == pytest.approx(1.0)


@pytest.mark.asyncio
async def test_semantic_search_uses_keyword_fallback_when_embeddings_unavailable() -> None:
    factgraph = _make_keyword_factgraph(
        [
            {
                "sub": "Keyword",
                "pred": "fallback",
                "obj": "works",
                "timestamp": "2026-03-23T00:00:00+00:00",
                "source_node_id": "keyword-source",
            }
        ]
    )
    factgraph.query.side_effect = AssertionError("vector search should not run")

    with (
        patch.object(service_module, "HAS_VECTOR_ADAPTER", False),
        patch.object(service_module, "VectorSearchAdapter", None),
        patch.object(service_module, "HAS_EMBEDDING", False),
        patch.object(service_module, "EmbeddingEngine", None),
    ):
        service = service_module.KnowledgeQueryService(factgraph)

    results = await service.semantic_search("keyword fallback", limit=5)

    assert [(triple.subject, triple.predicate, triple.obj) for triple in results] == [
        ("Keyword", "fallback", "works")
    ]
    factgraph._get_connection.assert_called_once()


@pytest.mark.asyncio
async def test_semantic_search_falls_back_when_query_embedding_raises() -> None:
    factgraph = _make_keyword_factgraph(
        [
            {
                "sub": "Keyword",
                "pred": "fallback",
                "obj": "works",
                "timestamp": "2026-03-23T00:00:00+00:00",
                "source_node_id": "keyword-source",
            }
        ]
    )

    with (
        patch.object(service_module, "HAS_VECTOR_ADAPTER", False),
        patch.object(service_module, "VectorSearchAdapter", None),
        patch.object(service_module, "HAS_EMBEDDING", True),
        patch.object(service_module, "EmbeddingEngine", _FailingQueryEmbeddingEngine),
    ):
        service = service_module.KnowledgeQueryService(factgraph)

    results = await service.semantic_search("smart retrieval", limit=5)

    assert [(triple.subject, triple.predicate, triple.obj) for triple in results] == [
        ("Keyword", "fallback", "works")
    ]
    factgraph._get_connection.assert_called_once()


@pytest.mark.asyncio
async def test_semantic_search_does_not_fallback_when_vector_search_has_no_matches() -> None:
    factgraph = MagicMock()
    factgraph.query.return_value = [
        {
            "sub": "Keyword",
            "pred": "fallback",
            "obj": "only",
            "timestamp": "2026-03-23T00:00:00+00:00",
            "source_node_id": "keyword-source",
        }
    ]
    factgraph._get_connection.side_effect = AssertionError(
        "keyword fallback should not run after a successful vector search"
    )

    with (
        patch.object(service_module, "HAS_VECTOR_ADAPTER", False),
        patch.object(service_module, "VectorSearchAdapter", None),
        patch.object(service_module, "HAS_EMBEDDING", True),
        patch.object(service_module, "EmbeddingEngine", _NoMatchEmbeddingEngine),
    ):
        service = service_module.KnowledgeQueryService(factgraph)

    results = await service.semantic_search("smart retrieval", limit=5)

    assert results == []
