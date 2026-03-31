# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---
from __future__ import annotations

import time

import pytest

from nucleus.Z_Microkernel.organs.health_check_probe import (
    HealthCheckProbe,
    ProbeResult,
)


@pytest.fixture()
def probe() -> HealthCheckProbe:
    return HealthCheckProbe()


class TestHealthCheckProbe:
    def test_register_and_check_healthy(self, probe: HealthCheckProbe) -> None:
        probe.register_check("db", lambda: True)
        result = probe.check("db")
        assert result.healthy
        assert result.component == "db"

    def test_check_unhealthy(self, probe: HealthCheckProbe) -> None:
        probe.register_check("db", lambda: False)
        result = probe.check("db")
        assert not result.healthy

    def test_check_unknown_component(self, probe: HealthCheckProbe) -> None:
        result = probe.check("ghost")
        assert not result.healthy
        assert "No check registered" in result.message

    def test_check_exception(self, probe: HealthCheckProbe) -> None:
        def _boom() -> bool:
            raise RuntimeError("fail")

        probe.register_check("broken", _boom)
        result = probe.check("broken")
        assert not result.healthy
        assert result.details.get("error_type") == "RuntimeError"

    def test_check_all(self, probe: HealthCheckProbe) -> None:
        probe.register_check("a", lambda: True)
        probe.register_check("b", lambda: False)
        results = probe.check_all()
        assert len(results) == 2
        healthy_names = [r.component for r in results if r.healthy]
        assert "a" in healthy_names

    def test_aggregate_health_all_healthy(self, probe: HealthCheckProbe) -> None:
        probe.register_check("a", lambda: True)
        probe.register_check("b", lambda: True)
        agg = probe.get_aggregate_health()
        assert agg["overall"] == "healthy"
        assert agg["healthy_count"] == 2

    def test_aggregate_health_degraded(self, probe: HealthCheckProbe) -> None:
        probe.register_check("a", lambda: True)
        probe.register_check("b", lambda: False)
        agg = probe.get_aggregate_health()
        assert agg["overall"] == "degraded"

    def test_get_degraded_components(self, probe: HealthCheckProbe) -> None:
        probe.register_check("ok", lambda: True)
        probe.register_check("bad", lambda: False)
        degraded = probe.get_degraded_components()
        assert "bad" in degraded
        assert "ok" not in degraded

    def test_check_history(self, probe: HealthCheckProbe) -> None:
        probe.register_check("svc", lambda: True)
        for _ in range(5):
            probe.check("svc")
        history = probe.get_check_history("svc", count=3)
        assert len(history) == 3
        assert all(isinstance(r, ProbeResult) for r in history)

    def test_synthetic_threshold_pass(self, probe: HealthCheckProbe) -> None:
        probe.register_check("fast", lambda: True)
        probe.register_synthetic("fast", latency_threshold_ms=5000.0)
        result = probe.check("fast")
        assert result.healthy

    def test_synthetic_threshold_fail(self, probe: HealthCheckProbe) -> None:
        def _slow() -> bool:
            time.sleep(0.05)
            return True

        probe.register_check("slow", _slow)
        probe.register_synthetic("slow", latency_threshold_ms=0.001)
        result = probe.check("slow")
        assert not result.healthy
        assert "exceeds threshold" in result.message

    def test_aggregate_empty(self, probe: HealthCheckProbe) -> None:
        agg = probe.get_aggregate_health()
        assert agg["overall"] == "degraded"
        assert agg["total"] == 0
