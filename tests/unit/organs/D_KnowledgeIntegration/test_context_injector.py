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
# Test Context Injector ≡ Test
# 内涵 ≝ {Test, Context, Injector}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestContextInjector)}
# 功能 ⊢ {Test_Context, Context_Injector, Injector_Init}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: unit test
# status: active
# ---
"""
Unit tests for HarvestContextInjector

Tests the context injection service that enriches Agent prompts with
knowledge harvested from D-Harvest operations.
"""


from dataclasses import dataclass
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_KnowledgeIntegration.services.context_injector import (
    HarvestContextInjector,
    get_context_injector,
)

# ============================================================================
# Mock Data Classes
# ============================================================================


@dataclass
class MockKnowledgeTriple:
    """Mock KnowledgeTriple for testing."""

    subject: str
    predicate: str
    obj: str
    metadata: dict[str, Any] | None = None

    def __iter__(self):
        """Make triple iterable for tuple unpacking."""
        return iter((self.subject, self.predicate, self.obj))


# ============================================================================
# Fixtures
# ============================================================================


@pytest.fixture
def mock_fact_graph():
    """Mock FactGraph instance."""
    fg = MagicMock()
    fg.add_fact = MagicMock(return_value="fact-id-123")
    fg.query = MagicMock(return_value=[])
    return fg


@pytest.fixture
def mock_query_service():
    """Mock IKnowledgeQueryService."""
    service = MagicMock()
    service.query_knowledge = AsyncMock(return_value=[])
    service.get_query_stats = MagicMock(return_value={"total_queries": 0})
    return service


@pytest.fixture
def mock_freshness_manager():
    """Mock IFreshnessManager."""
    manager = MagicMock()
    manager.is_fresh = MagicMock(return_value=True)
    manager.filter_by_time_window = MagicMock(return_value=[])
    manager.get_freshness_stats = MagicMock(return_value={"fresh_count": 0})
    return manager


@pytest.fixture
def injector(mock_fact_graph, mock_query_service, mock_freshness_manager):
    """Create HarvestContextInjector with mocked dependencies."""
    with patch(
        "organs.D_KnowledgeIntegration.services.context_injector.get_knowledge_query_service",
        return_value=mock_query_service,
    ), patch(
        "organs.D_KnowledgeIntegration.services.context_injector.get_freshness_manager",
        return_value=mock_freshness_manager,
    ):
        return HarvestContextInjector(mock_fact_graph)


@pytest.fixture
def sample_triples():
    """Sample knowledge triples for testing."""
    return [
        MockKnowledgeTriple(
            subject="Singleton",
            predicate="is_a",
            obj="DesignPattern",
            metadata={"confidence": 0.9},
        ),
        MockKnowledgeTriple(
            subject="Factory",
            predicate="creates",
            obj="Objects",
            metadata={"confidence": 0.85},
        ),
        MockKnowledgeTriple(
            subject="Observer",
            predicate="notifies",
            obj="Listeners",
            metadata={"confidence": 0.8},
        ),
    ]


# ============================================================================
# Test: Initialization
# ============================================================================


class TestHarvestContextInjectorInit:
    """Tests for HarvestContextInjector initialization."""

    def test_initialization_with_fact_graph(
        self, mock_fact_graph, mock_query_service, mock_freshness_manager
    ):
        """Test injector initialization with FactGraph."""
        with patch(
            "organs.D_KnowledgeIntegration.services.context_injector.get_knowledge_query_service",
            return_value=mock_query_service,
        ), patch(
            "organs.D_KnowledgeIntegration.services.context_injector.get_freshness_manager",
            return_value=mock_freshness_manager,
        ):
            injector = HarvestContextInjector(mock_fact_graph)
            assert injector._factgraph == mock_fact_graph
            assert injector._inject_count == 0

    def test_initialization_without_fact_graph(self):
        """Test injector initialization without FactGraph."""
        injector = HarvestContextInjector(None)
        assert injector._factgraph is None
        assert injector._inject_count == 0


# ============================================================================
# Test: inject_harvest_context (main method)
# ============================================================================


class TestInjectHarvestContext:
    """Tests for inject_harvest_context method."""

    @pytest.mark.asyncio
    async def test_inject_with_no_query(
        self, injector, mock_query_service
    ):
        """Test injection with empty query derives query from context."""
        persona = "Developer"
        task_msg = {"content": "Write a function", "type": "code"}
        workspace_path = "/project"

        result = await injector.inject_harvest_context(
            persona, task_msg, workspace_path, knowledge_query=""
        )

        assert "You are: Developer" in result
        assert "Write a function" in result
        assert "/project" in result
        # Query service is called with derived query (from persona + task content)
        mock_query_service.query_knowledge.assert_called_once()

    @pytest.mark.asyncio
    async def test_inject_with_derived_query(
        self, injector, mock_query_service, sample_triples
    ):
        """Test injection with auto-derived query from task context."""
        mock_query_service.query_knowledge = AsyncMock(return_value=sample_triples)

        persona = "Developer"
        task_msg = {"content": "Implement a Singleton pattern in Python", "type": "code"}
        workspace_path = "/project"

        result = await injector.inject_harvest_context(
            persona, task_msg, workspace_path
        )

        assert "You are: Developer" in result
        assert "Singleton" in result or "Relevant Knowledge" in result
        # Verify query was called with derived query
        mock_query_service.query_knowledge.assert_called_once()
        call_args = mock_query_service.query_knowledge.call_args
        assert "Developer" in call_args[1]["query"] or "Singleton" in call_args[1]["query"]

    @pytest.mark.asyncio
    async def test_inject_with_explicit_query(
        self, injector, mock_query_service, sample_triples
    ):
        """Test injection with explicitly provided knowledge query."""
        mock_query_service.query_knowledge = AsyncMock(return_value=sample_triples)

        persona = "Architect"
        task_msg = {"content": "Design a system", "type": "design"}
        workspace_path = "/project"
        knowledge_query = "design patterns architecture"

        result = await injector.inject_harvest_context(
            persona, task_msg, workspace_path, knowledge_query=knowledge_query
        )

        # Verify result is valid string
        assert isinstance(result, str)
        assert len(result) > 0

        # Verify explicit query was used
        mock_query_service.query_knowledge.assert_called_once_with(
            query=knowledge_query,
            query_type="semantic",
            limit=20,
            time_window_hours=168,
        )

    @pytest.mark.asyncio
    async def test_inject_increments_counter(
        self, injector, mock_query_service, sample_triples
    ):
        """Test that injection counter increments."""
        mock_query_service.query_knowledge = AsyncMock(return_value=sample_triples)

        initial_count = injector._inject_count
        await injector.inject_harvest_context(
            "Developer",
            {"content": "test", "type": "test"},
            "/project",
            knowledge_query="test",
        )

        assert injector._inject_count == initial_count + 1

    @pytest.mark.asyncio
    async def test_inject_with_triples_includes_knowledge_section(
        self, injector, mock_query_service, sample_triples
    ):
        """Test that knowledge triples are included in prompt."""
        mock_query_service.query_knowledge = AsyncMock(return_value=sample_triples)

        result = await injector.inject_harvest_context(
            "Developer",
            {"content": "test"},
            "/project",
            knowledge_query="patterns",
        )

        assert "Relevant Knowledge" in result or "Harvest" in result
        # Check for triple content
        assert "Singleton" in result or "Factory" in result or "Observer" in result

    @pytest.mark.asyncio
    async def test_inject_with_task_metadata(
        self, injector, mock_query_service, sample_triples
    ):
        """Test that task metadata is included in prompt."""
        mock_query_service.query_knowledge = AsyncMock(return_value=sample_triples)

        task_msg = {
            "content": "Write code",
            "type": "code",
            "priority": "high",
            "deadline": "2024-01-01",
        }

        result = await injector.inject_harvest_context(
            "Developer", task_msg, "/project", knowledge_query="test"
        )

        # Check metadata is included (excluding 'content')
        assert "priority" in result or "deadline" in result or "high" in result


# ============================================================================
# Test: _derive_query
# ============================================================================


class TestDeriveQuery:
    """Tests for _derive_query method."""

    def test_derive_from_persona_and_content(self, injector):
        """Test deriving query from persona and task content."""
        persona = "Python Developer"
        task_msg = {"content": "Implement a REST API with FastAPI", "type": "code"}

        result = injector._derive_query(persona, task_msg)

        assert "Python Developer" in result
        assert "REST API" in result or "FastAPI" in result

    def test_derive_from_empty_task(self, injector):
        """Test deriving query with minimal task info."""
        persona = "Developer"
        task_msg = {}

        result = injector._derive_query(persona, task_msg)

        assert "Developer" in result

    def test_derive_from_content_only(self, injector):
        """Test deriving query when only content is provided."""
        persona = ""
        task_msg = {"content": "Create a database schema for users"}

        result = injector._derive_query(persona, task_msg)

        assert "database" in result or "users" in result

    def test_derive_truncates_long_content(self, injector):
        """Test that long content is truncated for query."""
        persona = "Developer"
        long_content = "Write a function " + "x" * 200
        task_msg = {"content": long_content, "type": "code"}

        result = injector._derive_query(persona, task_msg)

        # Result should not be excessively long
        assert len(result) < 300

    def test_derive_includes_task_type(self, injector):
        """Test that task type is included in derived query."""
        persona = "Developer"
        task_msg = {"content": "Do something", "type": "refactoring"}

        result = injector._derive_query(persona, task_msg)

        assert "refactoring" in result


# ============================================================================
# Test: _retrieve_knowledge
# ============================================================================


class TestRetrieveKnowledge:
    """Tests for _retrieve_knowledge method."""

    @pytest.mark.asyncio
    async def test_retrieve_calls_query_service(
        self, injector, mock_query_service, sample_triples
    ):
        """Test that retrieve calls query service correctly."""
        mock_query_service.query_knowledge = AsyncMock(return_value=sample_triples)

        result = await injector._retrieve_knowledge("design patterns")

        mock_query_service.query_knowledge.assert_called_once_with(
            query="design patterns",
            query_type="semantic",
            limit=20,
            time_window_hours=168,
        )
        assert result == sample_triples

    @pytest.mark.asyncio
    async def test_retrieve_handles_import_error(self, injector, mock_query_service):
        """Test graceful degradation on import error."""
        mock_query_service.query_knowledge = AsyncMock(
            side_effect=ImportError("Module not found")
        )

        result = await injector._retrieve_knowledge("test query")

        assert result == []

    @pytest.mark.asyncio
    async def test_retrieve_handles_attribute_error(self, injector, mock_query_service):
        """Test graceful degradation on attribute error."""
        mock_query_service.query_knowledge = AsyncMock(
            side_effect=AttributeError("Missing attribute")
        )

        result = await injector._retrieve_knowledge("test query")

        assert result == []

    @pytest.mark.asyncio
    async def test_retrieve_handles_runtime_error(self, injector, mock_query_service):
        """Test graceful degradation on runtime error."""
        mock_query_service.query_knowledge = AsyncMock(
            side_effect=RuntimeError("Service unavailable")
        )

        result = await injector._retrieve_knowledge("test query")

        assert result == []


# ============================================================================
# Test: _filter_fresh
# ============================================================================


class TestFilterFresh:
    """Tests for _filter_fresh method."""

    def test_filter_fresh_triples(self, injector, mock_freshness_manager, sample_triples):
        """Test filtering triples by freshness."""
        # Mark first two as fresh, last one as stale
        mock_freshness_manager.is_fresh = MagicMock(
            side_effect=lambda x: x != "Observer"
        )

        result = injector._filter_fresh(sample_triples)

        assert len(result) == 2
        assert all(t.subject != "Observer" for t in result)

    def test_filter_respects_max_limit(self, injector, mock_freshness_manager):
        """Test that filtering respects max triples limit."""
        # Create more than max limit (20) triples
        many_triples = [
            MockKnowledgeTriple(
                subject=f"Pattern{i}",
                predicate="is_a",
                obj="DesignPattern",
            )
            for i in range(25)
        ]
        mock_freshness_manager.is_fresh = MagicMock(return_value=True)

        result = injector._filter_fresh(many_triples)

        assert len(result) == 20  # _MAX_INJECT_TRIPLES

    def test_filter_handles_triple_as_tuple(self, injector, mock_freshness_manager):
        """Test filtering with tuple-formatted triples."""
        tuple_triples = [
            ("Singleton", "is_a", "DesignPattern", {}),
            ("Factory", "creates", "Objects", {}),
        ]
        mock_freshness_manager.is_fresh = MagicMock(return_value=True)

        result = injector._filter_fresh(tuple_triples)

        assert len(result) == 2

    def test_filter_on_freshness_error_includes_triple(
        self, injector, mock_freshness_manager
    ):
        """Test that freshness check errors include the triple."""
        triple = MockKnowledgeTriple(
            subject="Test", predicate="is", obj="Test"
        )
        mock_freshness_manager.is_fresh = MagicMock(side_effect=KeyError("missing"))

        result = injector._filter_fresh([triple])

        assert len(result) == 1  # Should include on error


# ============================================================================
# Test: _build_prompt
# ============================================================================


class TestBuildPrompt:
    """Tests for _build_prompt method."""

    def test_build_prompt_with_all_sections(self, injector):
        """Test building prompt with all sections."""
        persona = "Python Developer"
        task_msg = {
            "content": "Write a REST API",
            "type": "feature",
            "priority": "high",
        }
        workspace_path = "/my/project"
        triples = [
            MockKnowledgeTriple(
                subject="REST",
                predicate="is_a",
                obj="ArchitectureStyle",
            )
        ]

        result = injector._build_prompt(persona, task_msg, workspace_path, triples)

        assert "## Role" in result
        assert "Python Developer" in result
        assert "## Task" in result
        assert "REST API" in result
        assert "## Workspace" in result
        assert "/my/project" in result
        assert "Relevant Knowledge" in result or "Harvest" in result

    def test_build_prompt_without_persona(self, injector):
        """Test building prompt without persona."""
        task_msg = {"content": "Test content"}
        workspace_path = "/project"
        triples = []

        result = injector._build_prompt("", task_msg, workspace_path, triples)

        assert "## Role" not in result or "You are:" not in result

    def test_build_prompt_without_content(self, injector):
        """Test building prompt without task content."""
        persona = "Developer"
        task_msg = {"type": "test"}
        workspace_path = "/project"
        triples = []

        result = injector._build_prompt(persona, task_msg, workspace_path, triples)

        assert "## Task" not in result

    def test_build_prompt_without_workspace(self, injector):
        """Test building prompt without workspace path."""
        persona = "Developer"
        task_msg = {"content": "Test"}
        workspace_path = ""
        triples = []

        result = injector._build_prompt(persona, task_msg, workspace_path, triples)

        assert "## Workspace" not in result

    def test_build_prompt_without_triples(self, injector):
        """Test building prompt without knowledge triples."""
        persona = "Developer"
        task_msg = {"content": "Test"}
        workspace_path = "/project"
        triples = []

        result = injector._build_prompt(persona, task_msg, workspace_path, triples)

        assert "Relevant Knowledge" not in result

    def test_build_prompt_formats_triples_correctly(self, injector):
        """Test that triples are formatted correctly."""
        triples = [
            MockKnowledgeTriple(
                subject="Singleton",
                predicate="is_a",
                obj="DesignPattern",
            )
        ]

        result = injector._build_prompt(
            "Dev", {"content": "test"}, "/project", triples
        )

        assert "Singleton" in result
        assert "DesignPattern" in result
        assert "→" in result or "-" in result

    def test_build_prompt_limits_knowledge_section_size(self, injector):
        """Test that knowledge section is size-limited."""
        # Create triples that would exceed limit
        many_triples = [
            MockKnowledgeTriple(
                subject=f"Pattern{i} " * 10,  # Long subject
                predicate="is",
                obj=f"Type{i} " * 10,
            )
            for i in range(50)
        ]

        result = injector._build_prompt(
            "Dev", {"content": "test"}, "/project", many_triples
        )

        # Knowledge section should be truncated
        knowledge_start = result.find("## Relevant")
        if knowledge_start != -1:
            knowledge_section = result[knowledge_start:]
            # Should not be excessively long
            assert len(knowledge_section) < 2500  # _MAX_KNOWLEDGE_SECTION + buffer


# ============================================================================
# Test: get_stats
# ============================================================================


class TestGetStats:
    """Tests for get_stats method."""

    def test_get_stats_returns_injection_count(self, injector):
        """Test that stats include injection count."""
        injector._inject_count = 42

        stats = injector.get_stats()

        assert stats["total_injections"] == 42

    def test_get_stats_initial_state(self, injector):
        """Test stats in initial state."""
        stats = injector.get_stats()

        assert stats["total_injections"] == 0


# ============================================================================
# Test: Degradation Logic
# ============================================================================


class TestContextInjectorDegradation:
    """Tests for degradation when FactGraph is unavailable."""

    @pytest.mark.asyncio
    async def test_inject_with_none_factgraph(self):
        """Test injection works when FactGraph is None."""
        injector = HarvestContextInjector(None)

        result = await injector.inject_harvest_context(
            "Developer",
            {"content": "Write code", "type": "task"},
            "/project",
            knowledge_query="test",
        )

        # Should return a basic prompt without errors
        assert "You are: Developer" in result
        assert "Write code" in result

    def test_get_context_injector_without_factgraph(self):
        """Test factory function when FactGraph is unavailable."""
        with patch(
            "importlib.import_module", side_effect=ImportError("No module")
        ):
            injector = get_context_injector()

            assert injector is not None
            assert injector._factgraph is None

    @pytest.mark.asyncio
    async def test_retrieve_degrades_gracefully(self, injector):
        """Test knowledge retrieval degrades gracefully."""
        # Force None factgraph
        injector._factgraph = None

        result = await injector._retrieve_knowledge("test query")

        assert result == []

    def test_filter_fresh_with_none_freshness(self):
        """Test filter works when freshness manager is None."""
        injector = HarvestContextInjector(None)

        triples = [
            MockKnowledgeTriple(
                subject="Test", predicate="is", obj="Test"
            )
        ]

        # Should not crash, return limited results
        result = injector._filter_fresh(triples)

        assert len(result) <= 20  # Max limit


# ============================================================================
# Test: Factory Function
# ============================================================================


class TestGetContextInjector:
    """Tests for get_context_injector factory function."""

    def test_factory_with_factgraph(self, mock_fact_graph):
        """Test factory with provided FactGraph."""
        with patch(
            "organs.D_KnowledgeIntegration.services.context_injector.get_knowledge_query_service"
        ) as mock_qs, patch(
            "organs.D_KnowledgeIntegration.services.context_injector.get_freshness_manager"
        ) as mock_fm:
            injector = get_context_injector(mock_fact_graph)

            assert injector is not None
            assert injector._factgraph == mock_fact_graph
            mock_qs.assert_called_once()
            mock_fm.assert_called_once()

    def test_factory_without_factgraph_imports_module(self):
        """Test factory imports FactGraph when not provided."""
        with patch(
            "importlib.import_module"
        ) as mock_import:
            mock_fg = MagicMock()
            mock_mod = MagicMock()
            mock_mod.FactGraph = MagicMock(return_value=mock_fg)
            mock_import.return_value = mock_mod

            with patch(
                "organs.D_KnowledgeIntegration.services.context_injector.get_knowledge_query_service"
            ), patch(
                "organs.D_KnowledgeIntegration.services.context_injector.get_freshness_manager"
            ):
                injector = get_context_injector()

                assert injector is not None
                # Verify fact_graph module was imported (among other imports)
                mock_import.assert_called()
                # Check that the specific fact_graph module was requested
                call_args_list = [str(call) for call in mock_import.call_args_list]
                assert any("fact_graph" in arg for arg in call_args_list)

    def test_factory_handles_import_error(self):
        """Test factory handles FactGraph import error gracefully."""
        with patch(
            "importlib.import_module", side_effect=ImportError("Not found")
        ):
            injector = get_context_injector()

            assert injector is not None
            assert injector._factgraph is None


# ============================================================================
# Test: Edge Cases
# ============================================================================


class TestContextInjectorEdgeCases:
    """Tests for edge cases and boundary conditions."""

    @pytest.mark.asyncio
    async def test_inject_with_unicode_content(self, injector):
        """Test injection with Unicode characters in content."""
        task_msg = {"content": "实现一个单例模式 🚀"}

        result = await injector.inject_harvest_context(
            "开发者", task_msg, "/project", knowledge_query=""
        )

        assert "开发者" in result or "You are" in result

    @pytest.mark.asyncio
    async def test_inject_with_very_long_content(self, injector):
        """Test injection with very long task content."""
        long_content = "Write " + "code " * 1000
        task_msg = {"content": long_content, "type": "task"}

        result = await injector.inject_harvest_context(
            "Dev", task_msg, "/project", knowledge_query=""
        )

        # Should complete without error
        assert isinstance(result, str)
        assert len(result) > 0

    @pytest.mark.asyncio
    async def test_inject_with_special_characters_in_workspace(
        self, injector
    ):
        """Test injection with special characters in workspace path."""
        workspace = "/path/with spaces/and-dashes/project"

        result = await injector.inject_harvest_context(
            "Dev", {"content": "test"}, workspace, knowledge_query=""
        )

        assert workspace in result or "Workspace" in result

    def test_build_prompt_with_empty_task_msg(self, injector):
        """Test build prompt with completely empty task message."""
        result = injector._build_prompt(
            "Dev", {}, "/project", []
        )

        # Should still return valid string
        assert isinstance(result, str)
        assert len(result) > 0
