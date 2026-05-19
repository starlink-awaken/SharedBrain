from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: bin/AGENTS.md
Layer: L3
Summary: Regression guards for user-adjacent auxiliary CLI modules.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Aux Cli Commands ≡ Test
# 内涵 ≝ {Test, Aux, Cli, Commands}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAuxCliCommands)}
# 功能 ⊢ {Test_Aux, Aux_Cli, Cli_Init}
# =============================================================================



import argparse
import os
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from bin.bos_cli import (
    committee,
    conductor_cmd,
    health,
    migrate,
    roles,
    tenant,
    vision,
    workflow_cmd,
)
from bin.bos_cli.api_client import DaemonConnectionError


def test_workflow_parser_registers_recommend_subcommand() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    workflow_cmd.register_workflow_parser(subparsers)

    args = parser.parse_args(["workflow", "recommend", "deadline"])
    assert args.command == "workflow"
    assert args.workflow_cmd == "recommend"
    assert args.constraint == "deadline"


def test_committee_parser_registers_deliberate_subcommand() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    committee.register_committee_parser(subparsers)

    args = parser.parse_args(
        ["committee", "deliberate", "--domain", "product", "--topic", "Launch"]
    )
    assert args.command == "committee"
    assert args.committee_cmd == "deliberate"
    assert args.domain == "product"
    assert args.topic == "Launch"


def test_committee_unknown_subcommand_exits_with_error(monkeypatch: pytest.MonkeyPatch) -> None:
    errors: list[str] = []
    monkeypatch.setattr(committee, "print_error", errors.append)

    with pytest.raises(SystemExit) as exc_info:
        committee.handle_committee(SimpleNamespace(committee_cmd="unknown"))

    assert exc_info.value.code == 1
    assert errors == ["Unknown committee subcommand: unknown"]


def test_workflow_unknown_subcommand_exits_with_error(monkeypatch: pytest.MonkeyPatch) -> None:
    errors: list[str] = []
    monkeypatch.setattr(workflow_cmd, "print_error", errors.append)

    with pytest.raises(SystemExit) as exc_info:
        workflow_cmd.handle_workflow(SimpleNamespace(workflow_cmd="unknown"))

    assert exc_info.value.code == 1
    assert errors == ["Unknown workflow subcommand: unknown"]


def test_roles_parser_registers_info_subcommand() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    roles.register_roles_parser(subparsers)

    args = parser.parse_args(["roles", "info", "engineer"])
    assert args.command == "roles"
    assert args.roles_cmd == "info"
    assert args.role_id == "engineer"


def test_conductor_parser_registers_gate_review_subcommand() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    conductor_cmd.register_conductor_parser(subparsers)

    args = parser.parse_args(["conductor", "gate-review", "--phase", "12"])
    assert args.command == "conductor"
    assert args.conductor_cmd == "gate-review"
    assert args.phase == 12


def test_conductor_unknown_subcommand_shows_usage(capsys: pytest.CaptureFixture[str]) -> None:
    conductor_cmd.handle_conductor(SimpleNamespace(conductor_cmd="unknown"))

    out = capsys.readouterr().out
    assert "Usage: bos conductor" in out


def test_tenant_parser_registers_set_quota_subcommand() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    tenant.register_tenant_parser(subparsers)

    args = parser.parse_args(["tenant", "set-quota", "acme", "42"])
    assert args.command == "tenant"
    assert args.tenant_cmd == "set-quota"
    assert args.tenant_id == "acme"
    assert args.quota == 42.0


def test_tenant_create_success_prints_confirmation(monkeypatch: pytest.MonkeyPatch) -> None:
    created = SimpleNamespace(tenant_id="acme", name="Acme", eu_quota=12.5)
    messages: list[str] = []
    fake_manager = SimpleNamespace(create_tenant=lambda **_: created)
    monkeypatch.setattr(tenant, "_manager", fake_manager)
    monkeypatch.setattr(tenant, "print_success", messages.append)

    tenant.handle_tenant_create(SimpleNamespace(tenant_id="acme", name="Acme", quota=12.5))

    assert messages == ["Tenant 'acme' (Acme) created with quota 12.50 EU."]


def test_migrate_parser_registers_create_subcommand() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    migrate.register_migrate_parser(subparsers)

    args = parser.parse_args(["migrate", "create", "add_index"])
    assert args.command == "migrate"
    assert args.migrate_cmd == "create"
    assert args.migration_name == "add_index"


def test_handle_migrate_dispatches_status_and_exits(monkeypatch: pytest.MonkeyPatch) -> None:
    called: dict[str, object] = {}

    def fake_status(db_path):
        called["db_path"] = db_path
        return 0

    monkeypatch.setattr(migrate, "cmd_status", fake_status)

    with pytest.raises(SystemExit) as exc_info:
        migrate.handle_migrate(SimpleNamespace(db=None, migrate_cmd="status"))

    assert exc_info.value.code == 0
    assert called["db_path"] == migrate._DEFAULT_DB


def test_vision_module_unexpected_runtime_error_bubbles(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "bin.bos_cli.api_client.bos_call",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(RuntimeError("boom")),
    )

    with pytest.raises(RuntimeError, match="boom"):
        vision.handle_vision(SimpleNamespace(objective="Improve throughput"))


def test_vision_module_daemon_disconnect_exits_with_guidance(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    errors: list[str] = []
    infos: list[str] = []

    def _raise_disconnect(*_args, **_kwargs):
        raise DaemonConnectionError("offline")

    monkeypatch.setattr("bin.bos_cli.api_client.bos_call", _raise_disconnect)
    monkeypatch.setattr("bin.bos_cli.ui.print_error", errors.append)
    monkeypatch.setattr("bin.bos_cli.ui.print_info", infos.append)

    with pytest.raises(SystemExit) as exc_info:
        vision.handle_vision(SimpleNamespace(objective="Improve throughput"))

    assert exc_info.value.code == 1
    assert errors == ["Daemon unreachable"]
    assert any("bos daemon start" in msg for msg in infos)


def test_health_module_verbose_bubbles_metrics_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _FakeWindow:
        count = 1
        p50 = 1.0
        p95 = 2.0
        p99 = 3.0

    class _FakeDashboard:
        def record(self, *_args, **_kwargs) -> None:
            return None

        def get_window(self, _name: str) -> _FakeWindow:
            return _FakeWindow()

    class _FakeOracle:
        def get_api_success_rate(self) -> float:
            return 1.0

        def get_system_health_score(self) -> float:
            return 1.0

        def get_slo_report(self) -> list[dict[str, object]]:
            raise RuntimeError("oracle boom")

    monkeypatch.setenv("BOS_ROOT", os.getcwd())
    monkeypatch.setattr(
        "bin.bos_cli.api_client.make_request",
        lambda *_args, **_kwargs: {"status": "success", "data": []},
    )
    monkeypatch.setattr("bin.bos_cli.ui.console", MagicMock())
    monkeypatch.setattr("bin.bos_cli.ui.print_success", lambda *_args, **_kwargs: None)
    monkeypatch.setattr("bin.bos_cli.ui.print_warning", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(
        "organs.D_Monitoring.slo_dashboard.get_slo_dashboard",
        lambda: _FakeDashboard(),
    )
    monkeypatch.setattr(
        "nucleus.Z_Microkernel.engine.metrics_oracle.MetricsOracle",
        _FakeOracle,
    )

    with pytest.raises(RuntimeError, match="oracle boom"):
        health.handle_health(SimpleNamespace(verbose=True, json=False))
