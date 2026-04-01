# ---
# domain: D-Immunity
# layer: test
# status: active
# summary: "Unit tests for MetricsSelfHealer (metrics-based anomaly detection & remediation)."
# ---
from __future__ import annotations

import importlib.util
from importlib import import_module
from pathlib import Path

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_d_immunity_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Immunity.organs.metrics_healer import (  # noqa: E402
    AnomalyType,
    HealingResult,
    MetricsSelfHealer,
    RemediationAction,
)

# ---------------------------------------------------------------------------
# Detection tests
# ---------------------------------------------------------------------------


class TestDetectAnomalies:
    """Tests for MetricsSelfHealer.detect_anomalies."""

    def test_detects_error_rate_spike(self) -> None:
        healer = MetricsSelfHealer()
        anomalies = healer.detect_anomalies({"error_rate": 0.25})
        assert len(anomalies) == 1
        assert anomalies[0].type is AnomalyType.error_rate_spike
        assert anomalies[0].metadata["error_rate"] == 0.25

    def test_detects_latency_spike(self) -> None:
        healer = MetricsSelfHealer()
        anomalies = healer.detect_anomalies({"latency_p99": 12.0})
        assert len(anomalies) == 1
        assert anomalies[0].type is AnomalyType.latency_spike
        assert anomalies[0].metadata["latency_p99"] == 12.0

    def test_detects_memory_leak(self) -> None:
        healer = MetricsSelfHealer()
        anomalies = healer.detect_anomalies({"memory_pct": 95.0})
        assert len(anomalies) == 1
        assert anomalies[0].type is AnomalyType.memory_leak

    def test_detects_resource_exhaustion(self) -> None:
        healer = MetricsSelfHealer()
        anomalies = healer.detect_anomalies({"cpu_pct": 99.0})
        assert len(anomalies) == 1
        assert anomalies[0].type is AnomalyType.resource_exhaustion

    def test_detects_service_crash(self) -> None:
        healer = MetricsSelfHealer()
        anomalies = healer.detect_anomalies({"crashed_services": ["agent-router"]})
        assert len(anomalies) == 1
        assert anomalies[0].type is AnomalyType.service_crash
        assert anomalies[0].metadata["service"] == "agent-router"

    def test_no_anomalies_when_healthy(self) -> None:
        healer = MetricsSelfHealer()
        metrics = {
            "error_rate": 0.01,
            "latency_p99": 0.5,
            "memory_pct": 60.0,
            "cpu_pct": 40.0,
        }
        anomalies = healer.detect_anomalies(metrics)
        assert anomalies == []

    def test_multiple_anomalies_detected(self) -> None:
        healer = MetricsSelfHealer()
        metrics = {"error_rate": 0.5, "latency_p99": 10.0, "cpu_pct": 99.0}
        anomalies = healer.detect_anomalies(metrics)
        types = {a.type for a in anomalies}
        assert AnomalyType.error_rate_spike in types
        assert AnomalyType.latency_spike in types
        assert AnomalyType.resource_exhaustion in types
        assert len(anomalies) == 3

    def test_custom_thresholds(self) -> None:
        healer = MetricsSelfHealer(thresholds={"error_rate": 0.5})
        assert healer.detect_anomalies({"error_rate": 0.3}) == []
        anomalies = healer.detect_anomalies({"error_rate": 0.6})
        assert len(anomalies) == 1


# ---------------------------------------------------------------------------
# Remediation planning tests
# ---------------------------------------------------------------------------


class TestPlanRemediation:
    """Tests for MetricsSelfHealer.plan_remediation."""

    def _make_anomaly(self, atype: AnomalyType) -> object:
        from organs.D_Immunity.organs.metrics_healer import Anomaly

        return Anomaly(
            id="test-id",
            type=atype,
            source="test",
            severity=5.0,
            detected_at=0.0,
        )

    def test_service_crash_maps_to_restart(self) -> None:
        healer = MetricsSelfHealer()
        actions = healer.plan_remediation(self._make_anomaly(AnomalyType.service_crash))
        assert len(actions) == 1
        assert actions[0].action_type == "restart_service"

    def test_latency_spike_maps_to_shed_load(self) -> None:
        healer = MetricsSelfHealer()
        actions = healer.plan_remediation(self._make_anomaly(AnomalyType.latency_spike))
        assert len(actions) == 1
        assert actions[0].action_type == "shed_load"
        assert actions[0].params["reduce_concurrency_pct"] == 50

    def test_error_rate_spike_maps_to_circuit_break(self) -> None:
        healer = MetricsSelfHealer()
        actions = healer.plan_remediation(self._make_anomaly(AnomalyType.error_rate_spike))
        assert len(actions) == 1
        assert actions[0].action_type == "circuit_break"

    def test_memory_leak_maps_to_gc_then_restart(self) -> None:
        healer = MetricsSelfHealer()
        actions = healer.plan_remediation(self._make_anomaly(AnomalyType.memory_leak))
        assert len(actions) == 2
        assert actions[0].action_type == "gc_collect"
        assert actions[1].action_type == "restart_service"

    def test_resource_exhaustion_maps_to_scale_down(self) -> None:
        healer = MetricsSelfHealer()
        actions = healer.plan_remediation(self._make_anomaly(AnomalyType.resource_exhaustion))
        assert len(actions) == 1
        assert actions[0].action_type == "scale_down_non_critical"


# ---------------------------------------------------------------------------
# Execution tests
# ---------------------------------------------------------------------------


class TestExecuteRemediation:
    """Tests for MetricsSelfHealer.execute_remediation."""

    def test_dry_run_succeeds_without_side_effects(self) -> None:
        healer = MetricsSelfHealer()
        action = RemediationAction(
            action_type="restart_service",
            target="test-svc",
        )
        result = healer.execute_remediation(action, dry_run=True)
        assert result is True
        assert action.success is True
        assert action.executed_at is not None

    def test_real_gc_collect_succeeds(self) -> None:
        healer = MetricsSelfHealer()
        action = RemediationAction(action_type="gc_collect", target="system")
        result = healer.execute_remediation(action, dry_run=False)
        assert result is True
        assert action.success is True

    def test_unknown_action_fails(self) -> None:
        healer = MetricsSelfHealer()
        action = RemediationAction(action_type="unknown_action", target="x")
        result = healer.execute_remediation(action, dry_run=False)
        assert result is False
        assert action.success is False


# ---------------------------------------------------------------------------
# Full heal loop tests
# ---------------------------------------------------------------------------


class TestHealLoop:
    """Tests for MetricsSelfHealer.heal end-to-end."""

    def test_full_heal_loop_detects_and_remediates(self) -> None:
        healer = MetricsSelfHealer()
        fault_metrics = {
            "error_rate": 0.5,
            "latency_p99": 10.0,
            "memory_pct": 95.0,
            "cpu_pct": 99.0,
            "crashed_services": ["worker-1"],
        }
        results = healer.heal(fault_metrics, dry_run=True)
        assert len(results) == 5

        types_healed = {r.anomaly.type for r in results if r.healed}
        assert AnomalyType.error_rate_spike in types_healed
        assert AnomalyType.service_crash in types_healed

        for r in results:
            assert isinstance(r, HealingResult)
            assert len(r.actions_taken) >= 1
            assert r.verification_result in ("healed", "unresolved")

    def test_heal_returns_empty_when_healthy(self) -> None:
        healer = MetricsSelfHealer()
        results = healer.heal(
            {"error_rate": 0.01, "latency_p99": 0.2, "memory_pct": 30.0, "cpu_pct": 20.0},
        )
        assert results == []

    def test_heal_dry_run_marks_actions_successful(self) -> None:
        healer = MetricsSelfHealer()
        results = healer.heal({"error_rate": 0.5}, dry_run=True)
        assert len(results) == 1
        for action in results[0].actions_taken:
            assert action.success is True
            assert action.executed_at is not None

    def test_heal_verify_confirms_healing(self) -> None:
        healer = MetricsSelfHealer()
        results = healer.heal({"crashed_services": ["svc-a"]}, dry_run=True)
        assert len(results) == 1
        assert results[0].healed is True
        assert results[0].verification_result == "healed"
        assert healer.verify_healing(results[0].anomaly) is True
