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

from __future__ import annotations

import argparse
from types import SimpleNamespace

import pytest

from bin.bos_cli import migrate, roles, tenant, workflow_cmd


def test_workflow_parser_registers_recommend_subcommand() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    workflow_cmd.register_workflow_parser(subparsers)

    args = parser.parse_args(["workflow", "recommend", "deadline"])
    assert args.command == "workflow"
    assert args.workflow_cmd == "recommend"
    assert args.constraint == "deadline"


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
