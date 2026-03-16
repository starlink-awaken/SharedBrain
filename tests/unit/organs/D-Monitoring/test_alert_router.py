# ---
# domain: D-Monitoring
# layer: test
# status: active
# ---
"""Unit tests for alert action handlers in AlertRouter."""

from __future__ import annotations

import asyncio
import time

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

        assert any(
            r.action_name == "AutoRestartAction" and r.success
            for r in results
        )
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
