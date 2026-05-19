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
# Test Vector Sync ≡ Test
# 内涵 ≝ {Test, Vector, Sync}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVectorSync)}
# 功能 ⊢ {Test_Vector, Vector_Sync, Sync_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: unit
# status: active
# ---

from dataclasses import dataclass, field
from typing import Any

import pytest

from organs.D_Harvest.integration.vector_sync import VectorSyncManager, VectorSyncResult


class UnsupportedVectorSyncError(RuntimeError):
    """Custom exception proving unsupported vector-sync errors propagate."""


class UnsupportedVectorDbError(OSError):
    """Custom exception proving unsupported vector-db errors propagate."""


@dataclass
class _KnowledgeStoreStub:
    items: list[dict[str, Any]] = field(default_factory=list)
    export_error: BaseException | None = None
    mark_error: BaseException | None = None
    export_calls: list[tuple[int, bool]] = field(default_factory=list)
    marked_item_ids: list[list[int]] = field(default_factory=list)

    async def export_for_embedding(
        self,
        *,
        limit: int,
        unsynced_only: bool,
    ) -> list[dict[str, Any]]:
        self.export_calls.append((limit, unsynced_only))
        if self.export_error is not None:
            raise self.export_error
        return list(self.items)

    async def mark_vector_synced(self, item_ids: list[int]) -> int:
        self.marked_item_ids.append(list(item_ids))
        if self.mark_error is not None:
            raise self.mark_error
        return len(item_ids)


@dataclass
class _EmbeddingProviderStub:
    embeddings: list[list[float]] = field(default_factory=list)
    error: BaseException | None = None
    calls: list[list[str]] = field(default_factory=list)
    dimension: int = 3

    async def embed(self, texts: list[str]) -> list[list[float]]:
        self.calls.append(list(texts))
        if self.error is not None:
            raise self.error
        if self.embeddings:
            return [list(embedding) for embedding in self.embeddings]
        return [[float(index)] * self.dimension for index, _ in enumerate(texts, start=1)]


@dataclass
class _VectorDbStub:
    upsert_error: BaseException | None = None
    query_error: BaseException | None = None
    query_result: list[dict[str, Any]] = field(default_factory=list)
    upsert_calls: list[list[dict[str, Any]]] = field(default_factory=list)
    query_calls: list[dict[str, Any]] = field(default_factory=list)

    async def upsert(self, vectors: list[dict[str, Any]]) -> None:
        self.upsert_calls.append(vectors)
        if self.upsert_error is not None:
            raise self.upsert_error

    async def query(
        self,
        *,
        vector: list[float],
        top_k: int,
        filter: dict[str, Any],
    ) -> list[dict[str, Any]]:
        self.query_calls.append(
            {
                "vector": list(vector),
                "top_k": top_k,
                "filter": filter,
            }
        )
        if self.query_error is not None:
            raise self.query_error
        return list(self.query_result)


def _make_item(item_id: int, *, quality_score: float = 0.9) -> dict[str, Any]:
    return {
        "id": item_id,
        "title": f"Title {item_id}",
        "body": f"Body {item_id}",
        "uri": f"bos://docs/knowledge/{item_id}",
        "quality_score": quality_score,
        "harvested_at": "2025-01-01T00:00:00Z",
    }


def _make_embeddings(count: int) -> list[list[float]]:
    return [[float(index), float(index) + 0.5] for index in range(1, count + 1)]


@pytest.mark.asyncio
async def test_sync_pending_items_returns_failed_result_for_supported_export_errors() -> None:
    store = _KnowledgeStoreStub(export_error=OSError("export failed"))
    provider = _EmbeddingProviderStub()
    manager = VectorSyncManager(knowledge_store=store, embedding_provider=provider)

    result = await manager.sync_pending_items(limit=5)

    assert result.success is False
    assert result.synced_count == 0
    assert result.failed_count == 0
    assert result.errors == ["export failed"]
    assert store.export_calls == [(5, True)]
    assert provider.calls == []
    stats = manager.get_stats()
    assert stats["total_synced"] == 0
    assert stats["total_failed"] == 0
    assert stats["last_sync_at"] is not None


@pytest.mark.asyncio
async def test_sync_pending_items_marks_aggregate_failure_when_any_batch_fails() -> None:
    items = [_make_item(1), _make_item(2), _make_item(3)]
    store = _KnowledgeStoreStub(items=items)
    manager = VectorSyncManager(
        knowledge_store=store,
        embedding_provider=_EmbeddingProviderStub(),
        batch_size=2,
    )
    batch_calls: list[list[int]] = []

    async def fake_sync_batch(batch: list[dict[str, Any]]) -> VectorSyncResult:
        batch_ids = [item["id"] for item in batch]
        batch_calls.append(batch_ids)
        if batch_ids == [1, 2]:
            return VectorSyncResult(success=True, synced_count=2)
        return VectorSyncResult(
            success=False,
            failed_count=1,
            errors=["Batch sync failed: embed failed"],
        )

    manager._sync_batch = fake_sync_batch  # type: ignore[method-assign]

    result = await manager.sync_pending_items()

    assert batch_calls == [[1, 2], [3]]
    assert result.success is False
    assert result.synced_count == 2
    assert result.failed_count == 1
    assert result.skipped_count == 0
    assert result.errors == ["Batch sync failed: embed failed"]
    stats = manager.get_stats()
    assert stats["total_synced"] == 2
    assert stats["total_failed"] == 1
    assert stats["last_sync_at"] is not None


@pytest.mark.asyncio
async def test_sync_pending_items_propagates_unsupported_export_errors() -> None:
    store = _KnowledgeStoreStub(
        export_error=UnsupportedVectorSyncError("unsupported export failure")
    )
    manager = VectorSyncManager(
        knowledge_store=store,
        embedding_provider=_EmbeddingProviderStub(),
    )

    with pytest.raises(
        UnsupportedVectorSyncError,
        match="unsupported export failure",
    ):
        await manager.sync_pending_items()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("provider_error", "mark_error", "expected_error"),
    [
        (RuntimeError("embed failed"), None, "Batch sync failed: embed failed"),
        (None, OSError("mark failed"), "Batch sync failed: mark failed"),
    ],
    ids=["embed-runtime-error", "mark-oserror"],
)
async def test_sync_batch_degrades_for_supported_provider_and_store_errors(
    provider_error: BaseException | None,
    mark_error: BaseException | None,
    expected_error: str,
) -> None:
    items = [_make_item(1), _make_item(2)]
    store = _KnowledgeStoreStub(items=items, mark_error=mark_error)
    provider = _EmbeddingProviderStub(
        embeddings=_make_embeddings(len(items)),
        error=provider_error,
    )
    manager = VectorSyncManager(knowledge_store=store, embedding_provider=provider)

    result = await manager._sync_batch(items)

    assert result.success is False
    assert result.synced_count == 0
    assert result.failed_count == len(items)
    assert result.errors == [expected_error]
    if provider_error is not None:
        assert store.marked_item_ids == []
    else:
        assert store.marked_item_ids == [[1, 2]]


@pytest.mark.asyncio
@pytest.mark.parametrize("failure_stage", ["embed", "mark"], ids=["embed", "mark"])
async def test_sync_batch_propagates_unsupported_custom_errors(
    failure_stage: str,
) -> None:
    items = [_make_item(1), _make_item(2)]
    error = UnsupportedVectorSyncError("unsupported batch failure")
    store = _KnowledgeStoreStub(
        items=items,
        mark_error=error if failure_stage == "mark" else None,
    )
    provider = _EmbeddingProviderStub(
        embeddings=_make_embeddings(len(items)),
        error=error if failure_stage == "embed" else None,
    )
    manager = VectorSyncManager(knowledge_store=store, embedding_provider=provider)

    with pytest.raises(UnsupportedVectorSyncError, match="unsupported batch failure"):
        await manager._sync_batch(items)


@pytest.mark.asyncio
async def test_sync_batch_continues_when_vector_db_upsert_hits_supported_error() -> None:
    items = [_make_item(1), _make_item(2)]
    store = _KnowledgeStoreStub(items=items)
    provider = _EmbeddingProviderStub(embeddings=_make_embeddings(len(items)))
    vector_db = _VectorDbStub(upsert_error=OSError("upsert failed"))
    manager = VectorSyncManager(
        knowledge_store=store,
        embedding_provider=provider,
        vector_db=vector_db,
    )

    result = await manager._sync_batch(items)

    assert result.success is True
    assert result.synced_count == len(items)
    assert result.failed_count == 0
    assert result.errors == []
    assert len(vector_db.upsert_calls) == 1
    assert store.marked_item_ids == [[1, 2]]


@pytest.mark.asyncio
async def test_sync_batch_propagates_unsupported_custom_vector_db_errors() -> None:
    items = [_make_item(1)]
    manager = VectorSyncManager(
        knowledge_store=_KnowledgeStoreStub(items=items),
        embedding_provider=_EmbeddingProviderStub(embeddings=_make_embeddings(len(items))),
        vector_db=_VectorDbStub(
            upsert_error=UnsupportedVectorDbError("unsupported upsert failure")
        ),
    )

    with pytest.raises(UnsupportedVectorDbError, match="unsupported upsert failure"):
        await manager._sync_batch(items)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("provider_error", "query_error"),
    [
        (RuntimeError("query embedding failed"), None),
        (None, OSError("query failed")),
    ],
    ids=["embed-runtime-error", "query-oserror"],
)
async def test_search_similar_returns_empty_for_supported_errors(
    provider_error: BaseException | None,
    query_error: BaseException | None,
) -> None:
    provider = _EmbeddingProviderStub(
        embeddings=_make_embeddings(1),
        error=provider_error,
    )
    vector_db = _VectorDbStub(
        query_error=query_error,
        query_result=[{"id": "knowledge_1", "score": 0.95}],
    )
    manager = VectorSyncManager(
        knowledge_store=_KnowledgeStoreStub(),
        embedding_provider=provider,
        vector_db=vector_db,
    )

    results = await manager.search_similar("hello", top_k=4, min_score=0.8)

    assert results == []
    if provider_error is not None:
        assert vector_db.query_calls == []
    else:
        assert len(vector_db.query_calls) == 1
        assert vector_db.query_calls[0]["top_k"] == 4
        assert vector_db.query_calls[0]["filter"] == {"score": {"$gte": 0.8}}


@pytest.mark.asyncio
@pytest.mark.parametrize("failure_stage", ["embed", "query"], ids=["embed", "query"])
async def test_search_similar_propagates_unsupported_custom_errors(
    failure_stage: str,
) -> None:
    provider_error: BaseException | None = None
    query_error: BaseException | None = None
    if failure_stage == "embed":
        provider_error = UnsupportedVectorSyncError("unsupported search failure")
    else:
        query_error = UnsupportedVectorDbError("unsupported search failure")

    manager = VectorSyncManager(
        knowledge_store=_KnowledgeStoreStub(),
        embedding_provider=_EmbeddingProviderStub(
            embeddings=_make_embeddings(1),
            error=provider_error,
        ),
        vector_db=_VectorDbStub(query_error=query_error),
    )

    expected_error = (
        UnsupportedVectorSyncError if failure_stage == "embed" else UnsupportedVectorDbError
    )
    with pytest.raises(expected_error, match="unsupported search failure"):
        await manager.search_similar("hello")
