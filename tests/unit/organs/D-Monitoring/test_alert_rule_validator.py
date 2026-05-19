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
# Test Alert Rule Validator ≡ Test
# 内涵 ≝ {Test, Alert, Rule, Validator}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestAlertRuleValidator)}
# 功能 ⊢ {Test_Alert, Alert_Rule, Rule_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: test
# status: active
# ---

from pathlib import Path

import pytest

from organs.D_Monitoring.organs.alert_rule_validator import (
    AlertRule,
    AlertRuleValidator,
)


@pytest.fixture()
def validator() -> AlertRuleValidator:
    v = AlertRuleValidator()
    v.initialize()
    return v


def _rule(
    rule_id: str = "r1",
    name: str = "High Latency",
    condition: str = "gt",
    threshold: float = 500.0,
    severity: str = "warning",
    metric: str = "http_latency_ms",
    window: int = 300,
    enabled: bool = True,
) -> AlertRule:
    return AlertRule(
        rule_id=rule_id,
        name=name,
        condition=condition,
        threshold=threshold,
        severity=severity,
        metric=metric,
        window_seconds=window,
        enabled=enabled,
    )


class TestValidateRule:
    def test_valid_rule(self, validator: AlertRuleValidator):
        result = validator.validate_rule(_rule())
        assert result.valid is True
        assert result.errors == []

    def test_invalid_condition(self, validator: AlertRuleValidator):
        result = validator.validate_rule(_rule(condition="between"))
        assert result.valid is False
        assert any("condition" in e for e in result.errors)

    def test_invalid_severity(self, validator: AlertRuleValidator):
        result = validator.validate_rule(_rule(severity="disaster"))
        assert result.valid is False
        assert any("severity" in e for e in result.errors)

    def test_negative_window(self, validator: AlertRuleValidator):
        result = validator.validate_rule(_rule(window=-1))
        assert result.valid is False

    def test_missing_metric(self, validator: AlertRuleValidator):
        result = validator.validate_rule(_rule(metric=""))
        assert result.valid is False

    def test_long_window_warning(self, validator: AlertRuleValidator):
        result = validator.validate_rule(_rule(window=100_000))
        assert result.valid is True
        assert len(result.warnings) > 0

    def test_disabled_warning(self, validator: AlertRuleValidator):
        result = validator.validate_rule(_rule(enabled=False))
        assert any("disabled" in w.lower() for w in result.warnings)


class TestTestRule:
    def test_fires_on_match(self, validator: AlertRuleValidator):
        r = _rule(condition="gt", threshold=100)
        assert validator.test_rule(r, [50, 80, 150]) is True

    def test_no_fire(self, validator: AlertRuleValidator):
        r = _rule(condition="gt", threshold=100)
        assert validator.test_rule(r, [10, 20, 30]) is False

    def test_empty_data(self, validator: AlertRuleValidator):
        assert validator.test_rule(_rule(), []) is False

    def test_lt_condition(self, validator: AlertRuleValidator):
        r = _rule(condition="lt", threshold=10)
        assert validator.test_rule(r, [5, 15]) is True

    def test_eq_condition(self, validator: AlertRuleValidator):
        r = _rule(condition="eq", threshold=42)
        assert validator.test_rule(r, [42]) is True
        assert validator.test_rule(r, [41]) is False


class TestDetectConflicts:
    def test_no_conflicts(self, validator: AlertRuleValidator):
        rules = [
            _rule("r1", metric="cpu", condition="gt", threshold=80),
            _rule("r2", metric="mem", condition="gt", threshold=90),
        ]
        assert validator.detect_conflicts(rules) == []

    def test_duplicate_detected(self, validator: AlertRuleValidator):
        rules = [
            _rule("r1", metric="cpu", condition="gt", threshold=80),
            _rule("r2", metric="cpu", condition="gt", threshold=80),
        ]
        conflicts = validator.detect_conflicts(rules)
        assert len(conflicts) == 1
        assert "duplicate" in conflicts[0][2]

    def test_contradictory(self, validator: AlertRuleValidator):
        rules = [
            _rule("r1", metric="cpu", condition="gt", threshold=80),
            _rule("r2", metric="cpu", condition="lt", threshold=80),
        ]
        conflicts = validator.detect_conflicts(rules)
        assert len(conflicts) == 1
        assert "contradict" in conflicts[0][2]

    def test_registered_rules(self, validator: AlertRuleValidator):
        validator.register_rule(_rule("r1", metric="x", condition="gt", threshold=10))
        validator.register_rule(_rule("r2", metric="x", condition="gt", threshold=10))
        conflicts = validator.detect_conflicts()
        assert len(conflicts) == 1


class TestCoverageGaps:
    def test_all_covered(self, validator: AlertRuleValidator):
        validator.register_rule(_rule(metric="cpu"))
        validator.register_rule(_rule("r2", metric="mem"))
        gaps = validator.get_coverage_gaps(["cpu", "mem"])
        assert gaps == []

    def test_gap_detected(self, validator: AlertRuleValidator):
        validator.register_rule(_rule(metric="cpu"))
        gaps = validator.get_coverage_gaps(["cpu", "mem", "disk"])
        assert set(gaps) == {"mem", "disk"}


class TestListRules:
    def test_list_all(self, validator: AlertRuleValidator):
        validator.register_rule(_rule("r1", severity="critical"))
        validator.register_rule(_rule("r2", severity="warning"))
        assert len(validator.list_rules()) == 2

    def test_list_by_severity(self, validator: AlertRuleValidator):
        validator.register_rule(_rule("r1", severity="critical"))
        validator.register_rule(_rule("r2", severity="warning"))
        assert len(validator.list_rules(severity="critical")) == 1


class TestMembraneContract:
    def test_metadata(self, validator: AlertRuleValidator):
        assert validator.get_metadata()["organ"] == "AlertRuleValidator"

    def test_shutdown(self, validator: AlertRuleValidator):
        validator.register_rule(_rule())
        validator.shutdown()
        assert validator.list_rules() == []

    def test_plain_helper_does_not_expose_membrane_attrs(self, validator: AlertRuleValidator):
        assert not hasattr(validator, "organ_id")
        assert not hasattr(validator, "organ_name")
        assert not hasattr(validator, "metadata_path")
        assert not hasattr(validator, "status")


class TestImportHygiene:
    def test_source_no_longer_mentions_basemembrane(self):
        source = (
            Path(__file__).resolve().parents[4]
            / "organs/D_Monitoring/organs/alerting/alert_rule_validator.py"
        )
        assert "BaseMembrane" not in source.read_text(encoding="utf-8")
