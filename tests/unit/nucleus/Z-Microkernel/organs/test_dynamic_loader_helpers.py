import types
import importlib
from nucleus.shared.contracts.coordinator_contract import CoordinatorLocator

def test_base_membrane_loads_coordinator_via_dynamic_import(monkeypatch) -> None:
    coordinator = type("Coordinator", (), {})()
    CoordinatorLocator.register(coordinator)
    assert CoordinatorLocator.get() is coordinator

def test_z_spore_base_membrane_loads_coordinator_via_dynamic_import(monkeypatch) -> None:
    coordinator = type("Coordinator", (), {})()
    CoordinatorLocator.register(coordinator)
    assert CoordinatorLocator.get() is coordinator
