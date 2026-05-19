from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Uri Router Modern Registration ≡ Test
# 内涵 ≝ {Test, Uri, Router, Modern, Registration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUriRouterModernRegistration)}
# 功能 ⊢ {Test_Uri, Uri_Router, Router_Init}
# =============================================================================



import asyncio
import importlib
import types
from pathlib import Path

import pytest

from nucleus.Z_Microkernel.organs.uri_router import CoreRouteRegistrationError, URIRouter

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_router_registers_execution_coordinator_via_package_imports() -> None:
    """execution/coordinator must remain registered under package imports."""
    router = URIRouter()
    routes = router.list_routes()

    assert "execution" in routes
    assert "coordinator" in routes["execution"]


def test_router_init_fails_closed_when_core_execution_import_fails(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
    real_import = module.importlib.import_module

    def fake_import(name: str) -> object:
        if name == "organs.D_Execution.organs.execution_coordinator":
            raise ImportError("coordinator module unavailable")
        return real_import(name)

    monkeypatch.setattr(module.importlib, "import_module", fake_import)

    with pytest.raises(CoreRouteRegistrationError, match="organs\\.D_Execution\\.organs\\.execution_coordinator.*Coordinator"):
        module.URIRouter()


def test_router_init_fails_closed_when_core_execution_binding_fails(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
    real_import = module.importlib.import_module

    class _Coordinator:
        @staticmethod
        async def call(uri: str, params: dict | None = None) -> dict[str, object]:
            return {"uri": uri, "params": params or {}}

    orchestrator = object()
    broken_dispatcher = types.SimpleNamespace()

    module_map = {
        "organs.D_Execution.organs.execution_coordinator": types.SimpleNamespace(
            Coordinator=_Coordinator
        ),
        "organs.D_Execution.organs.agent_orchestrator": types.SimpleNamespace(
            Orchestrator=orchestrator
        ),
        "organs.D_Execution.organs.tool_dispatcher": types.SimpleNamespace(
            Dispatcher=broken_dispatcher
        ),
    }

    def fake_import(name: str) -> object:
        if name in module_map:
            return module_map[name]
        return real_import(name)

    monkeypatch.setattr(module.importlib, "import_module", fake_import)

    with pytest.raises(CoreRouteRegistrationError, match="organs\\.D_Execution\\.organs\\.tool_dispatcher.*Dispatcher.*call"):
        module.URIRouter()


def test_router_init_fails_closed_when_core_execution_handler_attr_is_not_callable(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
    real_import = module.importlib.import_module

    class _Coordinator:
        @staticmethod
        async def call(uri: str, params: dict | None = None) -> dict[str, object]:
            return {"uri": uri, "params": params or {}}

    class _Dispatcher:
        @staticmethod
        def call(*_args, **_kwargs) -> str:
            return "ok"

    module_map = {
        "organs.D_Execution.organs.execution_coordinator": types.SimpleNamespace(
            Coordinator=_Coordinator
        ),
        "organs.D_Execution.organs.agent_orchestrator": types.SimpleNamespace(
            Orchestrator=object()
        ),
        "organs.D_Execution.organs.tool_dispatcher": types.SimpleNamespace(
            Dispatcher=types.SimpleNamespace(call="not-callable")
        ),
    }

    def fake_import(name: str) -> object:
        if name in module_map:
            return module_map[name]
        return real_import(name)

    monkeypatch.setattr(module.importlib, "import_module", fake_import)

    with pytest.raises(
        CoreRouteRegistrationError,
        match="organs\\.D_Execution\\.organs\\.tool_dispatcher.*Dispatcher.*call.*must be callable",
    ):
        module.URIRouter()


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
        "organs.D_Execution.organs.execution_coordinator": types.SimpleNamespace(
            Coordinator=_Coordinator
        ),
        "organs.D_Execution.organs.agent_orchestrator": types.SimpleNamespace(
            Orchestrator=orchestrator
        ),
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
    router._register_domain_routes()
    routes = router.list_routes()

    assert "memory" in routes
    for resource in ("gateway", "workspace", "fact", "write", "query", "forget", "resolve"):
        assert resource in routes["memory"]


def test_router_registers_continuity_contract_routes_via_domain_registrar() -> None:
    router = URIRouter()
    router._register_domain_routes()
    routes = router.list_routes()

    assert "continuity" in routes
    for resource in ("session/store", "session/restore", "session/sync", "session/recover"):
        assert resource in routes["continuity"]


def test_router_registers_hive_routes_via_governance_registrar() -> None:
    router = URIRouter()
    router._register_domain_routes()
    routes = router.list_routes()

    assert "hive" in routes
    for resource in ("members", "share", "delegate", "revoke", "deliberate", "federate", "insights"):
        assert resource in routes["hive"]


@pytest.mark.asyncio
async def test_router_call_returns_approval_required_for_cluster_federation_without_receipt() -> None:
    router = URIRouter()

    result = await router.call(
        "bos://hive/federate/init_round",
        {
            "participant_twin_ids": ["family-alpha", "family-beta"],
            "governance_scope": "cluster",
            "consent_acknowledged": True,
        },
    )

    assert result["status"] == "approval_required"
    assert result["approval_type"] == "governance"
    assert result["governance_scope"] == "cluster"
    assert "proposal_id" in result


@pytest.mark.asyncio
async def test_router_call_allows_cluster_federation_with_explicit_receipt() -> None:
    router = URIRouter()

    result = await router.call(
        "bos://hive/federate/init_round",
        {
            "participant_twin_ids": ["family-alpha", "family-beta"],
            "governance_scope": "cluster",
            "consent_acknowledged": True,
            "approval_receipt": "approval-123",
        },
    )

    assert result["status"] == "success"
    assert result["governance_scope"] == "cluster"
    assert result["round"]["participants"] == ["family-alpha", "family-beta"]


def test_router_source_delegates_memory_registration_to_registrar() -> None:
    source = (PROJECT_ROOT / "nucleus/Z-Microkernel/organs/uri_router.py").read_text(
        encoding="utf-8"
    )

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

    with pytest.raises(RuntimeError, match="gateway registration boom"):
        module.URIRouter()


_ALL_DOMAIN_HELPERS = [
    ("Gateway", "_register_gateway_domain_routes"),
    ("Memory", "_register_memory_domain_routes"),
    ("Immunity", "_register_immunity_domain_routes"),
    ("Economy", "_register_economy_domain_routes"),
    ("Genesis", "_register_genesis_domain_routes"),
    ("Governance", "_register_governance_domain_routes"),
]


def test_register_domain_routes_calls_all_six_domains(monkeypatch) -> None:
    """All 6 domain registrars are invoked by _register_domain_routes."""
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")

    called: list[str] = []

    def _make_spy(name: str):
        def _spy(_router: object) -> None:
            called.append(name)

        return _spy

    for domain_name, helper_attr in _ALL_DOMAIN_HELPERS:
        monkeypatch.setattr(module, helper_attr, _make_spy(domain_name))

    router = module.URIRouter()
    called.clear()
    router._register_domain_routes()

    assert called == ["Gateway", "Memory", "Immunity", "Economy", "Genesis", "Governance"]


def test_register_domain_routes_skips_failing_domain_without_blocking_others(monkeypatch) -> None:
    """A single domain ImportError must not prevent subsequent domains from registering."""
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")

    called: list[str] = []

    def _make_spy(name: str):
        def _spy(_router: object) -> None:
            called.append(name)

        return _spy

    def _broken_memory(_router: object) -> None:
        raise ImportError("memory unavailable")

    for domain_name, helper_attr in _ALL_DOMAIN_HELPERS:
        monkeypatch.setattr(module, helper_attr, _make_spy(domain_name))
    monkeypatch.setattr(module, "_register_memory_domain_routes", _broken_memory)

    router = module.URIRouter()
    called.clear()
    router._register_domain_routes()

    assert "Memory" not in called
    assert called == ["Gateway", "Immunity", "Economy", "Genesis", "Governance"]


def test_register_cross_domain_stubs_emits_deprecation_warning() -> None:
    """_register_cross_domain_stubs now delegates to _register_domain_routes with a warning."""
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
    router = module.URIRouter()

    import warnings

    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        router._register_cross_domain_stubs()

    deprecation_msgs = [x for x in w if issubclass(x.category, DeprecationWarning)]
    assert len(deprecation_msgs) >= 1
    assert "_register_cross_domain_stubs" in str(deprecation_msgs[0].message)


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


def test_trace_integrator_loader_returns_none_when_symbol_missing(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
    real_import = module.importlib.import_module

    def fake_import(name: str) -> object:
        if name == "organs.D_Monitoring.organs.trace_integrator":
            return types.SimpleNamespace()
        return real_import(name)

    monkeypatch.setattr(module.importlib, "import_module", fake_import)
    module._trace_integrator = None
    try:
        assert module._load_trace_integrator() is None
        assert module._get_trace_integrator() is None
        assert module._trace_integrator is False
    finally:
        module._trace_integrator = None


def test_unresolved_route_error_omits_empty_path_segments() -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
    result = module._unresolved_route_error(
        uri="bos://missing/domain",
        message="missing route",
    )
    assert result["status"] == "error"
    assert result["code"] == "uri_unresolved"
    assert result["detail"] == {
        "reason": "route_unresolved",
        "uri": "bos://missing/domain",
    }
