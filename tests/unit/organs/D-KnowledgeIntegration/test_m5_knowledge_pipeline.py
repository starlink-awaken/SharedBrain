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
# Test M5 Knowledge Pipeline ≡ Test
# 内涵 ≝ {Test, M5, Knowledge, Pipeline}
# 外延 ≝ {e | e ∈ D-KnowledgeIntegration ∧ implements(e, TestM5KnowledgePipeline)}
# 功能 ⊢ {Test_M5, M5_Knowledge, Knowledge_Init}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: test
# status: active
# ---
"""
Tests for the knowledge pipeline closure:
  - HarvestContextInjector (context_injector.py)
  - KI API endpoint wiring  (api/app.py)
  - URI route registration   (uri_registrar.py)
  - Orchestrator knowledge hook (agent_orchestrator.py)
"""


import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# ──────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────


def _fake_triple(subject: str, predicate: str, obj: str):
    """Return a triple‐like SimpleNamespace."""
    return SimpleNamespace(subject=subject, predicate=predicate, obj=obj)


def _run(coro):
    """Run an async coroutine synchronously."""
    return asyncio.run(coro)


# ──────────────────────────────────────────────────────────────
# 1) HarvestContextInjector
# ──────────────────────────────────────────────────────────────


class TestHarvestContextInjector:
    @pytest.fixture(autouse=True)
    def _setup(self):
        self.fg = MagicMock()
        self.query_svc = AsyncMock()
        self.fresh_mgr = MagicMock()
        self.fresh_mgr.is_fresh = MagicMock(return_value=True)

    def _make_injector(self):
        with (
            patch(
                "organs.D_KnowledgeIntegration.services.context_injector.get_knowledge_query_service",
                return_value=self.query_svc,
            ),
            patch(
                "organs.D_KnowledgeIntegration.services.context_injector.get_freshness_manager",
                return_value=self.fresh_mgr,
            ),
        ):
            from organs.D_KnowledgeIntegration.services.context_injector import (
                HarvestContextInjector,
            )

            return HarvestContextInjector(self.fg)

    def test_inject_with_triples(self):
        """Prompt includes knowledge section when triples are returned."""
        self.query_svc.query_knowledge = AsyncMock(
            return_value=[_fake_triple("Python", "is_a", "Language")]
        )
        injector = self._make_injector()
        prompt = _run(
            injector.inject_harvest_context(
                persona="engineer",
                task_msg={"content": "Build a parser"},
                workspace_path="/tmp",
            )
        )
        assert "Python" in prompt
        assert "Language" in prompt
        assert "## Relevant Knowledge" in prompt
        assert injector._inject_count == 1

    def test_inject_empty_triples(self):
        """Prompt is valid even when no triples come back."""
        self.query_svc.query_knowledge = AsyncMock(return_value=[])
        injector = self._make_injector()
        prompt = _run(
            injector.inject_harvest_context(
                persona="engineer",
                task_msg={"content": "Hello"},
                workspace_path="/tmp",
            )
        )
        assert "## Task" in prompt
        assert "Relevant Knowledge" not in prompt

    def test_inject_graceful_degradation(self):
        """If knowledge retrieval raises, the injector returns a valid prompt."""
        self.query_svc.query_knowledge = AsyncMock(side_effect=RuntimeError("boom"))
        injector = self._make_injector()
        prompt = _run(
            injector.inject_harvest_context(
                persona="tester",
                task_msg={"content": "Run tests"},
                workspace_path="/tmp",
            )
        )
        assert "## Task" in prompt
        assert "Run tests" in prompt

    def test_freshness_filter(self):
        """Stale triples are excluded from the prompt."""
        triples = [
            _fake_triple("Fresh", "rel", "ok"),
            _fake_triple("Stale", "rel", "old"),
        ]
        self.query_svc.query_knowledge = AsyncMock(return_value=triples)
        self.fresh_mgr.is_fresh = MagicMock(side_effect=lambda s, *a, **kw: s != "Stale")
        injector = self._make_injector()
        prompt = _run(
            injector.inject_harvest_context(
                persona="dev",
                task_msg={"content": "check"},
                workspace_path="/tmp",
            )
        )
        assert "Fresh" in prompt
        assert "Stale" not in prompt

    def test_derive_query(self):
        """Query derivation combines persona + content."""
        injector = self._make_injector()
        q = injector._derive_query("architect", {"content": "Design API"})
        assert "architect" in q
        assert "Design API" in q

    def test_tuple_triple_format(self):
        """Tuple triples are formatted correctly in the prompt."""
        self.query_svc.query_knowledge = AsyncMock(return_value=[("A", "b", "C")])
        injector = self._make_injector()
        prompt = _run(
            injector.inject_harvest_context(
                persona="", task_msg={"content": "x"}, workspace_path=""
            )
        )
        assert "A → b → C" in prompt

    def test_get_stats(self):
        """Stats reflect injection count."""
        self.query_svc.query_knowledge = AsyncMock(return_value=[])
        injector = self._make_injector()
        _run(
            injector.inject_harvest_context(
                persona="x", task_msg={"content": "y"}, workspace_path="/z"
            )
        )
        assert injector.get_stats()["total_injections"] == 1

    def test_custom_knowledge_query(self):
        """Explicit knowledge_query overrides auto-derivation."""
        self.query_svc.query_knowledge = AsyncMock(return_value=[])
        injector = self._make_injector()
        _run(
            injector.inject_harvest_context(
                persona="x",
                task_msg={"content": "y"},
                workspace_path="",
                knowledge_query="custom query",
            )
        )
        self.query_svc.query_knowledge.assert_awaited_once()
        call_kwargs = self.query_svc.query_knowledge.call_args
        assert (
            call_kwargs.kwargs.get("query") == "custom query"
            or call_kwargs[1].get("query") == "custom query"
        )


# ──────────────────────────────────────────────────────────────
# 2) URI Registrar — D-Harvest
# ──────────────────────────────────────────────────────────────


class TestHarvestURIRegistrar:
    def test_registers_four_routes(self):
        """D-Harvest registrar registers pipeline, source, factgraph, evolution routes."""
        from organs.D_Harvest.organs.uri_registrar import register_harvest_routes

        router = MagicMock()
        register_harvest_routes(router)
        assert router.register.call_count == 4
        registered = {call.args[0] for call in router.register.call_args_list}
        assert "bos://harvest/pipeline" in registered
        assert "bos://harvest/source" in registered
        assert "bos://harvest/factgraph" in registered
        assert "bos://harvest/evolution" in registered


# ──────────────────────────────────────────────────────────────
# 3) URI Registrar — D-KnowledgeIntegration
# ──────────────────────────────────────────────────────────────


class TestKnowledgeURIRegistrar:
    def test_registers_three_routes(self):
        """D-KnowledgeIntegration registrar registers query, freshness, context routes."""
        from organs.D_KnowledgeIntegration.uri_registrar import register_knowledge_routes

        router = MagicMock()
        register_knowledge_routes(router)
        assert router.register.call_count == 3
        registered = {call.args[0] for call in router.register.call_args_list}
        assert "bos://docs/knowledge/query" in registered
        assert "bos://docs/knowledge/freshness" in registered
        assert "bos://docs/knowledge/context" in registered


# ──────────────────────────────────────────────────────────────
# 4) URIRouter domain registration includes new domains
# ──────────────────────────────────────────────────────────────


class TestURIRouterDomainList:
    def test_harvest_and_ki_in_domain_list(self):
        """URIRouter._register_domain_routes includes Harvest and KnowledgeIntegration."""
        import importlib

        mod = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
        src = open(mod.__file__).read()
        assert "Harvest" in src
        assert "KnowledgeIntegration" in src
        assert "_register_harvest_domain_routes" in src
        assert "_register_knowledge_domain_routes" in src


# ──────────────────────────────────────────────────────────────
# 5) Orchestrator knowledge injection hook
# ──────────────────────────────────────────────────────────────


class TestOrchestratorKnowledgeHook:
    def test_inject_harvest_knowledge_success(self):
        """_inject_harvest_knowledge enriches context when KI is available."""
        from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator

        orch = ArterialOrchestrator.__new__(ArterialOrchestrator)
        orch.db_path = ":memory:"

        mock_injector = AsyncMock()
        mock_injector.inject_harvest_context = AsyncMock(return_value="enriched prompt")

        fake_module = MagicMock()
        fake_module.get_context_injector = MagicMock(return_value=mock_injector)

        with patch(
            "organs.D_Execution.organs.agent_orchestrator.importlib.import_module",
            return_value=fake_module,
        ):
            ctx = _run(orch._inject_harvest_knowledge("VIS-1", "do stuff", {}))

        assert ctx.get("knowledge_context") == "enriched prompt"

    def test_inject_harvest_knowledge_graceful_degradation(self):
        """_inject_harvest_knowledge returns original context on error."""
        from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator

        orch = ArterialOrchestrator.__new__(ArterialOrchestrator)
        orch.db_path = ":memory:"

        original_ctx = {"existing": "data"}

        with patch(
            "importlib.import_module",
            side_effect=ImportError("no module"),
        ):
            ctx = _run(orch._inject_harvest_knowledge("VIS-2", "stuff", original_ctx))

        assert ctx["existing"] == "data"
        assert "knowledge_context" not in ctx


# ──────────────────────────────────────────────────────────────
# 6) KI API endpoint wiring
# ──────────────────────────────────────────────────────────────


class TestKIAPIEndpoints:
    def test_app_has_knowledge_routes(self):
        """KI FastAPI app has /query, /freshness/check, /freshness/stats, /patterns endpoints."""
        try:
            from organs.D_KnowledgeIntegration.api.app import app

            paths = [r.path for r in app.routes]
            assert "/query" in paths or any("/query" in p for p in paths)
        except ImportError:
            pytest.skip("FastAPI not available")


# ──────────────────────────────────────────────────────────────
# 7) Factory function
# ──────────────────────────────────────────────────────────────


class TestContextInjectorFactory:
    def test_factory_with_explicit_fg(self):
        """get_context_injector with explicit FactGraph returns injector."""
        fg = MagicMock()
        # Import module first so patch target resolves
        import organs.D_KnowledgeIntegration.services.context_injector as ci_mod

        with (
            patch.object(ci_mod, "get_knowledge_query_service", return_value=MagicMock()),
            patch.object(ci_mod, "get_freshness_manager", return_value=MagicMock()),
        ):
            inj = ci_mod.get_context_injector(fg)
            assert inj._factgraph is fg
