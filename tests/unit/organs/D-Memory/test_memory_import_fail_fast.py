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
# Test Memory Import Fail Fast ≡ Test
# 内涵 ≝ {Test, Memory, Import, Fail, Fast}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMemoryImportFailFast)}
# 功能 ⊢ {Test_Memory, Memory_Import, Import_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: unit test
# status: active
# ---

import sys
import types
from pathlib import Path

import pytest

from tests.unit.bootstrap import load_module_from_path


def _assert_module_fails_fast(
    monkeypatch: pytest.MonkeyPatch,
    *,
    module_name: str,
    relative_path: str,
    expected_message: str,
    preloaded_modules: dict[str, types.ModuleType] | None = None,
) -> None:
    module_path = Path(__file__).parents[4] / relative_path
    original_import = __import__

    if preloaded_modules:
        for preloaded_name, preloaded_module in preloaded_modules.items():
            monkeypatch.setitem(sys.modules, preloaded_name, preloaded_module)

    def _failing_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "nucleus.Z_Microkernel.organs.base_membrane":
            raise ImportError("synthetic missing BaseMembrane")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.delitem(sys.modules, module_name, raising=False)
    monkeypatch.setattr("builtins.__import__", _failing_import)

    try:
        with pytest.raises(RuntimeError, match=expected_message):
            load_module_from_path(module_name, module_path)
    finally:
        # Keep fail-fast tests isolated from later import-coverage checks for this module.
        if module_name == "nucleus.Z_Microkernel.organs.federated_slo_manager":
            sys.modules.pop(module_name, None)


def _assert_module_imports_without_base_membrane_dependency(
    monkeypatch: pytest.MonkeyPatch,
    *,
    module_name: str,
    relative_path: str,
) -> None:
    module_path = Path(__file__).parents[4] / relative_path
    original_import = __import__

    def _failing_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "nucleus.Z_Microkernel.organs.base_membrane":
            raise ImportError("synthetic missing BaseMembrane")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.delitem(sys.modules, module_name, raising=False)
    monkeypatch.setattr("builtins.__import__", _failing_import)

    module = load_module_from_path(module_name, module_path)
    assert module is not None


def test_knowledge_linker_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.knowledge_linker",
        relative_path="organs/D_Memory/organs/knowledge_linker.py",
        expected_message="KnowledgeLinker requires BaseMembrane",
    )


def test_forgetting_curve_engine_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.forgetting_curve_engine",
        relative_path="organs/D_Memory/organs/forgetting_curve_engine.py",
        expected_message="ForgettingCurveEngine requires BaseMembrane",
    )


def test_output_reshaper_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.output_reshaper",
        relative_path="organs/D_Memory/organs/output_reshaper.py",
        expected_message="OutputReshaper requires BaseMembrane",
    )


def test_memory_synapse_adapter_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    holo_memory_stub = types.ModuleType("organs.D_Memory.organs.holo_memory")

    class _StubHoloMemory:
        pass

    holo_memory_stub.HoloMemory = _StubHoloMemory

    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.memory_synapse_adapter",
        relative_path="organs/D_Memory/organs/memory_synapse_adapter.py",
        expected_message="MemorySynapseAdapter requires BaseMembrane",
        preloaded_modules={
            "organs.D_Memory.organs.holo_memory": holo_memory_stub,
        },
    )


def test_role_cache_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.role_cache",
        relative_path="organs/D_Memory/organs/role_cache.py",
        expected_message="RoleCache requires BaseMembrane",
    )


def test_archetype_loader_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.archetype_loader",
        relative_path="organs/D_Memory/organs/archetype_loader.py",
        expected_message="ArchetypeLoader requires BaseMembrane",
    )


def test_session_storage_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.session_storage",
        relative_path="organs/D_Memory/organs/session_storage.py",
        expected_message="SessionStorage requires BaseMembrane",
    )


def test_memory_gateway_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.memory_gateway",
        relative_path="organs/D_Memory/organs/memory_gateway.py",
        expected_message="MemoryGateway requires BaseMembrane",
    )


def test_legacy_keeper_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.legacy_keeper",
        relative_path="organs/D_Memory/organs/legacy_keeper.py",
        expected_message="LegacyKeeper requires BaseMembrane",
    )


def test_harvest_scheduler_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.harvest_scheduler",
        relative_path="organs/D_Memory/organs/harvest_scheduler.py",
        expected_message="MemoryHarvestScheduler requires BaseMembrane",
    )


def test_retrieval_quality_metrics_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.retrieval_quality_metrics",
        relative_path="organs/D_Memory/organs/retrieval_quality_metrics.py",
        expected_message="RetrievalQualityMetrics requires BaseMembrane",
    )


def test_fact_graph_index_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.fact_graph_index",
        relative_path="organs/D_Memory/organs/fact_graph_index.py",
        expected_message="ClosureTableIndex requires BaseMembrane",
    )


def test_session_energy_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.session_energy",
        relative_path="organs/D_Memory/organs/session_energy.py",
        expected_message="SessionEnergyManager requires BaseMembrane",
    )


def test_role_manager_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.role_manager",
        relative_path="organs/D_Memory/organs/role_manager.py",
        expected_message="RoleManager requires BaseMembrane",
    )


def test_role_memory_manager_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.role_memory_manager",
        relative_path="organs/D_Memory/organs/role_memory_manager.py",
        expected_message="RoleMemoryManager requires BaseMembrane",
    )


def test_role_storage_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.role_storage",
        relative_path="organs/D_Memory/organs/role_storage.py",
        expected_message="RoleStorage requires BaseMembrane",
    )


def test_session_adapter_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.session_adapter",
        relative_path="organs/D_Memory/organs/session_adapter.py",
        expected_message="EnhancedSessionAdapter requires BaseMembrane",
    )


def test_capability_matrix_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="nucleus.Z_Microkernel.organs.capability_matrix",
        relative_path="nucleus/Z_Microkernel/organs/capability_matrix.py",
        expected_message="CapabilityMatrix requires BaseMembrane",
    )


def test_health_check_probe_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="nucleus.Z_Microkernel.organs.health_check_probe",
        relative_path="nucleus/Z_Microkernel/organs/health_check_probe.py",
        expected_message="HealthCheckProbe requires BaseMembrane",
    )


def test_service_discovery_registry_import_does_not_require_base_membrane(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_imports_without_base_membrane_dependency(
        monkeypatch,
        module_name="nucleus.Z_Microkernel.organs.service_discovery_registry",
        relative_path="nucleus/Z_Microkernel/organs/service_discovery_registry.py",
    )


def test_synapse_hot_reload_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="nucleus.Z_Microkernel.organs.synapse_hot_reload",
        relative_path="nucleus/Z_Microkernel/organs/synapse_hot_reload.py",
        expected_message="SynapseHotReload requires BaseMembrane",
    )


def test_circuit_breaker_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="nucleus.Z_Microkernel.organs.circuit_breaker",
        relative_path="nucleus/Z_Microkernel/organs/circuit_breaker.py",
        expected_message="CircuitBreaker requires BaseMembrane",
    )


def test_embedding_engine_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.embedding_engine",
        relative_path="organs/D_Memory/organs/embedding_engine.py",
        expected_message="EmbeddingEngine requires BaseMembrane",
    )


def test_enhanced_session_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.enhanced_session",
        relative_path="organs/D_Memory/organs/enhanced_session.py",
        expected_message="InMemorySessionStorage requires BaseMembrane",
    )


def test_role_runtime_state_sqlite_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.role_runtime_state_sqlite",
        relative_path="organs/D_Memory/organs/role_runtime_state_sqlite.py",
        expected_message="SQLiteRoleStateStore requires BaseMembrane",
    )


def test_context_sandbox_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.services.context_sandbox",
        relative_path="organs/D_Memory/organs/services/context_sandbox.py",
        expected_message="ContextSandbox requires BaseMembrane",
    )


def test_memory_sifter_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.services.memory_sifter",
        relative_path="organs/D_Memory/organs/services/memory_sifter.py",
        expected_message="MemorySifter requires BaseMembrane",
    )


def test_holo_memory_api_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fact_graph_stub = types.ModuleType("organs.D_Memory.organs.fact_graph")
    holo_memory_stub = types.ModuleType("organs.D_Memory.organs.holo_memory")

    class _StubFactGraph:
        pass

    class _StubHoloMemory:
        pass

    fact_graph_stub.FactGraph = _StubFactGraph
    holo_memory_stub.HoloMemory = _StubHoloMemory

    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.holo_memory_api",
        relative_path="organs/D_Memory/organs/holo_memory_api.py",
        expected_message="HoloMemoryAPI requires BaseMembrane",
        preloaded_modules={
            "organs.D_Memory.organs.fact_graph": fact_graph_stub,
            "organs.D_Memory.organs.holo_memory": holo_memory_stub,
        },
    )


def test_graph_closure_table_index_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.graph.closure_table_index",
        relative_path="organs/D_Memory/organs/graph/closure_table_index.py",
        expected_message="ClosureTableIndex requires BaseMembrane",
    )


def test_graph_fact_index_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    closure_table_stub = types.ModuleType(
        "organs.D_Memory.organs.graph.closure_table_index"
    )

    class _StubClosureTableIndex:
        pass

    closure_table_stub.ClosureTableIndex = _StubClosureTableIndex

    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.graph.fact_index",
        relative_path="organs/D_Memory/organs/graph/fact_index.py",
        expected_message="FactIndex requires BaseMembrane",
        preloaded_modules={
            "organs.D_Memory.organs.graph.closure_table_index": closure_table_stub,
        },
    )


def test_config_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.config",
        relative_path="organs/D_Memory/organs/config.py",
        expected_message="BosConfig requires BaseMembrane",
    )


def test_unified_control_plane_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="nucleus.Z_Microkernel.organs.unified_control_plane",
        relative_path="nucleus/Z_Microkernel/organs/unified_control_plane.py",
        expected_message="UnifiedControlPlane requires BaseMembrane",
    )


def test_federated_slo_manager_import_does_not_require_base_membrane(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_imports_without_base_membrane_dependency(
        monkeypatch,
        module_name="nucleus.Z_Microkernel.organs.federated_slo_manager",
        relative_path="nucleus/Z_Microkernel/organs/federated_slo_manager.py",
    )


def test_nks_task_planner_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.nks_task_planner",
        relative_path="organs/D_Memory/organs/nks_task_planner.py",
        expected_message="NKSTaskPlanner requires BaseMembrane",
    )


def test_tree_sitter_extractor_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.nks.tree_sitter_extractor",
        relative_path="organs/D_Memory/organs/nks/tree_sitter_extractor.py",
        expected_message="TreeSitterExtractor requires BaseMembrane",
    )


def test_vector_memory_gateway_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Memory.organs.vector_memory_gateway",
        relative_path="organs/D_Memory/organs/vector_memory_gateway.py",
        expected_message="VectorMemoryGateway requires BaseMembrane",
    )
