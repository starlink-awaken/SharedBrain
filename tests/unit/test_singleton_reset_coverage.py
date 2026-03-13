# ---
# domain: tests
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib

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
