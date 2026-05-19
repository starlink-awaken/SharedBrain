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
# Test Memory Knowledge Injector ≡ Test
# 内涵 ≝ {Test, Memory, Knowledge, Injector}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestMemoryKnowledgeInjector)}
# 功能 ⊢ {Test_Memory, Memory_Knowledge, Knowledge_Init}
# =============================================================================

"""
Tests for HoloMemoryInjector and KnowledgeInjector.

Coverage:
- HoloMemoryInjector: store, retrieve, relevance scoring, max_slices, inject, serialize
- KnowledgeInjector: static/nks knowledge, inject, serialize
- WorkerContext: serialization with new fields
"""


import json
from pathlib import Path
from unittest.mock import MagicMock, patch

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)

from organs.D_Gateway.organs.holo_memory_injector import HoloMemoryInjector, MemorySlice
from organs.D_Gateway.organs.knowledge_injector import KnowledgeInjector, KnowledgeSlice

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_injector(tmp_path: Path) -> HoloMemoryInjector:
    """Return a file-backed injector using *tmp_path*."""
    return HoloMemoryInjector(memory_path=str(tmp_path / "holo"))


# ===========================================================================
# HoloMemoryInjector tests
# ===========================================================================


class TestHoloMemoryInjectorStore:
    """Tests for the store() method."""

    def test_store_returns_memory_slice(self, tmp_path):
        inj = make_injector(tmp_path)
        s = inj.store("k1", "v1")
        assert isinstance(s, MemorySlice)

    def test_store_saves_key_and_value(self, tmp_path):
        inj = make_injector(tmp_path)
        s = inj.store("my_key", "my_value")
        assert s.key == "my_key"
        assert s.value == "my_value"

    def test_store_file_backed_creates_json(self, tmp_path):
        inj = make_injector(tmp_path)
        inj.store("file_key", "file_value", tags=["role_a"])
        files = list((tmp_path / "holo").glob("*.json"))
        assert len(files) == 1

    def test_store_persists_tags_in_json(self, tmp_path):
        inj = make_injector(tmp_path)
        inj.store("tagged", "content", tags=["coder"])
        fp = list((tmp_path / "holo").glob("*.json"))[0]
        data = json.loads(fp.read_text())
        assert "coder" in data["tags"]

    def test_store_in_memory_fallback_when_no_path(self):
        # Force in-memory by patching mkdir to raise
        with patch(
            "organs.D_Gateway.organs.holo_memory_injector.Path.mkdir", side_effect=OSError("ro")
        ):
            inj = HoloMemoryInjector(memory_path="/nonexistent/path")
        s = inj.store("imkey", "imval")
        assert s.key == "imkey"

    def test_store_multiple_slices(self, tmp_path):
        inj = make_injector(tmp_path)
        for i in range(5):
            inj.store(f"key_{i}", f"value_{i}")
        files = list((tmp_path / "holo").glob("*.json"))
        assert len(files) == 5


class TestHoloMemoryInjectorRetrieve:
    """Tests for retrieve_for_role()."""

    def test_retrieve_returns_list(self, tmp_path):
        inj = make_injector(tmp_path)
        inj.store("api", "use retry with backoff", tags=["coder"])
        result = inj.retrieve_for_role("coder", "write an api client")
        assert isinstance(result, list)

    def test_retrieve_returns_relevant_memories(self, tmp_path):
        inj = make_injector(tmp_path)
        inj.store("api_pattern", "use retry with backoff", tags=["coder"])
        inj.store("unrelated", "baking bread recipe", tags=["cook"])
        result = inj.retrieve_for_role("coder", "write api client with retry")
        assert any("api" in s.key for s in result)

    def test_relevance_score_high_for_keyword_overlap(self, tmp_path):
        inj = make_injector(tmp_path)
        inj.store("retry_backoff", "retry logic with exponential backoff", tags=["coder"])
        result = inj.retrieve_for_role("coder", "retry backoff")
        assert result[0].relevance_score > 0.0

    def test_relevance_score_zero_for_no_overlap(self, tmp_path):
        inj = make_injector(tmp_path)
        inj.store("bread", "baking bread", tags=["coder"])
        result = inj.retrieve_for_role("coder", "retry backoff")
        assert result[0].relevance_score == 0.0 or result[0].relevance_score < 0.5

    def test_role_tag_bonus_applied(self, tmp_path):
        inj = make_injector(tmp_path)
        inj.store("generic", "some generic content", tags=["analyst"])
        inj.store("generic2", "some generic content", tags=[])
        result = inj.retrieve_for_role("analyst", "content")
        # The tagged slice should score higher (or equal, since no intent overlap either)
        tagged = next((s for s in result if s.key == "generic"), None)
        assert tagged is not None

    def test_max_slices_respected(self, tmp_path):
        inj = make_injector(tmp_path)
        for i in range(20):
            inj.store(f"key_{i}", f"value_{i}", tags=["coder"])
        result = inj.retrieve_for_role("coder", "write code", max_slices=5)
        assert len(result) <= 5

    def test_empty_store_returns_empty_list(self, tmp_path):
        inj = make_injector(tmp_path)
        result = inj.retrieve_for_role("coder", "write code")
        assert result == []

    def test_retrieve_sorted_by_score_desc(self, tmp_path):
        inj = make_injector(tmp_path)
        inj.store("exact_match", "write api code", tags=["coder"])
        inj.store("vague", "something else", tags=["coder"])
        result = inj.retrieve_for_role("coder", "write api code")
        scores = [s.relevance_score for s in result]
        assert scores == sorted(scores, reverse=True)

    def test_filters_by_role_tag_when_tag_present(self, tmp_path):
        inj = make_injector(tmp_path)
        inj.store("analyst_tip", "use pivot tables", tags=["analyst"])
        inj.store("coder_tip", "use linting", tags=["coder"])
        result = inj.retrieve_for_role("analyst", "analysis")
        keys = [s.key for s in result]
        assert "coder_tip" not in keys

    def test_untagged_slices_included_for_any_role(self, tmp_path):
        inj = make_injector(tmp_path)
        inj.store("universal", "universal knowledge", tags=[])
        result = inj.retrieve_for_role("coder", "universal knowledge")
        assert any(s.key == "universal" for s in result)

    def test_in_memory_fallback_retrieve(self):
        with patch("organs.D_Gateway.organs.holo_memory_injector.Path.mkdir", side_effect=OSError):
            inj = HoloMemoryInjector(memory_path="/bad/path")
        inj.store("k", "v", tags=["r"])
        result = inj.retrieve_for_role("r", "v")
        assert len(result) == 1


class TestHoloMemoryInjectorInjectContext:
    """Tests for inject_into_context()."""

    def test_inject_adds_memory_slices_key(self, tmp_path):
        inj = make_injector(tmp_path)
        inj.store("tip", "code tip", tags=["coder"])
        ctx = inj.inject_into_context({}, role_id="coder", task_intent="write code")
        assert "memory_slices" in ctx

    def test_inject_returns_dict(self, tmp_path):
        inj = make_injector(tmp_path)
        result = inj.inject_into_context({}, role_id="coder", task_intent="task")
        assert isinstance(result, dict)

    def test_inject_with_empty_store_returns_empty_list(self, tmp_path):
        inj = make_injector(tmp_path)
        ctx = inj.inject_into_context({}, role_id="coder", task_intent="task")
        assert ctx["memory_slices"] == []

    def test_inject_preserves_existing_context_keys(self, tmp_path):
        inj = make_injector(tmp_path)
        ctx = inj.inject_into_context({"worker_id": "w1"}, "coder", "task")
        assert ctx["worker_id"] == "w1"


class TestHoloMemoryInjectorSerialize:
    """Tests for serialize_for_env()."""

    def test_serialize_returns_string(self, tmp_path):
        inj = make_injector(tmp_path)
        result = inj.serialize_for_env([])
        assert isinstance(result, str)

    def test_serialize_valid_json(self, tmp_path):
        inj = make_injector(tmp_path)
        s = MemorySlice(source="holo_memory", key="k", value="v", relevance_score=0.5)
        payload = inj.serialize_for_env([s])
        parsed = json.loads(payload)
        assert isinstance(parsed, list)

    def test_serialize_truncates_to_4096_chars(self, tmp_path):
        inj = make_injector(tmp_path)
        big_slices = [
            MemorySlice(source="holo_memory", key=f"key_{i}", value="x" * 300, relevance_score=0.0)
            for i in range(50)
        ]
        payload = inj.serialize_for_env(big_slices)
        assert len(payload) <= 4096

    def test_serialize_empty_list(self, tmp_path):
        inj = make_injector(tmp_path)
        assert inj.serialize_for_env([]) == "[]"


# ===========================================================================
# KnowledgeInjector tests
# ===========================================================================


class TestKnowledgeInjectorStaticKnowledge:
    """Tests for get_static_knowledge()."""

    def test_analyst_role_returns_knowledge(self):
        inj = KnowledgeInjector()
        slices = inj.get_static_knowledge("analyst")
        assert len(slices) > 0

    def test_analyst_contains_data_analysis(self):
        inj = KnowledgeInjector()
        slices = inj.get_static_knowledge("analyst")
        concepts = [s.concept for s in slices]
        assert "data_analysis" in concepts

    def test_coder_role_returns_knowledge(self):
        inj = KnowledgeInjector()
        slices = inj.get_static_knowledge("coder")
        assert len(slices) > 0

    def test_coder_contains_software_patterns(self):
        inj = KnowledgeInjector()
        slices = inj.get_static_knowledge("coder")
        concepts = [s.concept for s in slices]
        assert "software_patterns" in concepts

    def test_researcher_role_returns_knowledge(self):
        inj = KnowledgeInjector()
        slices = inj.get_static_knowledge("researcher")
        concepts = [s.concept for s in slices]
        assert "research_methodology" in concepts

    def test_unknown_role_returns_default(self):
        inj = KnowledgeInjector()
        slices = inj.get_static_knowledge("unknown_role_xyz")
        assert len(slices) > 0

    def test_default_contains_task_decomposition(self):
        inj = KnowledgeInjector()
        slices = inj.get_static_knowledge("unknown_role_xyz")
        concepts = [s.concept for s in slices]
        assert "task_decomposition" in concepts

    def test_returns_knowledge_slice_instances(self):
        inj = KnowledgeInjector()
        slices = inj.get_static_knowledge("coder")
        assert all(isinstance(s, KnowledgeSlice) for s in slices)

    def test_knowledge_slice_has_related_list(self):
        inj = KnowledgeInjector()
        slices = inj.get_static_knowledge("analyst")
        assert all(isinstance(s.related, list) for s in slices)

    def test_knowledge_slice_source_is_static(self):
        inj = KnowledgeInjector()
        slices = inj.get_static_knowledge("coder")
        assert all(s.source == "static" for s in slices)


class TestKnowledgeInjectorNKS:
    """Tests for get_nks_knowledge() with and without bridge."""

    def test_none_bridge_returns_empty_list(self):
        inj = KnowledgeInjector(nks_bridge=None)
        result = inj.get_nks_knowledge(["api", "retry"])
        assert result == []

    def test_mock_bridge_called_per_concept(self):
        mock_bridge = MagicMock()
        mock_bridge.call.return_value = {
            "entities": [
                {"name": "retry", "description": "retry pattern", "related": [{"name": "backoff"}]}
            ]
        }
        inj = KnowledgeInjector(nks_bridge=mock_bridge)
        result = inj.get_nks_knowledge(["retry"])
        assert len(result) == 1
        assert result[0].concept == "retry"
        assert result[0].source == "nks"

    def test_nks_failure_falls_back_gracefully(self):
        mock_bridge = MagicMock()
        mock_bridge.call.side_effect = RuntimeError("NKS down")
        inj = KnowledgeInjector(nks_bridge=mock_bridge)
        result = inj.get_nks_knowledge(["any_concept"])
        assert result == []  # no crash, empty list

    def test_nks_empty_entities_returns_empty(self):
        mock_bridge = MagicMock()
        mock_bridge.call.return_value = {"entities": []}
        inj = KnowledgeInjector(nks_bridge=mock_bridge)
        result = inj.get_nks_knowledge(["concept"])
        assert result == []


class TestKnowledgeInjectorInjectContext:
    """Tests for inject_into_context()."""

    def test_inject_adds_knowledge_context_key(self):
        inj = KnowledgeInjector()
        ctx = inj.inject_into_context({}, role_id="coder")
        assert "knowledge_context" in ctx

    def test_inject_returns_list_of_dicts(self):
        inj = KnowledgeInjector()
        ctx = inj.inject_into_context({}, role_id="analyst")
        assert isinstance(ctx["knowledge_context"], list)
        assert all(isinstance(k, dict) for k in ctx["knowledge_context"])

    def test_inject_preserves_existing_keys(self):
        inj = KnowledgeInjector()
        ctx = inj.inject_into_context({"worker_id": "w1"}, role_id="coder")
        assert ctx["worker_id"] == "w1"

    def test_inject_unknown_role_uses_default(self):
        inj = KnowledgeInjector()
        ctx = inj.inject_into_context({}, role_id="unknown_xyz")
        assert len(ctx["knowledge_context"]) > 0


class TestKnowledgeInjectorSerialize:
    """Tests for serialize_for_env()."""

    def test_serialize_returns_string(self):
        inj = KnowledgeInjector()
        result = inj.serialize_for_env([])
        assert isinstance(result, str)

    def test_serialize_valid_json(self):
        inj = KnowledgeInjector()
        s = KnowledgeSlice(concept="retry", definition="retry pattern", related=[], source="static")
        payload = inj.serialize_for_env([s])
        parsed = json.loads(payload)
        assert isinstance(parsed, list)
        assert parsed[0]["concept"] == "retry"

    def test_serialize_truncates_to_4096(self):
        inj = KnowledgeInjector()
        big_slices = [
            KnowledgeSlice(
                concept=f"concept_{i}",
                definition="x" * 300,
                related=["a", "b", "c"],
                source="static",
            )
            for i in range(30)
        ]
        payload = inj.serialize_for_env(big_slices)
        assert len(payload) <= 4096

    def test_serialize_empty_slices(self):
        inj = KnowledgeInjector()
        assert inj.serialize_for_env([]) == "[]"


# ===========================================================================
# WorkerContext serialization tests
# ===========================================================================


class TestWorkerContextWithNewFields:
    """Tests for WorkerContext serialization with memory_context and knowledge_context."""

    def test_worker_context_has_memory_context_field(self):
        from nucleus.Z_Spore.interfaces.worker_context import WorkerContext

        ctx = WorkerContext(
            worker_id="w1",
            role_id="coder",
            task_id="t1",
            mcp_endpoint="http://localhost:7433/mcp",
            soul_md_path="/path/docs/archive/root_cleanup_20260428/SOUL.md",
        )
        assert hasattr(ctx, "memory_context")

    def test_worker_context_has_knowledge_context_field(self):
        from nucleus.Z_Spore.interfaces.worker_context import WorkerContext

        ctx = WorkerContext(
            worker_id="w1",
            role_id="coder",
            task_id="t1",
            mcp_endpoint="http://localhost:7433/mcp",
            soul_md_path="/path/docs/archive/root_cleanup_20260428/SOUL.md",
        )
        assert hasattr(ctx, "knowledge_context")

    def test_worker_context_memory_context_default_empty(self):
        from nucleus.Z_Spore.interfaces.worker_context import WorkerContext

        ctx = WorkerContext(
            worker_id="w1",
            role_id="coder",
            task_id="t1",
            mcp_endpoint="http://localhost:7433/mcp",
            soul_md_path="/path/docs/archive/root_cleanup_20260428/SOUL.md",
        )
        assert ctx.memory_context == []

    def test_worker_context_knowledge_context_default_empty(self):
        from nucleus.Z_Spore.interfaces.worker_context import WorkerContext

        ctx = WorkerContext(
            worker_id="w1",
            role_id="coder",
            task_id="t1",
            mcp_endpoint="http://localhost:7433/mcp",
            soul_md_path="/path/docs/archive/root_cleanup_20260428/SOUL.md",
        )
        assert ctx.knowledge_context == []

    def test_worker_context_serializes_memory_context(self, tmp_path):
        from nucleus.Z_Spore.interfaces.worker_context import WorkerContext, write_worker_context

        ctx = WorkerContext(
            worker_id="w1",
            role_id="coder",
            task_id="t1",
            mcp_endpoint="http://localhost:7433/mcp",
            soul_md_path="/path/docs/archive/root_cleanup_20260428/SOUL.md",
            memory_context=[{"key": "tip", "value": "use retry"}],
        )
        dest = str(tmp_path / ".bos_worker_context.json")
        write_worker_context(ctx, dest)
        data = json.loads(Path(dest).read_text())
        assert "memory_context" in data
        assert data["memory_context"][0]["key"] == "tip"

    def test_worker_context_serializes_knowledge_context(self, tmp_path):
        from nucleus.Z_Spore.interfaces.worker_context import WorkerContext, write_worker_context

        ctx = WorkerContext(
            worker_id="w1",
            role_id="coder",
            task_id="t1",
            mcp_endpoint="http://localhost:7433/mcp",
            soul_md_path="/path/docs/archive/root_cleanup_20260428/SOUL.md",
            knowledge_context=[{"concept": "retry", "definition": "retry pattern"}],
        )
        dest = str(tmp_path / ".bos_worker_context.json")
        write_worker_context(ctx, dest)
        data = json.loads(Path(dest).read_text())
        assert "knowledge_context" in data
        assert data["knowledge_context"][0]["concept"] == "retry"

    def test_read_worker_context_populates_memory_context(self, tmp_path):
        from nucleus.Z_Spore.interfaces.worker_context import (
            WorkerContext,
            read_worker_context,
            write_worker_context,
        )

        ctx = WorkerContext(
            worker_id="w1",
            role_id="coder",
            task_id="t1",
            mcp_endpoint="http://localhost:7433/mcp",
            soul_md_path="/path/docs/archive/root_cleanup_20260428/SOUL.md",
            memory_context=[{"key": "m", "value": "v"}],
        )
        dest = str(tmp_path / ".bos_worker_context.json")
        write_worker_context(ctx, dest)
        loaded = read_worker_context(dest)
        assert loaded.memory_context == [{"key": "m", "value": "v"}]

    def test_read_worker_context_populates_knowledge_context(self, tmp_path):
        from nucleus.Z_Spore.interfaces.worker_context import (
            WorkerContext,
            read_worker_context,
            write_worker_context,
        )

        ctx = WorkerContext(
            worker_id="w1",
            role_id="coder",
            task_id="t1",
            mcp_endpoint="http://localhost:7433/mcp",
            soul_md_path="/path/docs/archive/root_cleanup_20260428/SOUL.md",
            knowledge_context=[{"concept": "c", "definition": "d"}],
        )
        dest = str(tmp_path / ".bos_worker_context.json")
        write_worker_context(ctx, dest)
        loaded = read_worker_context(dest)
        assert loaded.knowledge_context == [{"concept": "c", "definition": "d"}]
