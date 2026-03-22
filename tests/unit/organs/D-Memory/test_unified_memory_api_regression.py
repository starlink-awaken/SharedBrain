from __future__ import annotations

from unittest.mock import MagicMock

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
