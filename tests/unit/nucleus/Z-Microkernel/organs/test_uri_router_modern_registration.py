"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Modern import-path regression tests for URIRouter auto-registration.
Tags:
  - tests
  - uri-router
  - execution
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

import importlib
import types

from nucleus.Z_Microkernel.organs.uri_router import URIRouter


def test_router_registers_execution_coordinator_via_package_imports() -> None:
    """execution/coordinator must remain registered under package imports."""
    router = URIRouter()
    routes = router.list_routes()

    assert "execution" in routes
    assert "coordinator" in routes["execution"]


def test_shared_router_auto_register_uses_dynamic_module_loading(monkeypatch) -> None:
    """Shared router should register execution handlers via runtime module loading."""
    router_module = importlib.import_module("nucleus.Z_Microkernel.mesh.routing.uri_router")

    class _Coordinator:
        @staticmethod
        async def call(uri: str, params: dict | None = None) -> dict[str, object]:
            return {"uri": uri, "params": params or {}}

    class _Dispatcher:
        @staticmethod
        def call(*_args, **_kwargs) -> str:
            return "ok"

    orchestrator = object()

    module_map = {
        "organs.D_Execution.organs.execution_coordinator": types.SimpleNamespace(Coordinator=_Coordinator),
        "organs.D_Execution.organs.agent_orchestrator": types.SimpleNamespace(Orchestrator=orchestrator),
        "organs.D_Execution.organs.tool_dispatcher": types.SimpleNamespace(Dispatcher=_Dispatcher),
    }

    def fake_import(name: str) -> object:
        if name in module_map:
            return module_map[name]
        raise ImportError(name)

    monkeypatch.setattr(router_module.importlib, "import_module", fake_import)

    router = router_module.URIRouter(config={"auto_register": True})

    assert router.routes["execution"]["coordinator"] is _Coordinator.call
    assert router.routes["agent"]["orchestrator"] is orchestrator
    assert router.routes["tool"]["dispatcher"] is _Dispatcher.call
