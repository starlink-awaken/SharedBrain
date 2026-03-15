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

import asyncio
import importlib
import types
from pathlib import Path

import pytest

from nucleus.Z_Microkernel.organs.uri_router import URIRouter

PROJECT_ROOT = Path(__file__).resolve().parents[5]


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


def test_router_registers_memory_routes_via_domain_registrar() -> None:
    router = URIRouter()
    routes = router.list_routes()

    assert "memory" in routes
    for resource in ("gateway", "workspace", "fact", "write", "query", "forget", "resolve"):
        assert resource in routes["memory"]


def test_router_source_delegates_memory_registration_to_registrar() -> None:
    source = (
        PROJECT_ROOT / "nucleus/Z-Microkernel/organs/uri_router.py"
    ).read_text(encoding="utf-8")

    assert "organs.D_Memory.organs.main_controller" not in source
    assert "organs.D_Memory.organs.fact_graph" not in source
    assert "organs.D_Memory.organs.uri_registrar" in source


def test_router_domain_registration_skips_optional_gateway_import_failures(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")

    def _missing_gateway(_router: object) -> None:
        raise ImportError("gateway registrar unavailable")

    monkeypatch.setattr(module, "_register_gateway_domain_routes", _missing_gateway)

    router = module.URIRouter()
    router._register_domain_routes()


def test_router_domain_registration_bubbles_unexpected_gateway_runtime_errors(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")

    def _broken_gateway(_router: object) -> None:
        raise RuntimeError("gateway registration boom")

    monkeypatch.setattr(module, "_register_gateway_domain_routes", _broken_gateway)

    router = module.URIRouter()
    with pytest.raises(RuntimeError, match="gateway registration boom"):
        router._register_domain_routes()


def test_router_call_ignores_slo_recorder_runtime_errors(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")

    class _BrokenRecorder:
        def record(self, *_args: object, **_kwargs: object) -> None:
            raise RuntimeError("slo recorder boom")

    async def _handler(_uri: str, _params: dict[str, object] | None = None) -> dict[str, str]:
        return {"status": "ok"}

    router = module.URIRouter()
    router.register("safe", "handler", _handler)

    module._slo_recorder = _BrokenRecorder()
    module._trace_integrator = None
    try:
        result = asyncio.run(router.call("bos://safe/handler", {}))
    finally:
        module._slo_recorder = None

    assert result == {"status": "ok"}
