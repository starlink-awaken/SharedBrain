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
# Test Alert Rules ≡ Test
# 内涵 ≝ {Test, Alert, Rules}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAlertRules)}
# 功能 ⊢ {Test_Alert, Alert_Rules, Rules_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: organ
# status: active
# ---

"""Tests for monitoring/alert_rules.yaml — structure, thresholds, uniqueness."""

from pathlib import Path

import pytest
import yaml

_ROOT = Path(__file__).resolve().parents[3]
_ALERT_FILE = _ROOT / "monitoring" / "alert_rules.yaml"


@pytest.fixture(scope="module")
def alert_data() -> dict:
    """Load and parse the alert rules YAML."""
    assert _ALERT_FILE.exists(), f"Alert rules file not found: {_ALERT_FILE}"
    with open(_ALERT_FILE) as f:
        data = yaml.safe_load(f)
    assert isinstance(data, dict), "Alert rules YAML must be a mapping"
    return data


@pytest.fixture(scope="module")
def all_rules(alert_data: dict) -> list[dict]:
    """Extract all rules from all groups."""
    rules = []
    for group in alert_data.get("groups", []):
        rules.extend(group.get("rules", []))
    return rules


class TestAlertRulesStructure:
    """Validate overall YAML structure."""

    def test_groups_key_exists(self, alert_data: dict):
        assert "groups" in alert_data

    def test_groups_is_list(self, alert_data: dict):
        assert isinstance(alert_data["groups"], list)

    def test_at_least_one_group(self, alert_data: dict):
        assert len(alert_data["groups"]) >= 1

    def test_each_group_has_name(self, alert_data: dict):
        for group in alert_data["groups"]:
            assert "name" in group, f"Group missing 'name': {group}"
            assert isinstance(group["name"], str)

    def test_each_group_has_rules(self, alert_data: dict):
        for group in alert_data["groups"]:
            assert "rules" in group, f"Group {group.get('name')} missing 'rules'"
            assert isinstance(group["rules"], list)


class TestAlertRuleFields:
    """Validate individual rule fields."""

    def test_at_least_10_rules(self, all_rules: list[dict]):
        assert len(all_rules) >= 10, f"Expected >= 10 rules, got {len(all_rules)}"

    def test_each_rule_has_alert_name(self, all_rules: list[dict]):
        for rule in all_rules:
            assert "alert" in rule, f"Rule missing 'alert' field: {rule}"
            assert isinstance(rule["alert"], str)
            assert len(rule["alert"]) > 0

    def test_each_rule_has_expr(self, all_rules: list[dict]):
        for rule in all_rules:
            assert "expr" in rule, f"Rule {rule.get('alert')} missing 'expr'"
            assert isinstance(rule["expr"], str)
            assert len(rule["expr"].strip()) > 0

    def test_each_rule_has_labels(self, all_rules: list[dict]):
        for rule in all_rules:
            assert "labels" in rule, f"Rule {rule.get('alert')} missing 'labels'"
            assert isinstance(rule["labels"], dict)

    def test_each_rule_has_severity(self, all_rules: list[dict]):
        valid_severities = {"critical", "warning", "info"}
        for rule in all_rules:
            sev = rule.get("labels", {}).get("severity")
            assert sev in valid_severities, f"Rule {rule.get('alert')} has invalid severity: {sev}"

    def test_each_rule_has_annotations(self, all_rules: list[dict]):
        for rule in all_rules:
            ann = rule.get("annotations", {})
            assert isinstance(ann, dict)
            assert "summary" in ann, f"Rule {rule.get('alert')} missing summary annotation"
            assert "description" in ann, f"Rule {rule.get('alert')} missing description annotation"


class TestAlertNameUniqueness:
    """Ensure no duplicate alert names."""

    def test_unique_alert_names(self, all_rules: list[dict]):
        names = [r["alert"] for r in all_rules]
        duplicates = [n for n in names if names.count(n) > 1]
        assert len(duplicates) == 0, f"Duplicate alert names: {set(duplicates)}"


class TestAlertThresholds:
    """Validate that thresholds in expressions are numeric."""

    def test_expressions_contain_numeric_thresholds(self, all_rules: list[dict]):
        """Every expr should contain at least one numeric comparison value."""
        import re

        number_pattern = re.compile(r"\d+\.?\d*")
        for rule in all_rules:
            expr = rule["expr"]
            matches = number_pattern.findall(expr)
            assert len(matches) > 0, f"Rule {rule['alert']} expr has no numeric threshold: {expr}"

    def test_for_duration_valid(self, all_rules: list[dict]):
        """'for' field should be a valid Prometheus duration."""
        import re

        duration_pattern = re.compile(r"^\d+[smhd]$")
        for rule in all_rules:
            if "for" in rule:
                assert duration_pattern.match(rule["for"]), (
                    f"Rule {rule['alert']} has invalid 'for' duration: {rule['for']}"
                )


class TestExpectedAlerts:
    """Verify all 10 required alert scenarios are present."""

    EXPECTED_KEYWORDS = [
        "latency",
        "error",
        "memory",
        "disk",
        "federation",
        "queue",
        "heartbeat",
        "pool",
        "certificate",
        "backup",
    ]

    def test_all_scenarios_covered(self, all_rules: list[dict]):
        all_text = " ".join(
            f"{r.get('alert', '')} {r.get('annotations', {}).get('summary', '')}" for r in all_rules
        ).lower()
        missing = [kw for kw in self.EXPECTED_KEYWORDS if kw not in all_text]
        assert not missing, f"Alert scenarios not covered: {missing}"
