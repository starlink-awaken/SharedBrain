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
# Test Metric Cardinality Controller ≡ Test
# 内涵 ≝ {Test, Metric, Cardinality, Controller}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestMetricCardinalityController)}
# 功能 ⊢ {Test_Metric, Metric_Cardinality, Cardinality_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: test
# status: active
# ---

import pytest

from organs.D_Monitoring.organs.metric_cardinality_controller import (
    CardinalityPolicy,
    MetricCardinalityController,
    MetricDescriptor,
)


@pytest.fixture()
def ctrl() -> MetricCardinalityController:
    c = MetricCardinalityController()
    c.initialize()
    return c


def _desc(
    name: str = "http_requests",
    labels: list[str] | None = None,
    cardinality: int = 500,
    max_card: int = 1000,
) -> MetricDescriptor:
    return MetricDescriptor(
        name=name,
        labels=labels or ["method", "status"],
        cardinality=cardinality,
        max_cardinality=max_card,
    )


class TestRegisterAndCheck:
    def test_register_metric(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc())
        result = ctrl.check_cardinality("http_requests")
        assert result["within_limit"] is True
        assert result["current_cardinality"] == 500

    def test_unknown_metric(self, ctrl: MetricCardinalityController):
        result = ctrl.check_cardinality("unknown")
        assert "error" in result

    def test_over_limit(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(cardinality=2000, max_card=1000))
        result = ctrl.check_cardinality("http_requests")
        assert result["within_limit"] is False


class TestPolicies:
    def test_policy_reduces_max(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(cardinality=800, max_card=1000))
        ctrl.register_policy(
            CardinalityPolicy(metric_pattern="http_*", max_labels=3, max_unique_values=500)
        )
        result = ctrl.check_cardinality("http_requests")
        assert result["max_cardinality"] == 500
        assert result["within_limit"] is False

    def test_policy_no_match(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(name="grpc_calls", cardinality=800))
        ctrl.register_policy(
            CardinalityPolicy(metric_pattern="http_*", max_labels=3, max_unique_values=500)
        )
        result = ctrl.check_cardinality("grpc_calls")
        assert result["max_cardinality"] == 1000


class TestViolations:
    def test_no_violations(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(cardinality=100))
        assert ctrl.get_violations() == []

    def test_violations_detected(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(name="big_metric", cardinality=5000, max_card=1000))
        ctrl.register_metric(_desc(name="ok_metric", cardinality=100))
        violations = ctrl.get_violations()
        assert "big_metric" in violations
        assert "ok_metric" not in violations


class TestSuggestAggregation:
    def test_no_action(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(cardinality=100))
        assert ctrl.suggest_aggregation("http_requests") == "no_action_needed"

    def test_reduce_labels(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(
            _desc(cardinality=2000, max_card=1000, labels=["a", "b", "c", "d"])
        )
        assert ctrl.suggest_aggregation("http_requests") == "reduce_labels"

    def test_drop_metric(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(cardinality=6000, max_card=1000, labels=["a", "b"]))
        assert ctrl.suggest_aggregation("http_requests") == "drop_metric"

    def test_aggregate_labels(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(cardinality=2000, max_card=1000, labels=["a", "b"]))
        assert ctrl.suggest_aggregation("http_requests") == "aggregate_labels"

    def test_unknown(self, ctrl: MetricCardinalityController):
        assert ctrl.suggest_aggregation("nonexistent") == "unknown_metric"


class TestEstimateCost:
    def test_cost_report(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(cardinality=500))
        cost = ctrl.estimate_cost("http_requests")
        assert "estimated_daily_storage_mb" in cost
        assert cost["active_series"] == 500
        assert cost["query_complexity"] == "low"

    def test_high_complexity(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(cardinality=50_000))
        cost = ctrl.estimate_cost("http_requests")
        assert cost["query_complexity"] == "high"

    def test_unknown_metric_cost(self, ctrl: MetricCardinalityController):
        assert "error" in ctrl.estimate_cost("missing")


class TestEnforceLimits:
    def test_no_enforcement(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(cardinality=100))
        assert ctrl.enforce_limits() == []

    def test_enforce_over_max(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(name="m1", cardinality=2000, max_card=1000))
        ctrl.register_metric(_desc(name="m2", cardinality=100))
        enforced = ctrl.enforce_limits()
        assert "m1" in enforced
        assert "m2" not in enforced

    def test_enforce_policy_violation(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc(name="http_total", cardinality=800))
        ctrl.register_policy(
            CardinalityPolicy(metric_pattern="http_*", max_labels=1, max_unique_values=500)
        )
        enforced = ctrl.enforce_limits()
        assert "http_total" in enforced


class TestMembraneContract:
    def test_metadata(self, ctrl: MetricCardinalityController):
        assert ctrl.get_metadata()["organ"] == "MetricCardinalityController"

    def test_shutdown(self, ctrl: MetricCardinalityController):
        ctrl.register_metric(_desc())
        ctrl.shutdown()
        assert ctrl.get_violations() == []
