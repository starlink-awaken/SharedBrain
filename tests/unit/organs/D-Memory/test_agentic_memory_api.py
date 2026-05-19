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
# Test Agentic Memory Api ≡ Test
# 内涵 ≝ {Test, Agentic, Memory, Api}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestAgenticMemoryApi)}
# 功能 ⊢ {Test_Agentic, Agentic_Memory, Memory_Init}
# =============================================================================


from unittest.mock import MagicMock

import pytest

from organs.D_Memory.organs.unified_memory_api import UnifiedMemoryAPI


@pytest.fixture
def mock_holo():
    m = MagicMock()
    m.write = MagicMock()
    m.forget = MagicMock(return_value=True)
    m.consolidate = MagicMock(return_value=True)
    m.consolidate_to_ltm = MagicMock()
    return m


@pytest.fixture
def mock_fact():
    m = MagicMock()
    m.add_fact = MagicMock(return_value="fact-id")
    return m


@pytest.fixture
def api(mock_holo, mock_fact):
    return UnifiedMemoryAPI(holo_memory=mock_holo, fact_graph=mock_fact)


@pytest.mark.asyncio
async def test_api_store_fragment(api, mock_holo):
    await api.store("k1", "some data", importance=0.8, tags=["test"])
    mock_holo.write.assert_called_once_with(
        key="k1", value="some data", importance=0.8, tags=["test"], ttl=3600.0, sacred=False
    )


@pytest.mark.asyncio
async def test_api_forget_fragment(api, mock_holo):
    res = await api.forget("k1")
    assert res is True
    mock_holo.forget.assert_called_once_with("k1")


@pytest.mark.asyncio
async def test_api_update_fragment(api, mock_holo):
    # Update is essentially write in HoloMemory (upsert)
    await api.update("k1", "new data")
    mock_holo.write.assert_called_with(
        key="k1", value="new data", importance=0.5, tags=None, ttl=3600.0, sacred=False
    )


@pytest.mark.asyncio
async def test_api_consolidate(api, mock_holo):
    await api.consolidate("k1")
    mock_holo.consolidate.assert_called_once_with("k1")


@pytest.mark.asyncio
async def test_api_consolidate_all(api, mock_holo):
    await api.consolidate_all()
    mock_holo.consolidate_to_ltm.assert_called_once()
