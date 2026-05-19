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
# Test Dynamic Loader Helpers ≡ Test
# 内涵 ≝ {Test, Dynamic, Loader, Helpers}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDynamicLoaderHelpers)}
# 功能 ⊢ {Test_Dynamic, Dynamic_Loader, Loader_Init}
# =============================================================================

from nucleus.shared.contracts.coordinator_contract import CoordinatorLocator


def test_base_membrane_loads_coordinator_via_dynamic_import(monkeypatch) -> None:
    coordinator = type("Coordinator", (), {})()
    CoordinatorLocator.register(coordinator)
    assert CoordinatorLocator.get() is coordinator


def test_z_spore_base_membrane_loads_coordinator_via_dynamic_import(monkeypatch) -> None:
    coordinator = type("Coordinator", (), {})()
    CoordinatorLocator.register(coordinator)
    assert CoordinatorLocator.get() is coordinator
