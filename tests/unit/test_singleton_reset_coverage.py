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
# Test Singleton Reset Coverage ≡ Test
# 内涵 ≝ {Test, Singleton, Reset, Coverage}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSingletonResetCoverage)}
# 功能 ⊢ {Test_Singleton, Singleton_Reset, Reset_Init}
# =============================================================================

# ---
# domain: tests
# layer: test
# status: active
# ---

import importlib
import sqlite3
import sys
from types import ModuleType

import pytest

from tests.conftest import reset_bos_singletons


def test_reset_bos_singletons_clears_synapse_router_singleton() -> None:
    router_module = importlib.import_module("nucleus.Z_Microkernel.mesh.synapse.router")
    router_module._global_router = object()

    reset_bos_singletons()

    assert router_module._global_router is None


def test_reset_bos_singletons_clears_node_registry_singleton() -> None:
    registry_module = importlib.import_module("nucleus.Z_Microkernel.mesh.discovery.node_registry")
    registry_module._registry_instance = object()

    reset_bos_singletons()

    assert registry_module._registry_instance is None


def test_reset_bos_singletons_resets_fact_graph_aliases_for_flat_and_canonical_modules(
    monkeypatch,
) -> None:
    provider_module = ModuleType("organs.D_Memory.organs.fact_graph")

    class _FactGraph:
        pass

    provider_module.FactGraph = _FactGraph
    provider_module.Graph = object()
    legacy_module = ModuleType("fact_graph")
    legacy_module.Graph = object()

    monkeypatch.setitem(sys.modules, "organs.D_Memory.organs.fact_graph", provider_module)
    monkeypatch.setitem(sys.modules, "fact_graph", legacy_module)

    reset_bos_singletons()

    assert isinstance(provider_module.Graph, _FactGraph)
    assert isinstance(legacy_module.Graph, _FactGraph)


def test_reset_bos_singletons_resets_router_aliases_for_flat_and_canonical_modules(
    monkeypatch,
) -> None:
    provider_module = ModuleType("nucleus.Z_Microkernel.mesh.routing.uri_router")

    class _URIRouter:
        pass

    provider_module.URIRouter = _URIRouter
    provider_module.Router = object()
    legacy_module = ModuleType("uri_router")
    legacy_module.Router = object()

    monkeypatch.setitem(
        sys.modules,
        "nucleus.Z_Microkernel.mesh.routing.uri_router",
        provider_module,
    )
    monkeypatch.setitem(sys.modules, "uri_router", legacy_module)

    reset_bos_singletons()

    assert isinstance(provider_module.Router, _URIRouter)
    assert isinstance(legacy_module.Router, _URIRouter)


def test_reset_bos_singletons_restores_canonical_uri_router_lazy_proxy() -> None:
    router_module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
    router_module._router_singleton = object()
    router_module.Router = object()

    reset_bos_singletons()

    assert router_module._router_singleton is None
    assert router_module.Router.__class__.__name__ == "_LazyRouterProxy"


def test_reset_bos_singletons_restores_canonical_fact_graph_lazy_proxy() -> None:
    fact_graph_module = importlib.import_module("organs.D_Memory.organs.fact_graph")
    original_graph = fact_graph_module.Graph
    original_singleton = fact_graph_module._fact_graph_singleton

    fact_graph_module.Graph = object()
    fact_graph_module._fact_graph_singleton = object()

    try:
        reset_bos_singletons()

        assert fact_graph_module._fact_graph_singleton is None
        assert fact_graph_module.Graph.__class__.__name__ == "_LazyFactGraphProxy"
    finally:
        fact_graph_module.Graph = original_graph
        fact_graph_module._fact_graph_singleton = original_singleton


def test_reset_bos_singletons_clears_fact_graph_overrides() -> None:
    fact_graph_module = importlib.import_module("organs.D_Memory.organs.fact_graph")
    original_graph = fact_graph_module.Graph
    original_singleton = fact_graph_module._fact_graph_singleton
    original_overrides = dict(fact_graph_module._fact_graph_overrides)

    fact_graph_module._fact_graph_singleton = None
    fact_graph_module.Graph = fact_graph_module._LazyFactGraphProxy()
    fact_graph_module.Graph.db_path = "/tmp/polluted-fact-graph.db"

    try:
        reset_bos_singletons()

        assert fact_graph_module._fact_graph_overrides == {}
    finally:
        fact_graph_module.Graph = original_graph
        fact_graph_module._fact_graph_singleton = original_singleton
        fact_graph_module._fact_graph_overrides.clear()
        fact_graph_module._fact_graph_overrides.update(original_overrides)


def test_reset_bos_singletons_resets_execution_coordinator_aliases_for_flat_and_canonical_modules(
    monkeypatch,
) -> None:
    provider_module = ModuleType("organs.D_Execution.organs.execution_coordinator")

    class _ExecutionCoordinator:
        def call(self, *_args, **_kwargs):
            return {"status": "ok"}

    provider_module.ExecutionCoordinator = _ExecutionCoordinator
    provider_module.Coordinator = object()
    legacy_module = ModuleType("execution_coordinator")
    legacy_module.Coordinator = object()

    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.execution_coordinator",
        provider_module,
    )
    monkeypatch.setitem(sys.modules, "execution_coordinator", legacy_module)

    reset_bos_singletons()

    assert isinstance(provider_module.Coordinator, _ExecutionCoordinator)
    assert isinstance(legacy_module.Coordinator, _ExecutionCoordinator)


def test_reset_bos_singletons_resets_spore_env_resolver_singleton(monkeypatch) -> None:
    env_module = ModuleType("nucleus.Z_Spore.engine.env_resolver")

    class _EnvResolver:
        _instance = object()

    env_module.EnvResolver = _EnvResolver
    monkeypatch.setitem(sys.modules, "nucleus.Z_Spore.engine.env_resolver", env_module)

    reset_bos_singletons()

    assert env_module.EnvResolver._instance is None


def test_reset_bos_singletons_resets_meta_protocol_service_singleton(monkeypatch) -> None:
    service_module = ModuleType("nucleus.Z_Microkernel.organs.meta_protocol.service")

    class _MetaProtocolService:
        _instance = object()

    service_module.MetaProtocolService = _MetaProtocolService
    monkeypatch.setitem(
        sys.modules,
        "nucleus.Z_Microkernel.organs.meta_protocol.service",
        service_module,
    )

    reset_bos_singletons()

    assert service_module.MetaProtocolService._instance is None


def test_reset_bos_singletons_clears_engine_persistence_provider_state(monkeypatch) -> None:
    provider_module = ModuleType("nucleus.Z_Microkernel.engine.persistence_provider")
    connection = sqlite3.connect(":memory:")
    provider_module._queues = {"demo": object()}
    provider_module._MEMORY_CONNECTIONS = {":memory:": connection}
    monkeypatch.setitem(
        sys.modules,
        "nucleus.Z_Microkernel.engine.persistence_provider",
        provider_module,
    )

    try:
        reset_bos_singletons()

        assert provider_module._queues == {}
        assert provider_module._MEMORY_CONNECTIONS == {}
        with pytest.raises(sqlite3.ProgrammingError):
            connection.execute("SELECT 1")
    finally:
        try:
            connection.close()
        except sqlite3.ProgrammingError:
            pass
