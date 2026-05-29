# ---
# domain: D-Execution
# layer: test
# status: active
# ---
"""Compatibility tests for the microkernel DomainRegistry shim."""

from __future__ import annotations

from nucleus.Z_Microkernel.interfaces.domain_registry import DomainRegistry


def setup_function() -> None:
    DomainRegistry.reset()


def test_domain_registry_registers_and_resolves_symbols() -> None:
    marker = object()

    DomainRegistry.register_symbol("Marker", marker)

    assert DomainRegistry.get_symbol("Marker") is marker
    assert DomainRegistry.get_symbol("Missing") is None


def test_domain_registry_tracks_execution_handlers_and_route_registrars() -> None:
    handler = object()
    registrar = object()

    DomainRegistry.register_execution_handler("coordinator", handler)
    DomainRegistry.register_route_registrar("Memory", registrar)

    assert DomainRegistry.get_execution_handler("coordinator") is handler
    assert DomainRegistry.get_execution_handler("dispatcher") is None
    assert DomainRegistry.get_route_registrar("Memory") is registrar
    assert DomainRegistry.get_route_registrar("Gateway") is None


def test_domain_registry_exposes_optional_singletons() -> None:
    slo_recorder = object()
    trace_integrator = object()

    DomainRegistry.set_slo_recorder(slo_recorder)
    DomainRegistry.set_trace_integrator(trace_integrator)

    assert DomainRegistry.get_slo_recorder() is slo_recorder
    assert DomainRegistry.get_trace_integrator() is trace_integrator
