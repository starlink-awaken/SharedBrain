from __future__ import annotations

"""
---
Type: test
Status: ACTIVE
Layer: L0
Summary: 'Unit tests for Dependency Graph Registry'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dependency Graph Registry ≡ Test
# 内涵 ≝ {Test, Dependency, Graph, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDependencyGraphRegistry)}
# 功能 ⊢ {Test_Dependency, Dependency_Graph, Graph_Init}
# =============================================================================


import pytest

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.dependency_graph_registry import (
    DependencyGraphRegistry,
    DependencyNode,
)


@pytest.fixture()
def registry() -> DependencyGraphRegistry:
    return DependencyGraphRegistry()


class TestRegisterModule:
    def test_registry_is_not_a_base_membrane_consumer(
        self, registry: DependencyGraphRegistry
    ) -> None:
        assert not isinstance(registry, BaseMembrane)

    def test_register_module(self, registry: DependencyGraphRegistry) -> None:
        node = DependencyNode(module_name="auth", layer="organ", domain="D-Immunity")
        registry.register_module(node)
        assert registry.get_dependencies("auth") == []

    def test_register_module_with_deps(self, registry: DependencyGraphRegistry) -> None:
        node = DependencyNode(module_name="api", layer="organ", domain="D-Gateway", dependencies=["auth", "db"])
        registry.register_module(node)
        assert registry.get_dependencies("api") == ["auth", "db"]


class TestGetDependencies:
    def test_get_dependencies(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("svc", "organ", "D-Exec", ["lib_a", "lib_b"]))
        assert registry.get_dependencies("svc") == ["lib_a", "lib_b"]

    def test_get_dependencies_unknown(self, registry: DependencyGraphRegistry) -> None:
        assert registry.get_dependencies("nonexistent") == []


class TestGetTransitiveDependencies:
    def test_get_transitive_dependencies(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("A", "organ", "D1", ["B"]))
        registry.register_module(DependencyNode("B", "organ", "D1", ["C"]))
        registry.register_module(DependencyNode("C", "organ", "D1"))
        assert registry.get_transitive_dependencies("A") == {"B", "C"}

    def test_get_transitive_dependencies_empty(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("X", "organ", "D1"))
        assert registry.get_transitive_dependencies("X") == set()

    def test_get_transitive_dependencies_unknown(self, registry: DependencyGraphRegistry) -> None:
        assert registry.get_transitive_dependencies("missing") == set()


class TestDetectCycles:
    def test_detect_cycles_no_cycle(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("A", "organ", "D1", ["B"]))
        registry.register_module(DependencyNode("B", "organ", "D1", ["C"]))
        registry.register_module(DependencyNode("C", "organ", "D1"))
        assert registry.detect_cycles() == []

    def test_detect_cycles_simple(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("A", "organ", "D1", ["B"]))
        registry.register_module(DependencyNode("B", "organ", "D1", ["A"]))
        cycles = registry.detect_cycles()
        assert len(cycles) >= 1
        cycle_sets = [set(c[:-1]) for c in cycles]
        assert {"A", "B"} in cycle_sets

    def test_detect_cycles_complex(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("A", "organ", "D1", ["B"]))
        registry.register_module(DependencyNode("B", "organ", "D1", ["C"]))
        registry.register_module(DependencyNode("C", "organ", "D1", ["A"]))
        cycles = registry.detect_cycles()
        assert len(cycles) >= 1
        cycle_sets = [set(c[:-1]) for c in cycles]
        assert {"A", "B", "C"} in cycle_sets


class TestGetDependencyDepth:
    def test_get_dependency_depth_zero(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("leaf", "organ", "D1"))
        assert registry.get_dependency_depth("leaf") == 0

    def test_get_dependency_depth_chain(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("A", "organ", "D1", ["B"]))
        registry.register_module(DependencyNode("B", "organ", "D1", ["C"]))
        registry.register_module(DependencyNode("C", "organ", "D1"))
        assert registry.get_dependency_depth("A") == 2

    def test_get_dependency_depth_unknown(self, registry: DependencyGraphRegistry) -> None:
        assert registry.get_dependency_depth("ghost") == -1


class TestGetDependents:
    def test_get_dependents(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("A", "organ", "D1"))
        registry.register_module(DependencyNode("B", "organ", "D1", ["A"]))
        registry.register_module(DependencyNode("C", "organ", "D1", ["A"]))
        assert registry.get_dependents("A") == ["B", "C"]

    def test_get_dependents_none(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("lonely", "organ", "D1"))
        assert registry.get_dependents("lonely") == []


class TestValidateLayerRules:
    def test_validate_layer_rules_valid(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("svc", "organ", "D1", ["router"]))
        registry.register_module(DependencyNode("router", "microkernel", "Z-MK"))
        violations = registry.validate_layer_rules(["organ", "microkernel", "core", "spore"])
        assert violations == []

    def test_validate_layer_rules_violation(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("core_mod", "core", "Z-Core", ["organ_mod"]))
        registry.register_module(DependencyNode("organ_mod", "organ", "D1"))
        violations = registry.validate_layer_rules(["organ", "microkernel", "core", "spore"])
        assert len(violations) == 1
        assert "core_mod" in violations[0]
        assert "organ_mod" in violations[0]
        assert "violates layer order" in violations[0]


class TestGetBottlenecks:
    def test_get_bottlenecks(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("core_lib", "core", "Z-Core"))
        for i in range(6):
            registry.register_module(DependencyNode(f"mod_{i}", "organ", "D1", ["core_lib"]))
        bottlenecks = registry.get_bottlenecks(threshold=5)
        assert "core_lib" in bottlenecks

    def test_get_bottlenecks_below_threshold(self, registry: DependencyGraphRegistry) -> None:
        registry.register_module(DependencyNode("lib", "core", "Z-Core"))
        registry.register_module(DependencyNode("a", "organ", "D1", ["lib"]))
        registry.register_module(DependencyNode("b", "organ", "D1", ["lib"]))
        assert registry.get_bottlenecks(threshold=5) == []
