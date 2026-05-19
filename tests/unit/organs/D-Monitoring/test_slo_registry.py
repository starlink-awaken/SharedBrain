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
# Test Slo Registry ≡ Test
# 内涵 ≝ {Test, Slo, Registry}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestSloRegistry)}
# 功能 ⊢ {Test_Slo, Slo_Registry, Registry_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: test
# status: active
# ---

import time

import pytest

from organs.D_Monitoring.organs.slo_registry import (
    ErrorBudget,
    SLODefinition,
    SLORegistry,
)


@pytest.fixture()
def registry() -> SLORegistry:
    r = SLORegistry()
    r.initialize()
    return r


def _make_slo(
    slo_id: str = "slo-1",
    service: str = "api",
    metric: str = "availability",
    target: float = 0.999,
    window: int = 86400,
) -> SLODefinition:
    return SLODefinition(
        slo_id=slo_id,
        service=service,
        metric=metric,
        target=target,
        window_seconds=window,
        description=f"SLO {slo_id}",
    )


class TestRegisterAndGet:
    def test_register_and_get(self, registry: SLORegistry):
        slo = _make_slo()
        registry.register_slo(slo)
        assert registry.get_slo("slo-1") is slo

    def test_get_missing(self, registry: SLORegistry):
        assert registry.get_slo("nonexistent") is None

    def test_list_all(self, registry: SLORegistry):
        registry.register_slo(_make_slo("a", service="svc1"))
        registry.register_slo(_make_slo("b", service="svc2"))
        assert len(registry.list_slos()) == 2

    def test_list_by_service(self, registry: SLORegistry):
        registry.register_slo(_make_slo("a", service="svc1"))
        registry.register_slo(_make_slo("b", service="svc2"))
        registry.register_slo(_make_slo("c", service="svc1"))
        assert len(registry.list_slos(service="svc1")) == 2


class TestMeasurements:
    def test_record_measurement(self, registry: SLORegistry):
        registry.register_slo(_make_slo())
        registry.record_measurement("slo-1", 1.0)
        budget = registry.get_error_budget("slo-1")
        assert isinstance(budget, ErrorBudget)

    def test_record_unknown_slo_raises(self, registry: SLORegistry):
        with pytest.raises(KeyError):
            registry.record_measurement("bad", 1.0)


class TestErrorBudget:
    def test_no_measurements(self, registry: SLORegistry):
        registry.register_slo(_make_slo(target=0.999))
        budget = registry.get_error_budget("slo-1")
        assert budget.total_budget == pytest.approx(0.001)
        assert budget.consumed == 0.0
        assert budget.remaining == pytest.approx(0.001)

    def test_all_good(self, registry: SLORegistry):
        registry.register_slo(_make_slo(target=0.99))
        now = time.time()
        for i in range(10):
            registry.record_measurement("slo-1", 1.0, timestamp=now - i)
        budget = registry.get_error_budget("slo-1")
        assert budget.consumed == 0.0

    def test_some_violations(self, registry: SLORegistry):
        registry.register_slo(_make_slo(target=0.99))
        now = time.time()
        for i in range(8):
            registry.record_measurement("slo-1", 1.0, timestamp=now - i)
        for i in range(2):
            registry.record_measurement("slo-1", 0.5, timestamp=now - 8 - i)
        budget = registry.get_error_budget("slo-1")
        assert budget.consumed > 0


class TestBurnRate:
    def test_zero_when_no_data(self, registry: SLORegistry):
        registry.register_slo(_make_slo())
        assert registry.get_burn_rate("slo-1") == 0.0

    def test_nonzero_with_violations(self, registry: SLORegistry):
        registry.register_slo(_make_slo(target=0.99))
        now = time.time()
        for _ in range(5):
            registry.record_measurement("slo-1", 1.0, timestamp=now)
        for _ in range(5):
            registry.record_measurement("slo-1", 0.5, timestamp=now)
        assert registry.get_burn_rate("slo-1") > 0


class TestBreachingSLOs:
    def test_no_breaching(self, registry: SLORegistry):
        registry.register_slo(_make_slo(target=0.99))
        now = time.time()
        for _ in range(10):
            registry.record_measurement("slo-1", 1.0, timestamp=now)
        assert registry.get_breaching_slos() == []

    def test_breaching_detected(self, registry: SLORegistry):
        registry.register_slo(_make_slo(target=0.99))
        now = time.time()
        for _ in range(100):
            registry.record_measurement("slo-1", 0.5, timestamp=now)
        breaching = registry.get_breaching_slos()
        assert "slo-1" in breaching


class TestComplianceReport:
    def test_report_structure(self, registry: SLORegistry):
        registry.register_slo(_make_slo("s1", service="api"))
        registry.register_slo(_make_slo("s2", service="web"))
        report = registry.get_compliance_report()
        assert report["total_slos"] == 2
        assert "s1" in report["slos"]
        assert "s2" in report["slos"]
        assert "compliant" in report
        assert "breaching" in report


class TestMembraneContract:
    def test_metadata(self, registry: SLORegistry):
        assert registry.get_metadata()["organ"] == "SLORegistry"

    def test_shutdown(self, registry: SLORegistry):
        registry.register_slo(_make_slo())
        registry.shutdown()
        assert registry.get_slo("slo-1") is None
