"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""

from __future__ import annotations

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

from unittest.mock import Mock

import pytest

from nucleus.Z_Microkernel.organs.meta_protocol.operations.op7_knowledge_first import (
    KnowledgeFirstOperation,
)


class TestDMemoryIntegration:
    """Test D-Memory UnifiedMemoryAPI integration."""

    @pytest.fixture
    def mock_memory_api(self):
        """Create mock UnifiedMemoryAPI."""
        mock_api = Mock()
        mock_api.query = Mock(
            return_value=[
                {"content": "Test knowledge item 1", "source": "test_source_1", "relevance": 0.9},
                {"content": "Test knowledge item 2", "source": "test_source_2", "relevance": 0.8},
            ]
        )
        return mock_api

    def test_op7_uses_dmemory_hybrid_query(self, mock_memory_api):
        """Verify op7 uses D-Memory's hybrid query mode."""
        config = Mock()
        op7 = KnowledgeFirstOperation(config, mock_memory_api)

        result = op7.execute(
            query="test query", knowledge_sources=["source1", "source2"], context={}
        )

        assert result.success

        # Verify hybrid mode was used
        mock_memory_api.query.assert_called_once()
        call_args = mock_memory_api.query.call_args
        assert call_args[1]["mode"] == "hybrid"
        assert call_args[1]["query"] == "test query"

    def test_op7_filters_by_knowledge_sources(self, mock_memory_api):
        """Verify op7 applies source filters when provided."""
        config = Mock()
        op7 = KnowledgeFirstOperation(config, mock_memory_api)

        sources = ["source1", "source2"]
        result = op7.execute(query="test query", knowledge_sources=sources, context={})

        assert result.success

        # Verify filters were applied
        call_args = mock_memory_api.query.call_args
        assert call_args[1]["filters"] == {"sources": sources}

    def test_op7_tracks_knowledge_sources_in_transparency(self, mock_memory_api):
        """Verify knowledge sources are tracked in transparency annotation."""
        config = Mock()
        op7 = KnowledgeFirstOperation(config, mock_memory_api)

        result = op7.execute(query="test query", knowledge_sources=None, context={})

        assert result.success

        # Verify sources in transparency
        assert result.transparency.knowledge_sources == ["test_source_1", "test_source_2"]

    def test_op7_handles_dmemory_unavailable(self):
        """Verify op7 reports non-success when D-Memory is unavailable."""
        config = Mock()
        op7 = KnowledgeFirstOperation(config, memory_api=None)

        result = op7.execute(query="test query", knowledge_sources=None, context={})

        assert not result.success
        assert result.output_data == {}
        assert "d-memory" in result.error.lower()

    def test_op7_handles_dmemory_query_failure(self, mock_memory_api):
        """Verify op7 reports non-success when D-Memory query fails."""
        config = Mock()
        mock_memory_api.query = Mock(side_effect=Exception("Query failed"))

        op7 = KnowledgeFirstOperation(config, mock_memory_api)

        result = op7.execute(query="test query", knowledge_sources=None, context={})

        assert not result.success
        assert result.output_data == {}
        assert "query failed" in result.error.lower()

    def test_op7_handles_async_query_result_as_retrieval_failure(self, mock_memory_api):
        """Verify coroutine returns are treated as retrieval failure in sync op7."""
        config = Mock()

        async def async_query_result():
            return []

        mock_memory_api.query = Mock(return_value=async_query_result())

        op7 = KnowledgeFirstOperation(config, mock_memory_api)

        result = op7.execute(query="test query", knowledge_sources=None, context={})

        assert not result.success
        assert result.output_data == {}
        assert "async" in result.error.lower()
