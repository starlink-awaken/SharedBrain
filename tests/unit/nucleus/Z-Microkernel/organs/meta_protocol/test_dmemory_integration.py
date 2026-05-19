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
# Test Dmemory Integration ≡ Test
# 内涵 ≝ {Test, Dmemory, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDmemoryIntegration)}
# 功能 ⊢ {Test_Dmemory, Dmemory_Integration, Integration_Init}
# =============================================================================

"""
Unit tests for D-Memory integration in Meta-Protocol Engine.

Tests op7_knowledge_first integration with UnifiedMemoryAPI.
"""

from dataclasses import dataclass

import pytest

from nucleus.Z_Microkernel.organs.meta_protocol.operations.op7_knowledge_first import (
    KnowledgeFirstOperation,
)
from organs.D_Memory.organs.unified_memory_api import MemoryItem, QueryResult


@dataclass
class FakeMemoryAPI:
    result: QueryResult | Exception
    calls: list[dict[str, object]]

    def __init__(self, result: QueryResult | Exception) -> None:
        self.result = result
        self.calls = []

    def query_sync(
        self,
        q: str,
        memory_types: list[str] | None = None,
        limit: int = 10,
        timeout: float = 30.0,
    ) -> QueryResult:
        self.calls.append(
            {"q": q, "memory_types": memory_types, "limit": limit, "timeout": timeout}
        )
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


class TestDMemoryIntegration:
    """Test D-Memory UnifiedMemoryAPI integration."""

    @pytest.fixture
    def mock_memory_api(self):
        """Create a fake UnifiedMemoryAPI query_sync surface."""
        return FakeMemoryAPI(
            QueryResult(
                items=[
                    MemoryItem(
                        content="Test knowledge item 1",
                        source="test_source_1",
                        score=0.9,
                        metadata={"kind": "fact"},
                    ),
                    MemoryItem(
                        content="Test knowledge item 2",
                        source="test_source_2",
                        score=0.8,
                        metadata={"kind": "fact"},
                    ),
                ],
                sources=["test_source_1", "test_source_2"],
                total=2,
                elapsed_ms=1.2,
            )
        )

    def test_op7_uses_dmemory_query_sync_contract(self, mock_memory_api):
        """Verify op7 uses UnifiedMemoryAPI.query_sync with the real q contract."""
        config = {"test_mode": True}
        op7 = KnowledgeFirstOperation(config, mock_memory_api)

        result = op7.execute(
            query="test query", knowledge_sources=["source1", "source2"], context={}
        )

        assert result.success
        assert mock_memory_api.calls == [
            {"q": "test query", "memory_types": None, "limit": 10, "timeout": 30.0}
        ]

    def test_op7_filters_by_knowledge_sources(self, mock_memory_api):
        """Verify op7 filters normalized knowledge items by retrieved source id."""
        config = {"test_mode": True}
        op7 = KnowledgeFirstOperation(config, mock_memory_api)

        sources = ["test_source_2"]
        result = op7.execute(query="test query", knowledge_sources=sources, context={})

        assert result.success
        assert result.output_data["knowledge_sources"] == ["test_source_2"]
        assert result.output_data["retrieved_knowledge"] == [
            {
                "content": "Test knowledge item 2",
                "source": "test_source_2",
                "relevance": 0.8,
                "metadata": {"kind": "fact"},
            }
        ]

    def test_op7_tracks_knowledge_sources_in_transparency(self, mock_memory_api):
        """Verify knowledge sources are tracked in transparency annotation."""
        config = {"test_mode": True}
        op7 = KnowledgeFirstOperation(config, mock_memory_api)

        result = op7.execute(query="test query", knowledge_sources=None, context={})

        assert result.success

        # Verify sources in transparency
        assert result.transparency.knowledge_sources == ["test_source_1", "test_source_2"]

    def test_op7_handles_dmemory_unavailable(self):
        """Verify op7 reports non-success when D-Memory is unavailable."""
        config = {"test_mode": True}
        op7 = KnowledgeFirstOperation(config, memory_api=None)

        result = op7.execute(query="test query", knowledge_sources=None, context={})

        assert not result.success
        assert result.output_data == {}
        assert "d-memory" in result.error.lower()

    def test_op7_handles_dmemory_query_failure(self, mock_memory_api):
        """Verify op7 reports non-success when D-Memory query fails."""
        config = {"test_mode": True}
        mock_memory_api.result = Exception("Query failed")

        op7 = KnowledgeFirstOperation(config, mock_memory_api)

        result = op7.execute(query="test query", knowledge_sources=None, context={})

        assert not result.success
        assert result.output_data == {}
        assert "query failed" in result.error.lower()

    def test_op7_handles_async_query_result_as_retrieval_failure(self, mock_memory_api):
        """Verify legacy async query fallbacks are treated as retrieval failure."""
        config = {"test_mode": True}

        async def async_query_result():
            return []

        class LegacyAsyncMemoryAPI:
            def query(self, query: str) -> object:
                assert query == "test query"
                return async_query_result()

        op7 = KnowledgeFirstOperation(config, LegacyAsyncMemoryAPI())

        result = op7.execute(query="test query", knowledge_sources=None, context={})

        assert not result.success
        assert result.output_data == {}
        assert "async" in result.error.lower()

    def test_op7_prefers_query_sync_when_legacy_query_also_exists(self):
        """Verify the sync-first contract wins when both retrieval surfaces exist."""
        config = {"test_mode": True}

        class HybridMemoryAPI:
            def __init__(self) -> None:
                self.query_sync_calls: list[str] = []
                self.query_calls = 0

            def query_sync(
                self,
                q: str,
                memory_types: list[str] | None = None,
                limit: int = 10,
                timeout: float = 30.0,
            ) -> QueryResult:
                self.query_sync_calls.append(q)
                return QueryResult(items=[], sources=[], total=0, elapsed_ms=0.1)

            def query(self, query: str) -> object:
                self.query_calls += 1
                raise AssertionError(f"legacy query surface should not be used for {query!r}")

        memory_api = HybridMemoryAPI()
        op7 = KnowledgeFirstOperation(config, memory_api)

        result = op7.execute(query="test query", knowledge_sources=None, context={})

        assert result.success
        assert memory_api.query_sync_calls == ["test query"]
        assert memory_api.query_calls == 0
