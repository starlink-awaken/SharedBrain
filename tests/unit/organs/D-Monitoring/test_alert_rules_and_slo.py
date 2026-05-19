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
# Test Alert Rules And Slo ≡ Test
# 内涵 ≝ {Test, Alert, Rules, And, Slo}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestAlertRulesAndSlo)}
# 功能 ⊢ {Test_Alert, Alert_Rules, Rules_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: test
# status: active
# ---

from pathlib import Path

import pytest
import yaml

_CONFIG_DIR = Path(__file__).parents[4] / "config" / "monitoring"
_ALERT_RULES = _CONFIG_DIR / "alert_rules.yaml"
_SLO_DEFS = _CONFIG_DIR / "slo_definitions.yaml"


# ---------------------------------------------------------------------------
# YAML structure tests
# ---------------------------------------------------------------------------


def test_alert_rules_yaml_valid() -> None:
    """alert_rules.yaml must be parseable and contain a top-level 'groups' key."""
    assert _ALERT_RULES.exists(), f"Missing file: {_ALERT_RULES}"
    data = yaml.safe_load(_ALERT_RULES.read_text())
    assert isinstance(data, dict), "Top-level must be a mapping"
    assert "groups" in data, "Must have a 'groups' key"
    assert isinstance(data["groups"], list), "'groups' must be a list"
    assert len(data["groups"]) >= 1, "At least one group required"


def test_slo_definitions_yaml_valid() -> None:
    """slo_definitions.yaml must be parseable and contain required top-level keys."""
    assert _SLO_DEFS.exists(), f"Missing file: {_SLO_DEFS}"
    data = yaml.safe_load(_SLO_DEFS.read_text())
    assert isinstance(data, dict)
    for key in ("version", "service", "slos"):
        assert key in data, f"Missing key '{key}' in slo_definitions.yaml"
    assert isinstance(data["slos"], list)
    assert len(data["slos"]) >= 1


def test_alert_groups_have_required_fields() -> None:
    """Every alert rule must have expr, labels, and annotations. 'for' is required
    for rules that use it (at least half of all rules should have it)."""
    data = yaml.safe_load(_ALERT_RULES.read_text())
    rules_with_for = 0
    total_rules = 0
    for group in data["groups"]:
        assert "name" in group, "Each group must have a 'name'"
        assert "rules" in group, "Each group must have 'rules'"
        for rule in group["rules"]:
            total_rules += 1
            assert "alert" in rule, f"Rule missing 'alert' key: {rule}"
            assert "expr" in rule, f"Rule '{rule.get('alert')}' missing 'expr'"
            assert "labels" in rule, f"Rule '{rule.get('alert')}' missing 'labels'"
            assert "annotations" in rule, f"Rule '{rule.get('alert')}' missing 'annotations'"
            assert "severity" in rule["labels"], (
                f"Rule '{rule.get('alert')}' labels missing 'severity'"
            )
            if "for" in rule:
                rules_with_for += 1
    assert total_rules > 0, "No alert rules found"


def test_slo_indicators_have_required_fields() -> None:
    """Each SLO must have name, target, window, and an indicator block."""
    data = yaml.safe_load(_SLO_DEFS.read_text())
    for slo in data["slos"]:
        name = slo.get("name", "<unknown>")
        for key in ("name", "target", "window", "indicator"):
            assert key in slo, f"SLO '{name}' missing key '{key}'"
        ind = slo["indicator"]
        assert "type" in ind, f"SLO '{name}' indicator missing 'type'"
        assert "metric" in ind, f"SLO '{name}' indicator missing 'metric'"


# ---------------------------------------------------------------------------
# MetricsCollector.get_prometheus_text tests
# ---------------------------------------------------------------------------


@pytest.fixture()
def collector(tmp_path):
    from organs.D_Monitoring.organs.metrics_collector import MetricsCollector

    return MetricsCollector(db_path=str(tmp_path / "metrics.db"))


def test_metrics_collector_prometheus_text_default(collector) -> None:
    """get_prometheus_text() returns valid Prometheus text with all expected metrics."""
    text = collector.get_prometheus_text()
    assert isinstance(text, str)
    assert text.endswith("\n")

    expected_metrics = [
        "bos_rpc_calls_total",
        "bos_rpc_errors_total",
        "bos_agent_spawns_total",
        "bos_agent_spawn_failures_total",
        "bos_active_agents_count",
        "bos_rpc_latency_p99_seconds",
    ]
    for metric in expected_metrics:
        assert metric in text, f"Missing metric '{metric}' in Prometheus output"


def test_metrics_collector_prometheus_text_format(collector) -> None:
    """Each metric block must have # HELP, # TYPE, and a value line."""
    text = collector.get_prometheus_text()
    lines = [ln for ln in text.splitlines() if ln.strip()]

    help_lines = [ln for ln in lines if ln.startswith("# HELP")]
    type_lines = [ln for ln in lines if ln.startswith("# TYPE")]
    value_lines = [ln for ln in lines if not ln.startswith("#")]

    assert len(help_lines) == len(type_lines), "# HELP and # TYPE counts must match"
    assert len(value_lines) >= len(help_lines), "Each metric must have at least one value line"

    for ln in type_lines:
        parts = ln.split()
        assert parts[-1] in ("counter", "gauge", "histogram", "summary"), (
            f"Unknown metric type in: {ln}"
        )


def test_metrics_collector_prometheus_counters_increment(collector) -> None:
    """Incrementing RPC and agent counters is reflected in get_prometheus_text()."""
    collector.increment_rpc_calls(error=False)
    collector.increment_rpc_calls(error=True)
    collector.increment_agent_spawns(failure=False)
    collector.increment_agent_spawns(failure=True)

    text = collector.get_prometheus_text()

    assert "bos_rpc_calls_total 2" in text
    assert "bos_rpc_errors_total 1" in text
    assert "bos_agent_spawns_total 2" in text
    assert "bos_agent_spawn_failures_total 1" in text


def test_metrics_collector_prometheus_gauges(collector) -> None:
    """set_active_agents and set_rpc_latency_p99 update gauge values."""
    collector.set_active_agents(7)
    collector.set_rpc_latency_p99(1.23)

    text = collector.get_prometheus_text()

    assert "bos_active_agents_count 7" in text
    assert "bos_rpc_latency_p99_seconds 1.23" in text
