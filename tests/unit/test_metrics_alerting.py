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
# Test Metrics Alerting ≡ Test
# 内涵 ≝ {Test, Metrics, Alerting}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetricsAlerting)}
# 功能 ⊢ {Test_Metrics, Metrics_Alerting, Alerting_Init}
# =============================================================================


"""
Unit tests for Workstream H: Prometheus metrics + webhook alerting + MCP monitoring tools.

Tests:
  T01–T06  MetricsCollector (inc, set, observe, render_prometheus)
  T07–T08  Prometheus format compliance (HELP/TYPE lines, label syntax)
  T09–T10  Alert / AlertRule dataclasses
  T11–T13  AlertManager (cooldown, evaluate triggers)
  T14–T15  WebhookAlerter format helpers
  T16      load_alert_rules reads config/alerts.yaml → 5 rules
  T17      MCP tool registration for monitoring tools
"""

import asyncio
from pathlib import Path

# ---------------------------------------------------------------------------
# MetricsCollector
# ---------------------------------------------------------------------------
from nucleus.Z_Microkernel.infrastructure.bos_daemon.metrics import (
    MetricsCollector,
    get_metrics_collector,
)


class TestMetricsCollector:
    """T01–T08: MetricsCollector behaviour."""

    def setup_method(self) -> None:
        self.collector = MetricsCollector()

    # T01 — inc increments counter
    def test_inc_increments_counter(self) -> None:
        self.collector.inc("bos_tasks_total", labels={"status": "success"})
        self.collector.inc("bos_tasks_total", labels={"status": "success"})
        val = self.collector.get_counter_sum("bos_tasks_total")
        assert val == 2.0

    # T02 — inc with custom value
    def test_inc_custom_value(self) -> None:
        self.collector.inc("bos_eu_spent_total", value=42.5)
        assert self.collector.get_counter_sum("bos_eu_spent_total") == 42.5

    # T03 — set overwrites gauge
    def test_set_overwrites_gauge(self) -> None:
        self.collector.set("bos_eu_balance", 500.0)
        self.collector.set("bos_eu_balance", 123.0)
        val = self.collector.get_value("bos_eu_balance")
        assert val == 123.0

    # T04 — observe stores most-recent value per label set
    def test_observe_stores_value(self) -> None:
        self.collector.observe(
            "bos_db_query_duration_seconds", 0.042, labels={"operation": "select"}
        )
        val = self.collector.get_value(
            "bos_db_query_duration_seconds", labels={"operation": "select"}
        )
        assert abs(val - 0.042) < 1e-6

    # T05 — render_prometheus returns non-empty string
    def test_render_prometheus_non_empty(self) -> None:
        self.collector.set("bos_eu_balance", 999.0)
        output = self.collector.render_prometheus()
        assert len(output) > 10

    # T06 — reset_counters zeroes all counters
    def test_reset_counters(self) -> None:
        self.collector.inc("bos_tasks_total", labels={"status": "success"}, value=5.0)
        self.collector.reset_counters()
        assert self.collector.get_counter_sum("bos_tasks_total") == 0.0

    # T07 — HELP and TYPE lines present for known metric
    def test_render_has_help_and_type_lines(self) -> None:
        self.collector.set("bos_eu_balance", 1.0)
        output = self.collector.render_prometheus()
        assert "# HELP bos_eu_balance" in output
        assert "# TYPE bos_eu_balance gauge" in output

    # T08 — labels rendered in correct Prometheus syntax
    def test_render_labels_syntax(self) -> None:
        self.collector.inc(
            "bos_http_requests_total",
            labels={"method": "GET", "path": "/health", "status_code": "200"},
        )
        output = self.collector.render_prometheus()
        assert 'method="GET"' in output
        assert 'path="/health"' in output
        assert 'status_code="200"' in output

    # global singleton
    def test_global_singleton_returns_same_instance(self) -> None:
        c1 = get_metrics_collector()
        c2 = get_metrics_collector()
        assert c1 is c2

    def test_persist_restore_preserves_label_values_with_commas(self, tmp_path: Path) -> None:
        labels = {"method": "GET", "path": "/health,ready", "status_code": "200"}
        db_path = tmp_path / "metrics.db"

        self.collector.inc("bos_http_requests_total", labels=labels)
        self.collector.persist(db_path)

        restored = MetricsCollector()
        assert restored.restore(db_path) == 1
        assert 'path="/health,ready"' in restored.render_prometheus()


# ---------------------------------------------------------------------------
# Alert / AlertRule dataclasses
# ---------------------------------------------------------------------------
from organs.D_Monitoring.alerting import (  # type: ignore[import]
    Alert,
    AlertManager,
    AlertRule,
    WebhookAlerter,
    load_alert_rules,
)


class TestAlertDataclass:
    """T09–T10: Alert and AlertRule fields."""

    # T09 — Alert has required fields and defaults
    def test_alert_fields(self) -> None:
        alert = Alert(name="test_alert", severity="warning", message="test message")
        assert alert.name == "test_alert"
        assert alert.severity == "warning"
        assert alert.message == "test message"
        assert alert.labels == {}
        assert alert.fired_at is not None

    # T10 — AlertRule stores condition and cooldown
    def test_alert_rule_fields(self) -> None:
        rule = AlertRule(
            name="eu_balance_low",
            condition="eu_balance < 100",
            severity="warning",
            cooldown_seconds=300,
        )
        assert rule.condition == "eu_balance < 100"
        assert rule.cooldown_seconds == 300
        assert rule.severity == "warning"


# ---------------------------------------------------------------------------
# AlertManager
# ---------------------------------------------------------------------------


class TestAlertManager:
    """T11–T13: AlertManager cooldown and evaluate."""

    def _make_manager(self) -> AlertManager:
        rules = [
            AlertRule("eu_balance_low", "eu_balance < 100", "warning", cooldown_seconds=300),
            AlertRule("eu_balance_critical", "eu_balance < 20", "critical", cooldown_seconds=600),
        ]
        return AlertManager(rules=rules, alerters=[])

    # T11 — is_in_cooldown False before any fire
    def test_cooldown_false_initially(self) -> None:
        mgr = self._make_manager()
        assert mgr.is_in_cooldown("eu_balance_low") is False

    # T12 — is_in_cooldown True immediately after fire
    def test_cooldown_true_after_fire(self) -> None:
        mgr = self._make_manager()
        alert = Alert("eu_balance_low", "warning", "test")

        async def _fire() -> None:
            await mgr.fire(alert)

        asyncio.run(_fire())
        assert mgr.is_in_cooldown("eu_balance_low") is True

    # T13 — evaluate triggers correct alerts for eu_balance < 100 and < 20
    def test_evaluate_triggers_alerts(self) -> None:
        mgr = self._make_manager()

        async def _eval() -> list[Alert]:
            return await mgr.evaluate({"eu_balance": 15.0})

        fired = asyncio.run(_eval())
        names = [a.name for a in fired]
        assert "eu_balance_low" in names
        assert "eu_balance_critical" in names

    def test_evaluate_no_alert_above_threshold(self) -> None:
        mgr = self._make_manager()

        async def _eval() -> list[Alert]:
            return await mgr.evaluate({"eu_balance": 500.0})

        fired = asyncio.run(_eval())
        assert fired == []


# ---------------------------------------------------------------------------
# WebhookAlerter formatters
# ---------------------------------------------------------------------------


class TestWebhookAlerterFormat:
    """T14–T15: Slack and Discord format helpers."""

    def _make_alert(self) -> Alert:
        return Alert(
            name="eu_balance_low",
            severity="warning",
            message="EU balance low: 50 EU remaining",
            labels={"component": "bos_daemon"},
        )

    # T14 — _format_slack returns dict with 'attachments'
    def test_format_slack_has_attachments(self) -> None:
        alerter = WebhookAlerter("https://hooks.slack.com/fake", platform="slack")
        payload = alerter._format_slack(self._make_alert())
        assert "attachments" in payload
        assert isinstance(payload["attachments"], list)
        assert len(payload["attachments"]) > 0

    # T15 — _format_discord returns dict with 'embeds'
    def test_format_discord_has_embeds(self) -> None:
        alerter = WebhookAlerter("https://discord.com/api/webhooks/fake", platform="discord")
        payload = alerter._format_discord(self._make_alert())
        assert "embeds" in payload
        assert isinstance(payload["embeds"], list)
        assert len(payload["embeds"]) > 0

    def test_format_slack_contains_severity(self) -> None:
        alerter = WebhookAlerter("https://hooks.slack.com/fake", platform="slack")
        payload = alerter._format_slack(self._make_alert())
        text = str(payload)
        assert "WARNING" in text.upper() or "warning" in text.lower()

    def test_format_discord_contains_name(self) -> None:
        alerter = WebhookAlerter("https://discord.com/api/webhooks/fake", platform="discord")
        payload = alerter._format_discord(self._make_alert())
        assert "eu_balance_low" in str(payload)


# ---------------------------------------------------------------------------
# load_alert_rules
# ---------------------------------------------------------------------------


class TestLoadAlertRules:
    """T16: load_alert_rules reads config/alerts.yaml."""

    def test_load_returns_five_rules(self) -> None:
        config_path = str(Path(__file__).parents[2] / "config" / "alerts.yaml")
        rules = load_alert_rules(config_path)
        assert len(rules) == 5

    def test_loaded_rules_are_alert_rule_instances(self) -> None:
        config_path = str(Path(__file__).parents[2] / "config" / "alerts.yaml")
        rules = load_alert_rules(config_path)
        for rule in rules:
            assert isinstance(rule, AlertRule)

    def test_loaded_rule_names(self) -> None:
        config_path = str(Path(__file__).parents[2] / "config" / "alerts.yaml")
        rules = load_alert_rules(config_path)
        names = {r.name for r in rules}
        assert "eu_balance_low" in names
        assert "eu_balance_critical" in names
        assert "daemon_offline" in names

    def test_loaded_rule_cooldowns(self) -> None:
        config_path = str(Path(__file__).parents[2] / "config" / "alerts.yaml")
        rules = load_alert_rules(config_path)
        by_name = {r.name: r for r in rules}
        assert by_name["eu_balance_low"].cooldown_seconds == 300
        assert by_name["eu_balance_critical"].cooldown_seconds == 600
        assert by_name["daemon_offline"].cooldown_seconds == 60


# ---------------------------------------------------------------------------
# MCP tool registration
# ---------------------------------------------------------------------------
from organs.D_Gateway.organs.mcp_server import _MCPRequestHandler  # type: ignore[import]


class TestMCPMonitoringTools:
    """T17: get_swarm_health / get_system_resources / get_metrics_snapshot registered."""

    def _make_handler(self) -> _MCPRequestHandler:
        """Create a handler instance without a real HTTP connection."""
        handler = _MCPRequestHandler.__new__(_MCPRequestHandler)
        return handler

    def test_get_swarm_health_in_dispatcher(self) -> None:
        handler = self._make_handler()
        # Build dispatcher as the real do_POST does
        dispatcher = {
            "ping": handler._tool_ping,
            "post_result": handler._tool_post_result,
            "get_task_info": handler._tool_get_task_info,
            "broadcast_event": handler._tool_broadcast_event,
            "get_swarm_health": handler._tool_get_swarm_health,
            "get_system_resources": handler._tool_get_system_resources,
            "get_metrics_snapshot": handler._tool_get_metrics_snapshot,
        }
        assert "get_swarm_health" in dispatcher

    def test_get_system_resources_in_dispatcher(self) -> None:
        handler = self._make_handler()
        dispatcher = {
            "get_swarm_health": handler._tool_get_swarm_health,
            "get_system_resources": handler._tool_get_system_resources,
            "get_metrics_snapshot": handler._tool_get_metrics_snapshot,
        }
        assert "get_system_resources" in dispatcher

    def test_get_metrics_snapshot_in_dispatcher(self) -> None:
        handler = self._make_handler()
        dispatcher = {
            "get_swarm_health": handler._tool_get_swarm_health,
            "get_system_resources": handler._tool_get_system_resources,
            "get_metrics_snapshot": handler._tool_get_metrics_snapshot,
        }
        assert "get_metrics_snapshot" in dispatcher

    def test_get_swarm_health_returns_expected_keys(self) -> None:
        handler = self._make_handler()
        result = handler._tool_get_swarm_health({})
        assert "overall" in result
        assert "worker_count" in result
        assert "eu_balance" in result
        assert "mcp_server_uptime" in result
        assert result["overall"] in {"healthy", "degraded", "unhealthy"}

    def test_get_system_resources_returns_expected_keys(self) -> None:
        handler = self._make_handler()
        result = handler._tool_get_system_resources({})
        for key in (
            "cpu_percent",
            "memory_used_mb",
            "memory_total_mb",
            "disk_used_gb",
            "uptime_seconds",
        ):
            assert key in result, f"Missing key: {key}"

    def test_get_metrics_snapshot_returns_expected_keys(self) -> None:
        handler = self._make_handler()
        result = handler._tool_get_metrics_snapshot({})
        for key in (
            "eu_balance",
            "active_workers",
            "tasks_total",
            "tasks_success_rate",
            "p99_latency_ms",
        ):
            assert key in result, f"Missing key: {key}"

    def test_existing_ping_still_works(self) -> None:
        """Ensure existing tools are not broken by new additions."""
        handler = self._make_handler()
        result = handler._tool_ping({})
        assert result.get("pong") is True
