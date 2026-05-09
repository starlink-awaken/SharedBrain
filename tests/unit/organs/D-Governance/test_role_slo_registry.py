# ---
# domain: D-Governance
# layer: test
# status: active
# ---
"""Tests for RoleSLORegistry — SLO tracking and compliance."""
from __future__ import annotations

from pathlib import Path

import pytest

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
ROOT = Path(__file__).resolve().parents[4]

try:
    from organs.D_Governance.organs.role_slo_registry import (
        RoleSLO,
        RoleSLORegistry,
        RoleSLOViolation,  # noqa: F401
    )

    _HAS_MODULE = True
except ImportError:
    _HAS_MODULE = False

pytestmark = pytest.mark.skipif(not _HAS_MODULE, reason="role_slo_registry not importable")


@pytest.fixture
def registry() -> RoleSLORegistry:
    return RoleSLORegistry()


class TestRegisterSLO:
    def test_register_and_list(self, registry: RoleSLORegistry) -> None:
        slo = RoleSLO("reviewer", "latency_s", target=300.0)
        registry.register_slo(slo)
        slos = registry.list_slos("reviewer")
        assert len(slos) == 1
        assert slos[0].metric == "latency_s"

    def test_replace_existing(self, registry: RoleSLORegistry) -> None:
        registry.register_slo(RoleSLO("reviewer", "latency_s", target=300.0))
        registry.register_slo(RoleSLO("reviewer", "latency_s", target=200.0))
        slos = registry.list_slos("reviewer")
        assert len(slos) == 1
        assert slos[0].target == 200.0


class TestRecordMetric:
    def test_within_target_no_violation(self, registry: RoleSLORegistry) -> None:
        registry.register_slo(RoleSLO("reviewer", "latency_s", target=300.0))
        registry.record_metric("reviewer", "latency_s", 250.0)
        assert registry.get_violations("reviewer") == []

    def test_exceeds_target_records_violation(self, registry: RoleSLORegistry) -> None:
        registry.register_slo(RoleSLO("reviewer", "latency_s", target=300.0))
        registry.record_metric("reviewer", "latency_s", 350.0)
        violations = registry.get_violations("reviewer")
        assert len(violations) == 1
        assert violations[0].actual == 350.0
        assert violations[0].target == 300.0


class TestCheckCompliance:
    def test_compliant(self, registry: RoleSLORegistry) -> None:
        registry.register_slo(RoleSLO("reviewer", "latency_s", target=300.0))
        registry.record_metric("reviewer", "latency_s", 100.0)
        compliance = registry.check_compliance("reviewer")
        assert compliance["latency_s"]["compliant"] is True

    def test_non_compliant(self, registry: RoleSLORegistry) -> None:
        registry.register_slo(RoleSLO("reviewer", "latency_s", target=300.0))
        registry.record_metric("reviewer", "latency_s", 500.0)
        compliance = registry.check_compliance("reviewer")
        assert compliance["latency_s"]["compliant"] is False
        assert compliance["latency_s"]["violations"] == 1


class TestGetComplianceRate:
    def test_all_met(self, registry: RoleSLORegistry) -> None:
        registry.register_slo(RoleSLO("reviewer", "latency_s", target=300.0))
        registry.record_metric("reviewer", "latency_s", 100.0)
        assert registry.get_compliance_rate("reviewer") == 1.0

    def test_partial(self, registry: RoleSLORegistry) -> None:
        registry.register_slo(RoleSLO("reviewer", "latency_s", target=300.0))
        registry.register_slo(RoleSLO("reviewer", "error_rate", target=0.01))
        registry.record_metric("reviewer", "latency_s", 100.0)
        registry.record_metric("reviewer", "error_rate", 0.05)
        rate = registry.get_compliance_rate("reviewer")
        assert rate == 0.5

    def test_no_slos_returns_one(self, registry: RoleSLORegistry) -> None:
        assert registry.get_compliance_rate("ghost") == 1.0


class TestGetAtRiskRoles:
    def test_identifies_at_risk(self, registry: RoleSLORegistry) -> None:
        registry.register_slo(RoleSLO("reviewer", "latency_s", target=300.0))
        registry.register_slo(RoleSLO("reviewer", "error_rate", target=0.01))
        registry.record_metric("reviewer", "latency_s", 500.0)
        registry.record_metric("reviewer", "error_rate", 0.05)
        at_risk = registry.get_at_risk_roles()
        assert "reviewer" in at_risk

    def test_healthy_role_not_at_risk(self, registry: RoleSLORegistry) -> None:
        registry.register_slo(RoleSLO("reviewer", "latency_s", target=300.0))
        registry.record_metric("reviewer", "latency_s", 100.0)
        assert registry.get_at_risk_roles() == []


class TestGetViolations:
    def test_filter_by_role(self, registry: RoleSLORegistry) -> None:
        registry.register_slo(RoleSLO("a", "m", target=1.0))
        registry.register_slo(RoleSLO("b", "m", target=1.0))
        registry.record_metric("a", "m", 5.0)
        registry.record_metric("b", "m", 5.0)
        assert len(registry.get_violations("a")) == 1
        assert len(registry.get_violations()) == 2
