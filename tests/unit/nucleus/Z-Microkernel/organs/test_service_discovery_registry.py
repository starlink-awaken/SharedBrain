from __future__ import annotations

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
# Test Service Discovery Registry ≡ Test
# 内涵 ≝ {Test, Service, Discovery, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestServiceDiscoveryRegistry)}
# 功能 ⊢ {Test_Service, Service_Discovery, Discovery_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import time

import pytest

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.service_discovery_registry import (
    ServiceDiscoveryRegistry,
    ServiceEndpoint,
)


@pytest.fixture()
def registry() -> ServiceDiscoveryRegistry:
    return ServiceDiscoveryRegistry()


def _ep(
    sid: str = "svc-1",
    name: str = "api",
    addr: str = "10.0.0.1",
    port: int = 8080,
    **kw: object,
) -> ServiceEndpoint:
    return ServiceEndpoint(service_id=sid, name=name, address=addr, port=port, **kw)


class TestServiceDiscoveryRegistry:
    def test_registry_is_not_a_base_membrane_consumer(
        self, registry: ServiceDiscoveryRegistry
    ) -> None:
        assert not isinstance(registry, BaseMembrane)

    def test_register_and_list(self, registry: ServiceDiscoveryRegistry) -> None:
        ep = _ep()
        registry.register(ep)
        assert registry.list_all() == [ep]

    def test_deregister(self, registry: ServiceDiscoveryRegistry) -> None:
        registry.register(_ep())
        registry.deregister("svc-1")
        assert registry.list_all() == []

    def test_deregister_missing_raises(self, registry: ServiceDiscoveryRegistry) -> None:
        with pytest.raises(KeyError):
            registry.deregister("nope")

    def test_discover_by_name(self, registry: ServiceDiscoveryRegistry) -> None:
        registry.register(_ep("a1", "api"))
        registry.register(_ep("a2", "api"))
        registry.register(_ep("w1", "web"))
        assert len(registry.discover("api")) == 2
        assert len(registry.discover("web")) == 1

    def test_discover_healthy(self, registry: ServiceDiscoveryRegistry) -> None:
        registry.register(_ep("a1", "api"))
        healthy_ep = _ep("a2", "api", health="unhealthy")
        registry.register(healthy_ep)
        results = registry.discover_healthy("api")
        assert len(results) == 1
        assert results[0].service_id == "a1"

    def test_heartbeat_updates_last_seen(self, registry: ServiceDiscoveryRegistry) -> None:
        registry.register(_ep())
        first_seen = registry.list_all()[0].last_seen
        time.sleep(0.01)
        registry.heartbeat("svc-1")
        assert registry.list_all()[0].last_seen > first_seen

    def test_heartbeat_missing_raises(self, registry: ServiceDiscoveryRegistry) -> None:
        with pytest.raises(KeyError):
            registry.heartbeat("missing")

    def test_get_stale(self, registry: ServiceDiscoveryRegistry) -> None:
        ep = _ep()
        registry.register(ep)
        ep.last_seen = time.time() - 120
        stale = registry.get_stale(max_age_seconds=60)
        assert "svc-1" in stale

    def test_get_stale_none(self, registry: ServiceDiscoveryRegistry) -> None:
        registry.register(_ep())
        assert registry.get_stale(max_age_seconds=60) == []

    def test_get_by_protocol(self, registry: ServiceDiscoveryRegistry) -> None:
        registry.register(_ep("h1", protocol="http"))
        registry.register(_ep("g1", protocol="grpc"))
        assert len(registry.get_by_protocol("http")) == 1
        assert len(registry.get_by_protocol("grpc")) == 1

    def test_multiple_register_overwrites(self, registry: ServiceDiscoveryRegistry) -> None:
        registry.register(_ep("svc-1", name="v1"))
        registry.register(_ep("svc-1", name="v2"))
        assert len(registry.list_all()) == 1
        assert registry.list_all()[0].name == "v2"

    def test_discover_returns_empty_for_unknown(self, registry: ServiceDiscoveryRegistry) -> None:
        assert registry.discover("nonexistent") == []
