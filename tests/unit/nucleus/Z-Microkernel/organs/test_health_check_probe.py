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
# Test Health Check Probe ≡ Test
# 内涵 ≝ {Test, Health, Check, Probe}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHealthCheckProbe)}
# 功能 ⊢ {Test_Health, Health_Check, Check_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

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

    def test_observability_envelope_healthy(self, probe: HealthCheckProbe) -> None:
        probe.register_check("db", lambda: True)
        result = probe.check("db")

        envelope = result.to_observability_envelope()
        assert envelope["signal"] == "health"
        assert envelope["component"] == "db"
        assert envelope["status"] == "ok"
        assert envelope["severity"] == "info"
        assert envelope["failure"] is None
        assert envelope["context"]["healthy"] is True

    def test_observability_envelope_failure_is_explicit(self, probe: HealthCheckProbe) -> None:
        def _boom() -> bool:
            raise RuntimeError("probe failure")

        probe.register_check("db", _boom)
        result = probe.check("db")

        envelope = result.to_observability_envelope()
        assert envelope["status"] == "error"
        assert envelope["severity"] == "error"
        assert envelope["failure"]["type"] == "RuntimeError"
        assert envelope["failure"]["message"] == "probe failure"
