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
# Test Unified Memory Api Regression ≡ Test
# 内涵 ≝ {Test, Unified, Memory, Api, Regression}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestUnifiedMemoryApiRegression)}
# 功能 ⊢ {Test_Unified, Unified_Memory, Memory_Init}
# =============================================================================


from unittest.mock import AsyncMock, MagicMock

import pytest

from organs.D_Memory.organs.unified_memory_api import MemoryItem, QueryResult, UnifiedMemoryAPI


def _make_holo(items: list[dict[str, object]]) -> MagicMock:
    holo = MagicMock()
    holo.keyword_search.return_value = items
    return holo


@pytest.mark.asyncio
async def test_unified_memory_api_public_surface_and_basic_query() -> None:
    holo = _make_holo([{"content": "memory result", "score": 0.8}])
    api = UnifiedMemoryAPI(holo_memory=holo)

    result = await api.query("memory")

    assert isinstance(result, QueryResult)
    assert result.total == 1
    assert result.sources == ["holo"]
    assert result.items == [
        MemoryItem(
            content="memory result",
            source="holo",
            score=0.8,
            metadata={"content": "memory result", "score": 0.8},
        )
    ]


@pytest.mark.asyncio
async def test_handle_write_rejects_missing_key() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_write({"key": "", "value": "x"})  # noqa: SLF001

    assert result["status"] == "error"


@pytest.mark.asyncio
async def test_handle_write_rejects_non_string_key_and_value() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_write({"key": 1, "value": object()})  # noqa: SLF001

    assert result["status"] == "error"


@pytest.mark.asyncio
async def test_handle_write_rejects_non_numeric_importance() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_write(  # noqa: SLF001
        {"key": "k", "value": "v", "importance": "high"}
    )

    assert result["status"] == "error"


@pytest.mark.asyncio
async def test_handle_write_rejects_non_numeric_ttl() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_write(  # noqa: SLF001
        {"key": "k", "value": "v", "ttl": "forever"}
    )

    assert result["status"] == "error"


@pytest.mark.asyncio
async def test_handle_write_rejects_non_boolean_sacred() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_write(  # noqa: SLF001
        {"key": "k", "value": "v", "sacred": "yes"}
    )

    assert result["status"] == "error"


@pytest.mark.asyncio
async def test_handle_write_rejects_non_string_tags() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_write(  # noqa: SLF001
        {"key": "k", "value": "v", "tags": ["ok", 2]}
    )

    assert result["status"] == "error"


@pytest.mark.asyncio
@pytest.mark.parametrize("importance", [float("nan"), float("inf"), -0.1, 1.1])
async def test_handle_write_rejects_invalid_importance(importance: float) -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_write(  # noqa: SLF001
        {"key": "k", "value": "v", "importance": importance}
    )

    assert result["status"] == "error"


@pytest.mark.asyncio
@pytest.mark.parametrize("ttl", [float("nan"), float("inf"), -1.0, 0.0])
async def test_handle_write_rejects_invalid_ttl(ttl: float) -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_write({"key": "k", "value": "v", "ttl": ttl})  # noqa: SLF001

    assert result["status"] == "error"


@pytest.mark.asyncio
async def test_handle_query_rejects_missing_query() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_query({"q": ""})  # noqa: SLF001

    assert result["status"] == "error"


@pytest.mark.asyncio
async def test_handle_query_rejects_non_string_query() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_query({"q": 123})  # noqa: SLF001

    assert result["status"] == "error"


@pytest.mark.asyncio
async def test_handle_query_rejects_whitespace_query() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_query({"q": "   "})  # noqa: SLF001

    assert result["status"] == "error"


@pytest.mark.asyncio
@pytest.mark.parametrize("limit", ["10", True, 0, -1])
async def test_handle_query_rejects_invalid_limit(limit: object) -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_query({"q": "ok", "limit": limit})  # noqa: SLF001

    assert result["status"] == "error"


@pytest.mark.asyncio
async def test_handle_query_rejects_invalid_memory_types() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_query(  # noqa: SLF001
        {"q": "ok", "memory_types": ["holo", "unknown", 1]}
    )

    assert result["status"] == "error"


@pytest.mark.asyncio
async def test_handle_forget_rejects_non_string_key() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)
    api.forget = AsyncMock(return_value=True)  # type: ignore[method-assign]

    result = await api._handle_forget({"key": 123})  # noqa: SLF001

    assert result["status"] == "error"
    api.forget.assert_not_awaited()


@pytest.mark.asyncio
async def test_handle_resolve_normalizes_conflict_key_before_store_and_forget() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)
    api.store = AsyncMock()  # type: ignore[method-assign]
    api.forget = AsyncMock(return_value=True)  # type: ignore[method-assign]

    result = await api._handle_resolve(  # noqa: SLF001
        {"key": "conflict:key", "winner_value": "final", "reason": "manual"}
    )

    assert result["status"] == "success"
    api.store.assert_awaited_once_with("key", "final", importance=1.0, sacred=True)
    api.forget.assert_awaited_once_with("conflict:key")


@pytest.mark.asyncio
async def test_handle_resolve_rejects_non_string_key_and_winner_value() -> None:
    api = UnifiedMemoryAPI(holo_memory=None)

    result = await api._handle_resolve(  # noqa: SLF001
        {"key": 42, "winner_value": 7, "reason": "manual"}
    )

    assert result["status"] == "error"
