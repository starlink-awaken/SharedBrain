from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: tests/unit
Summary: Regression tests for dynamic loader helpers used to avoid reverse-layer imports.
---
"""

import importlib
import types


def test_base_membrane_loads_coordinator_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.base_membrane")

    coordinator = type("Coordinator", (), {})
    fake_module = types.SimpleNamespace(Coordinator=coordinator)

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    assert module._load_coordinator_class() is coordinator


def test_event_interface_loads_event_bus_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.event_interface")

    event_bus = type("EventBus", (), {})
    fake_module = types.SimpleNamespace(EventBus=event_bus)

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    assert module._load_event_bus_class() is event_bus


def test_z_spore_base_membrane_loads_coordinator_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Spore.init.base_membrane")

    coordinator = type("Coordinator", (), {})
    fake_module = types.SimpleNamespace(Coordinator=coordinator)

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    assert module._load_coordinator_class() is coordinator
