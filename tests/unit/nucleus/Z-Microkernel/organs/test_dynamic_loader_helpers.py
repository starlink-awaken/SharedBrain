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
from unittest.mock import Mock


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


def test_cognitive_gateway_loads_hub_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("organs.D_Execution.organs.engine.cognitive_gateway")

    hub = type("Hub", (), {"call": staticmethod(lambda *_args, **_kwargs: None)})
    fake_module = types.SimpleNamespace(Hub=hub)

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    assert module._load_hub_class() is hub
    assert module.Hub.call("tool", "action", {}) is None


def test_primordial_toolkit_loads_bus_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("organs.D_Execution.organs.engine.primordial_toolkit")

    bus = type("Bus", (), {})
    fake_module = types.SimpleNamespace(Bus=bus)

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    soil = module.PrimordialSoil(root_dir=".")
    assert soil._get_bus() is bus


def test_refinement_daemon_loads_distiller_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("organs.D_Execution.organs.engine.refinement_daemon")

    distill = Mock()
    fake_module = types.SimpleNamespace(Distiller=types.SimpleNamespace(distill=distill))

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    daemon = module.RefinementDaemon()
    assert daemon.run_auto_distill("[🔥 ARCHE_CANDIDATE] path:foo.py cat:logic") is True
    distill.assert_called_once_with("foo.py", "logic")


def test_cognitive_bus_loads_config_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Spore.engine.cognitive_bus")

    fake_config = object()
    fake_module = types.SimpleNamespace(Config=fake_config)

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    bus = module.CognitiveBus()
    assert bus.config is fake_config


def test_task_manager_loads_config_and_reflection_via_dynamic_import(monkeypatch, tmp_path) -> None:
    module = importlib.import_module("nucleus.Z_Spore.engine.task_manager")

    class _Config:
        @staticmethod
        def resolve(name: str) -> str:
            assert name == "TASK_REGISTRY"
            return "data/tasks.json"

    process_reflection = Mock()

    def _fake_import(name: str):
        if name == "nucleus.Z_Spore.engine.env_resolver":
            return types.SimpleNamespace(Config=_Config)
        if name == "organs.D_Immunity.organs.reflection_engine":
            return types.SimpleNamespace(RE=types.SimpleNamespace(process_reflection=process_reflection))
        raise AssertionError(name)

    monkeypatch.setattr(module.importlib, "import_module", _fake_import)

    manager = module.TaskManager(root=str(tmp_path))
    task_id = manager.create_task("Demo", "Intent")
    assert manager.finish_and_reflect(task_id, "Summary", "Next") is True
    process_reflection.assert_called_once_with(task_id, "Summary", "Next")


def test_llm_adapter_loads_mock_provider_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Spore.engine.llm_adapter")

    fake_request = type("LLMRequest", (), {})
    fake_provider = type("MockLLMProvider", (), {})
    fake_module = types.SimpleNamespace(LLMRequest=fake_request, MockLLMProvider=fake_provider)

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    provider, request = module._try_import_mock_provider()
    assert provider is fake_provider
    assert request is fake_request


def test_swarm_loads_lifecycle_manager_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm")

    lifecycle = type("SwarmLifecycleManager", (), {})
    fake_module = types.SimpleNamespace(SwarmLifecycleManager=lifecycle)

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    assert module._load_swarm_lifecycle_manager_class() is lifecycle


def test_daemon_api_loads_session_manager_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.api")

    session_manager = type("SessionManager", (), {})
    fake_module = types.SimpleNamespace(SessionManager=session_manager)

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    assert module._load_session_manager_class() is session_manager


def test_daemon_api_get_session_manager_degrades_on_runtime_error(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.api")

    class _BrokenSessionManager:
        def __init__(self) -> None:
            raise RuntimeError("session manager boom")

    fake_module = types.SimpleNamespace(SessionManager=_BrokenSessionManager)
    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)
    module._session_manager = None

    assert module._get_session_manager() is None


def test_daemon_api_get_router_degrades_on_runtime_error(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.api")

    def _broken_import(_name: str) -> object:
        raise RuntimeError("router boom")

    monkeypatch.setattr(module.importlib, "import_module", _broken_import)
    module._router_instance = None

    assert module._get_router() is None


def test_daemon_api_get_discovery_degrades_on_runtime_error(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.api")

    def _broken_import(_name: str) -> object:
        raise RuntimeError("discovery boom")

    monkeypatch.setattr(module.importlib, "import_module", _broken_import)
    module._discovery_instance = None

    assert module._get_discovery() is None


def test_meta_protocol_service_loads_memory_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.meta_protocol.service")

    memory = Mock()
    fake_module = types.SimpleNamespace(UnifiedMemoryAPI=lambda: memory)

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)
    module.MetaProtocolService._instance = None
    try:
        service = module.MetaProtocolService()
        assert service.memory is memory
    finally:
        module.MetaProtocolService._instance = None


def test_metacognition_scheduler_loads_dependencies_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.metacognition_scheduler")

    slo = Mock()
    audit = Mock()

    def _fake_import(name: str):
        if name == "organs.D_Monitoring.organs.slo_recorder":
            return types.SimpleNamespace(SLORecorder=lambda: slo)
        if name == "organs.D_Governance.organs.audit_query":
            return types.SimpleNamespace(AuditQueryEngine=lambda: audit)
        raise AssertionError(name)

    monkeypatch.setattr(module.importlib, "import_module", _fake_import)

    scheduler = module.MetacognitionScheduler()
    assert scheduler._get_slo_recorder() is slo
    assert scheduler._get_audit_engine() is audit


def test_uri_router_loaders_use_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")

    slo = Mock()
    trace_integrator = type("TraceIntegrator", (), {})

    def _fake_import(name: str):
        if name == "organs.D_Monitoring.organs.slo_recorder":
            return types.SimpleNamespace(SLORecorder=lambda: slo)
        if name == "organs.D_Monitoring.organs.trace_integrator":
            return types.SimpleNamespace(TraceIntegrator=trace_integrator)
        raise AssertionError(name)

    monkeypatch.setattr(module.importlib, "import_module", _fake_import)

    assert module._get_slo_recorder() is slo
    assert module._load_trace_integrator() is trace_integrator


def test_uri_router_trace_integrator_is_instantiated_lazily(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")

    class _TraceIntegrator:
        instances = 0

        def __init__(self) -> None:
            type(self).instances += 1

    def _fake_import(name: str):
        if name == "organs.D_Monitoring.organs.trace_integrator":
            return types.SimpleNamespace(TraceIntegrator=_TraceIntegrator)
        raise AssertionError(name)

    module._trace_integrator = None
    monkeypatch.setattr(module.importlib, "import_module", _fake_import)

    first = module._get_trace_integrator()
    second = module._get_trace_integrator()

    assert isinstance(first, _TraceIntegrator)
    assert first is second
    assert _TraceIntegrator.instances == 1


def test_uri_router_proxy_defers_singleton_construction(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")

    created: list[object] = []

    class _FakeRouter:
        def __init__(self) -> None:
            created.append(self)

        def _register_domain_routes(self) -> None:
            pass

        async def call(self, uri: str, params: dict | None = None) -> dict[str, object]:

            return {"uri": uri, "params": params or {}}

    module._router_singleton = None
    monkeypatch.setattr(module, "URIRouter", _FakeRouter)

    proxy = module._LazyRouterProxy()
    assert created == []

    bound_call = proxy.call

    assert created and created[0] is module._router_singleton
    assert callable(bound_call)


def test_uri_router_loads_memory_registrar_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")

    registrar = Mock()

    def _fake_import(name: str):
        if name == "organs.D_Memory.organs.uri_registrar":
            return types.SimpleNamespace(register_memory_routes=registrar)
        raise AssertionError(name)

    monkeypatch.setattr(module.importlib, "import_module", _fake_import)

    router = object()
    module._register_memory_domain_routes(router)

    registrar.assert_called_once_with(router)


def test_archetype_tool_dispatcher_loads_dispatcher_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Spore.archetypes.organs.tool_dispatcher")

    dispatcher = Mock()
    fake_module = types.SimpleNamespace(ToolDispatcher=lambda: dispatcher)

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    proxy = module.ToolDispatcherProxy()
    assert proxy._get_dispatcher() is dispatcher


def test_archetype_uri_router_loads_inner_router_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Spore.archetypes.organs.uri_router")

    inner = Mock()
    fake_module = types.SimpleNamespace(
        IURIRouter=type("IURIRouter", (), {}),
        BosURIRouter=lambda **_kwargs: inner,
    )

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    proxy = module.URIRouterProxy()
    assert proxy._inner is inner


def test_capability_registry_resolves_canonical_authority() -> None:
    module = importlib.reload(importlib.import_module("nucleus.Z_Spore.engine.capability_registry"))
    canonical = importlib.import_module("nucleus.Z_Microkernel.organs.capability_registry")

    assert module.AgentCard is canonical.AgentCard
    assert module.TaskRequest is canonical.TaskRequest


def test_usage_syncer_loads_energy_ledger_via_dynamic_import(monkeypatch) -> None:
    module = importlib.import_module("nucleus.Z_Spore.engine.sync_usage_to_eu")

    deduct_eu = Mock()
    fake_module = types.SimpleNamespace(EnergyLedger=lambda: types.SimpleNamespace(deduct_eu=deduct_eu))

    monkeypatch.setattr(module.importlib, "import_module", lambda name: fake_module)

    syncer = module.UsageToEUSyncer()
    syncer._deduct_from_ledger("claude", 10.0, 0.2)
    deduct_eu.assert_called_once()
