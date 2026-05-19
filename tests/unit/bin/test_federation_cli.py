# ---
# domain: shared-brain-bos
# layer: test
# status: active
# ---
from __future__ import annotations

"""
Federation CLI regression tests.
"""

import argparse
import importlib
import json
from unittest.mock import patch

import pytest


def test_federation_parser_registers_guide_subcommand() -> None:
    federation = importlib.import_module("bin.bos_cli.federation")

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    federation.register_federation_parser(subparsers)

    args = parser.parse_args(["federation", "guide"])
    assert args.command == "federation"
    assert args.federation_cmd == "guide"


def test_federation_guide_text_highlights_single_node_default(capsys: pytest.CaptureFixture[str]) -> None:
    federation = importlib.import_module("bin.bos_cli.federation")
    guide = getattr(federation, "handle_federation_guide", None)
    if guide is None:
        pytest.fail("handle_federation_guide is not implemented")

    guide(argparse.Namespace(json=False))

    output = capsys.readouterr().out
    assert "single-node" in output
    assert "promotion-review" in output
    assert "bos health" in output
    assert "bos pulse --follow --metrics --slo" in output
    assert "bos federation doctor" in output


def test_main_routes_federation_guide(capsys: pytest.CaptureFixture[str]) -> None:
    main_module = importlib.import_module("bin.bos_cli.main")

    with patch("sys.argv", ["bos_cli", "federation", "guide"]):
        main_module.main()

    output = capsys.readouterr().out
    assert "Federation Guide" in output
    assert "single-node" in output


def test_federation_parser_registers_doctor_subcommand() -> None:
    federation = importlib.import_module("bin.bos_cli.federation")

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    federation.register_federation_parser(subparsers)

    args = parser.parse_args(["federation", "doctor"])
    assert args.command == "federation"
    assert args.federation_cmd == "doctor"


def test_federation_doctor_text_highlights_missing_identity(
    capsys: pytest.CaptureFixture[str],
) -> None:
    federation = importlib.import_module("bin.bos_cli.federation")
    doctor = getattr(federation, "handle_federation_doctor", None)
    if doctor is None:
        pytest.fail("handle_federation_doctor is not implemented")

    with patch.object(federation, "_load_local_identity", return_value=None):
        doctor(argparse.Namespace(json=False))

    output = capsys.readouterr().out
    assert "Journey: federation" in output
    assert "Status: fail" in output
    assert "Missing node identity" in output
    assert "bos health" in output


def test_federation_doctor_warns_when_federation_is_disabled(
    capsys: pytest.CaptureFixture[str],
) -> None:
    federation = importlib.import_module("bin.bos_cli.federation")
    doctor = getattr(federation, "handle_federation_doctor", None)
    if doctor is None:
        pytest.fail("handle_federation_doctor is not implemented")

    with patch.object(
        federation,
        "_load_local_identity",
        return_value={"node_id": "node-1"},
    ), patch.object(
        federation,
        "_load_federation_config",
        return_value={"federation": {"enabled": False, "peers": []}},
    ):
        doctor(argparse.Namespace(json=False))

    output = capsys.readouterr().out
    assert "Status: warn" in output
    assert "Federation is disabled in config." in output
    assert "Static peers configured: 0" in output


def test_federation_doctor_routes_zero_peers_to_guide(
    capsys: pytest.CaptureFixture[str],
) -> None:
    federation = importlib.import_module("bin.bos_cli.federation")
    doctor = getattr(federation, "handle_federation_doctor", None)
    if doctor is None:
        pytest.fail("handle_federation_doctor is not implemented")

    with patch.object(
        federation,
        "_load_local_identity",
        return_value={"node_id": "node-1"},
    ), patch.object(
        federation,
        "_load_federation_config",
        return_value={"federation": {"enabled": True, "peers": []}},
    ):
        doctor(argparse.Namespace(json=False))

    output = capsys.readouterr().out
    assert "Status: warn" in output
    assert "Static peers configured: 0" in output
    assert "Next suggested command: bos federation guide" in output


def test_federation_doctor_routes_configured_peers_to_status(
    capsys: pytest.CaptureFixture[str],
) -> None:
    federation = importlib.import_module("bin.bos_cli.federation")
    doctor = getattr(federation, "handle_federation_doctor", None)
    if doctor is None:
        pytest.fail("handle_federation_doctor is not implemented")

    with patch.object(
        federation,
        "_load_local_identity",
        return_value={"node_id": "node-1"},
    ), patch.object(
        federation,
        "_load_federation_config",
        return_value={"federation": {"enabled": True, "peers": [{"node_id": "peer-1"}]}},
    ):
        doctor(argparse.Namespace(json=False))

    output = capsys.readouterr().out
    assert "Status: pass" in output
    assert "Static peers configured: 1" in output
    assert "Next suggested command: bos federation status" in output


def test_federation_doctor_json_keeps_public_keys(capsys: pytest.CaptureFixture[str]) -> None:
    federation = importlib.import_module("bin.bos_cli.federation")

    with patch.object(federation, "_load_local_identity", return_value=None):
        federation.handle_federation_doctor(argparse.Namespace(json=True))

    payload = json.loads(capsys.readouterr().out)
    assert set(payload) == {
        "journey",
        "status",
        "ready_checks",
        "blocking_findings",
        "next_suggested_command",
        "fix_hint",
    }


def test_main_routes_federation_doctor(capsys: pytest.CaptureFixture[str]) -> None:
    main_module = importlib.import_module("bin.bos_cli.main")

    with patch("sys.argv", ["bos_cli", "federation", "doctor"]):
        main_module.main()

    output = capsys.readouterr().out
    assert "Journey: federation" in output
    assert "Next suggested command: bos health" in output


def test_federation_approval_pending_alias_emits_preferred_surface_hint(
    capsys: pytest.CaptureFixture[str],
) -> None:
    federation = importlib.import_module("bin.bos_cli.federation")

    with patch("bin.bos_cli.approval.handle_approval_pending") as approval_pending:
        federation.handle_federation_approval_pending(argparse.Namespace(limit=7, json=False))

    output = " ".join(capsys.readouterr().out.split())
    assert "compatibility alias" in output.lower()
    assert "bos approval pending --limit 7" in output
    approval_pending.assert_called_once()


def test_federation_approval_show_alias_emits_preferred_surface_hint(
    capsys: pytest.CaptureFixture[str],
) -> None:
    federation = importlib.import_module("bin.bos_cli.federation")

    with patch("bin.bos_cli.approval.handle_approval_show") as approval_show:
        federation.handle_federation_approval_show(
            argparse.Namespace(proposal_id="proposal-42", json=False)
        )

    output = " ".join(capsys.readouterr().out.split())
    assert "compatibility alias" in output.lower()
    assert "bos approval show proposal-42" in output
    approval_show.assert_called_once()
