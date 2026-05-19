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
# Test Alert Router ≡ Test
# 内涵 ≝ {Test, Alert, Router}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestAlertRouter)}
# 功能 ⊢ {Test_Alert, Alert_Router, Router_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: test
# status: active
# ---
"""Unit tests for alert action handlers in AlertRouter."""


import asyncio
import time
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from organs.D_Monitoring.organs.alert_router import (
    ActionResult,
    AlertAction,
    AlertRecord,
    AlertRouter,
    AlertSeverity,
    AutoRestartAction,
    GovernanceEscalationAction,
    LogAlertAction,
    WebhookAlertAction,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_record(
    severity: AlertSeverity = AlertSeverity.WARNING,
    *,
    alert_id: str | None = None,
    source: str = "test-service",
    message: str = "test alert",
) -> AlertRecord:
    return AlertRecord(
        id=alert_id or AlertRouter.make_alert_id(),
        severity=severity,
        source=source,
        message=message,
    )


class _SpyAction(AlertAction):
    """Records every alert it receives."""

    def __init__(self) -> None:
        self.calls: list[AlertRecord] = []

    async def execute(self, alert: AlertRecord) -> ActionResult:
        self.calls.append(alert)
        return ActionResult(
            success=True,
            action_name="SpyAction",
            message="spy ok",
        )


@pytest.fixture()
def router(tmp_path):
    db = str(tmp_path / "alerts.db")
    return AlertRouter(db_path=db)


# ---------------------------------------------------------------------------
# fire_alert dispatches to correct severity handlers
# ---------------------------------------------------------------------------


class TestFireAlertDispatch:
    def test_warning_dispatches_only_to_warning_handlers(self, router: AlertRouter):
        spy_warn = _SpyAction()
        spy_crit = _SpyAction()
        router.register_action(AlertSeverity.WARNING, spy_warn)
        router.register_action(AlertSeverity.CRITICAL, spy_crit)

        record = _make_record(AlertSeverity.WARNING)
        results = asyncio.run(router.fire_alert(record))

        assert any(r.action_name == "SpyAction" for r in results)
        assert len(spy_warn.calls) == 1
        assert spy_warn.calls[0].id == record.id
        assert len(spy_crit.calls) == 0

    def test_critical_does_not_trigger_warning_handlers(self, router: AlertRouter):
        spy_warn = _SpyAction()
        spy_crit = _SpyAction()
        router.register_action(AlertSeverity.WARNING, spy_warn)
        router.register_action(AlertSeverity.CRITICAL, spy_crit)

        record = _make_record(AlertSeverity.CRITICAL)
        asyncio.run(router.fire_alert(record))

        assert len(spy_crit.calls) == 1
        assert len(spy_warn.calls) == 0

    def test_log_action_always_registered(self, router: AlertRouter):
        """LogAlertAction is auto-registered for every severity."""
        record = _make_record(AlertSeverity.INFO)
        results = asyncio.run(router.fire_alert(record))

        assert any(r.action_name == "LogAlertAction" for r in results)

    def test_action_taken_field_updated(self, router: AlertRouter):
        spy = _SpyAction()
        router.register_action(AlertSeverity.WARNING, spy)

        record = _make_record(AlertSeverity.WARNING)
        asyncio.run(router.fire_alert(record))

        assert "SpyAction" in record.action_taken
        assert "LogAlertAction" in record.action_taken

    def test_multiple_actions_all_called(self, router: AlertRouter):
        spies = [_SpyAction() for _ in range(3)]
        for s in spies:
            router.register_action(AlertSeverity.FATAL, s)

        record = _make_record(AlertSeverity.FATAL)
        results = asyncio.run(router.fire_alert(record))

        # 3 spies + 1 LogAlertAction = 4
        assert len(results) == 4
        for s in spies:
            assert len(s.calls) == 1


# ---------------------------------------------------------------------------
# acknowledge
# ---------------------------------------------------------------------------


class TestAcknowledge:
    def test_acknowledge_marks_alert(self, router: AlertRouter):
        record = _make_record(AlertSeverity.WARNING, alert_id="ack-1")
        asyncio.run(router.fire_alert(record))
        assert not record.acknowledged

        router.acknowledge("ack-1")
        assert record.acknowledged

    def test_acknowledge_unknown_raises(self, router: AlertRouter):
        with pytest.raises(KeyError, match="Unknown alert"):
            router.acknowledge("nonexistent")

    def test_acknowledged_removed_from_active(self, router: AlertRouter):
        record = _make_record(AlertSeverity.INFO, alert_id="ack-2")
        asyncio.run(router.fire_alert(record))
        assert len(router.list_active()) == 1

        router.acknowledge("ack-2")
        assert len(router.list_active()) == 0


# ---------------------------------------------------------------------------
# list_active filters by severity
# ---------------------------------------------------------------------------


class TestListActive:
    def test_list_all_active(self, router: AlertRouter):
        for sev in (AlertSeverity.INFO, AlertSeverity.WARNING, AlertSeverity.CRITICAL):
            r = _make_record(sev)
            asyncio.run(router.fire_alert(r))

        assert len(router.list_active()) == 3

    def test_filter_by_severity(self, router: AlertRouter):
        for sev in (AlertSeverity.INFO, AlertSeverity.WARNING, AlertSeverity.CRITICAL):
            r = _make_record(sev)
            asyncio.run(router.fire_alert(r))

        warnings = router.list_active(AlertSeverity.WARNING)
        assert len(warnings) == 1
        assert warnings[0].severity == AlertSeverity.WARNING

    def test_filter_returns_empty_for_no_match(self, router: AlertRouter):
        r = _make_record(AlertSeverity.INFO)
        asyncio.run(router.fire_alert(r))

        assert len(router.list_active(AlertSeverity.FATAL)) == 0


# ---------------------------------------------------------------------------
# GovernanceEscalationAction
# ---------------------------------------------------------------------------


class TestGovernanceEscalation:
    def test_escalation_records_alert_id(self):
        action = GovernanceEscalationAction()
        record = _make_record(AlertSeverity.CRITICAL, alert_id="esc-1")
        result = asyncio.run(action.execute(record))

        assert result.success is True
        assert result.action_name == "GovernanceEscalationAction"
        assert "esc-1" in action.escalated

    def test_escalation_accumulates(self):
        action = GovernanceEscalationAction()
        for i in range(3):
            r = _make_record(AlertSeverity.FATAL, alert_id=f"esc-{i}")
            asyncio.run(action.execute(r))

        assert len(action.escalated) == 3

    def test_integrated_via_router(self, router: AlertRouter):
        escalation = GovernanceEscalationAction()
        router.register_action(AlertSeverity.CRITICAL, escalation)

        record = _make_record(AlertSeverity.CRITICAL, alert_id="esc-int")
        asyncio.run(router.fire_alert(record))

        assert "esc-int" in escalation.escalated


# ---------------------------------------------------------------------------
# AutoRestartAction — cooldown
# ---------------------------------------------------------------------------


class TestAutoRestart:
    def test_first_restart_succeeds(self):
        action = AutoRestartAction(cooldown_seconds=60.0)
        record = _make_record(AlertSeverity.FATAL, source="svc-A")
        result = asyncio.run(action.execute(record))

        assert result.success is True
        assert result.action_name == "AutoRestartAction"
        assert "svc-A" in action.restart_log

    def test_cooldown_blocks_second_restart(self):
        action = AutoRestartAction(cooldown_seconds=60.0)
        r1 = _make_record(AlertSeverity.FATAL, source="svc-B")
        asyncio.run(action.execute(r1))

        r2 = _make_record(AlertSeverity.FATAL, source="svc-B")
        result = asyncio.run(action.execute(r2))

        assert result.success is False
        assert "Cooldown active" in result.message
        assert len(action.restart_log) == 1  # only the first one

    def test_cooldown_expires_allows_restart(self):
        action = AutoRestartAction(cooldown_seconds=0.1)
        r1 = _make_record(AlertSeverity.FATAL, source="svc-C")
        asyncio.run(action.execute(r1))

        time.sleep(0.15)

        r2 = _make_record(AlertSeverity.FATAL, source="svc-C")
        result = asyncio.run(action.execute(r2))

        assert result.success is True
        assert len(action.restart_log) == 2

    def test_integrated_via_router(self, router: AlertRouter):
        restart = AutoRestartAction(cooldown_seconds=60.0)
        router.register_action(AlertSeverity.FATAL, restart)

        record = _make_record(AlertSeverity.FATAL, source="svc-D")
        results = asyncio.run(router.fire_alert(record))

        assert any(r.action_name == "AutoRestartAction" and r.success for r in results)
        assert "svc-D" in restart.restart_log


# ---------------------------------------------------------------------------
# LogAlertAction standalone
# ---------------------------------------------------------------------------


class TestLogAlertAction:
    def test_log_action_returns_success(self):
        action = LogAlertAction()
        record = _make_record(AlertSeverity.INFO, alert_id="log-1")
        result = asyncio.run(action.execute(record))

        assert result.success is True
        assert result.action_name == "LogAlertAction"

    def test_log_action_handles_all_severities(self):
        action = LogAlertAction()
        for sev in AlertSeverity:
            record = _make_record(sev)
            result = asyncio.run(action.execute(record))
            assert result.success is True


# ---------------------------------------------------------------------------
# WebhookAlertAction
# ---------------------------------------------------------------------------


class TestWebhookAlertAction:
    def test_webhook_action_initializes(self):
        action = WebhookAlertAction(webhook_url="https://example.com/webhook")
        assert action.webhook_url == "https://example.com/webhook"
        assert action.headers == {}

    def test_webhook_action_with_headers(self):
        action = WebhookAlertAction(
            webhook_url="https://example.com/webhook",
            headers={"Authorization": "Bearer secret"},
        )
        assert action.headers["Authorization"] == "Bearer secret"

    def test_webhook_action_records_sent(self):
        action = WebhookAlertAction(webhook_url="https://example.com/webhook")
        record = _make_record(AlertSeverity.CRITICAL, alert_id="wh-1")
        mock_response = MagicMock(is_success=True)
        mock_client = MagicMock()
        mock_client.post = AsyncMock(return_value=mock_response)
        mock_async_client = MagicMock()
        mock_async_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_async_client.__aexit__ = AsyncMock(return_value=False)

        with patch("httpx.AsyncClient", return_value=mock_async_client):
            result = asyncio.run(action.execute(record))

        assert result.action_name == "WebhookAlertAction"
        assert result.success is True
        assert "wh-1" in action._sent
        mock_client.post.assert_awaited_once()

    def test_webhook_action_handles_httpx_error(self):
        action = WebhookAlertAction(webhook_url="https://example.com/webhook")
        record = _make_record(AlertSeverity.CRITICAL, alert_id="wh-err")
        mock_client = MagicMock()
        mock_client.post = AsyncMock(side_effect=httpx.ConnectError("connect failed"))
        mock_async_client = MagicMock()
        mock_async_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_async_client.__aexit__ = AsyncMock(return_value=False)

        with patch("httpx.AsyncClient", return_value=mock_async_client):
            result = asyncio.run(action.execute(record))

        assert result.action_name == "WebhookAlertAction"
        assert result.success is False
        assert "wh-err" in action._sent

    def test_webhook_registers_to_router(self, tmp_path):
        db = str(tmp_path / "wh.db")
        router = AlertRouter(db_path=db)
        router.set_webhook("https://example.com/hook")
        assert router._webhook_action is not None
        assert router._webhook_action.webhook_url == "https://example.com/hook"


class TestRotatingLogHandler:
    """Test RotatingFileHandler integration in SystemLogger."""

    def test_system_logger_rotating_handler(self, tmp_path):
        import logging
        import pathlib

        from nucleus.Z_Microkernel.infrastructure.monitoring.system_logger import SystemLogger

        log_file = str(tmp_path / "rotating.log")
        logger = SystemLogger(
            name="test-rotate",
            level=logging.DEBUG,
            output_file=log_file,
            max_bytes=1024,
            backup_count=3,
        )
        # Log a few messages
        logger.debug("debug msg")
        logger.info("info msg")
        logger.warning("warning msg")

        for handler in logger.logger.handlers:
            handler.flush()

        # Verify file was created
        assert pathlib.Path(log_file).exists()

        # RotatingFileHandler may roll the first entries into backup files.
        rotated_contents = "\n".join(
            path.read_text() for path in sorted(pathlib.Path(log_file).parent.glob("rotating.log*"))
        )
        assert "debug msg" in rotated_contents
        assert "info msg" in rotated_contents
        assert "warning msg" in rotated_contents

    def test_log_level_string(self, tmp_path, caplog):
        from nucleus.Z_Microkernel.infrastructure.monitoring.system_logger import SystemLogger

        log_file = str(tmp_path / "level.log")
        logger = SystemLogger(
            name="test-level",
            level="DEBUG",
            output_file=log_file,
        )
        logger.debug("should appear")
        logger.debug("should appear 2")

        import pathlib

        content = pathlib.Path(log_file).read_text()
        assert "should appear" in content


class TestGrafanaExporter:
    """Test GrafanaExporter dashboard generation."""

    def test_grafana_exporter_generates_json(self):
        from organs.D_Monitoring.organs.grafana_exporter import GrafanaExporter

        exporter = GrafanaExporter(dashboard_title="Test Dashboard")
        result = exporter.export()

        assert result["title"] == "Test Dashboard"
        assert "panels" in result
        assert len(result["panels"]) >= 8
        assert result["schemaVersion"] == 38
        assert "templating" in result

    def test_grafana_exporter_has_datasource_variable(self):
        from organs.D_Monitoring.organs.grafana_exporter import GrafanaExporter

        exporter = GrafanaExporter()
        result = exporter.export()
        templating = result["templating"]["list"]

        ds_vars = [t for t in templating if "DS_PROMETHEUS" in t.get("name", "")]
        assert len(ds_vars) >= 1

    def test_grafana_exporter_export_json_string(self):
        from organs.D_Monitoring.organs.grafana_exporter import GrafanaExporter

        exporter = GrafanaExporter()
        json_str = exporter.export_json(indent=2)

        assert "Test Dashboard" not in json_str  # default title
        assert '"title"' in json_str
        import json

        parsed = json.loads(json_str)
        assert "panels" in parsed

    def test_grafana_exporter_start_propagates_unexpected_error(self, monkeypatch):
        from organs.D_Monitoring.organs import grafana_exporter as exporter_module
        from organs.D_Monitoring.organs.grafana_exporter import GrafanaExporter

        class UnexpectedStartError(Exception):
            """Sentinel error for propagation checks."""

        def raise_unexpected_start_error(_port: int, *args, **kwargs) -> None:
            raise UnexpectedStartError("start boom")

        monkeypatch.setattr(exporter_module, "_PROMETHEUS_AVAILABLE", True)
        monkeypatch.setattr(
            exporter_module,
            "start_http_server",
            raise_unexpected_start_error,
        )

        exporter = GrafanaExporter()

        with pytest.raises(UnexpectedStartError, match="start boom"):
            exporter.start()

        assert exporter._running is False

    def test_grafana_exporter_poll_propagates_unexpected_status_error(self, monkeypatch):
        import bin.bos_cli.status as status_module
        from organs.D_Monitoring.organs import grafana_exporter as exporter_module
        from organs.D_Monitoring.organs.grafana_exporter import GrafanaExporter

        class UnexpectedStatusError(Exception):
            """Sentinel error for propagation checks."""

        def raise_unexpected_status_error(*, verbose: bool = False):
            raise UnexpectedStatusError("status boom")

        def raise_import_error(_name: str):
            raise ImportError("skip optional metrics")

        exporter = GrafanaExporter()
        exporter._running = True

        monkeypatch.setattr(
            status_module,
            "collect_system_status",
            raise_unexpected_status_error,
        )
        monkeypatch.setattr(exporter_module.importlib, "import_module", raise_import_error)
        monkeypatch.setattr(
            exporter_module.time,
            "sleep",
            lambda _seconds: setattr(exporter, "_running", False),
        )

        try:
            with pytest.raises(UnexpectedStatusError, match="status boom"):
                exporter._poll_metrics()
        finally:
            exporter._running = False
