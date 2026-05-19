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

import importlib
import json
from unittest.mock import patch

from bin.bos_cli.main import build_parser, main


def test_build_parser_supports_top_level_approval_alias() -> None:
    parser, _ = build_parser()

    args = parser.parse_args(["approval", "show", "proposal-1"])

    assert args.command == "approval"
    assert args.approval_cmd == "show"
    assert args.proposal_id == "proposal-1"


def test_build_parser_supports_top_level_approval_guide() -> None:
    parser, _ = build_parser()

    args = parser.parse_args(["approval", "guide"])

    assert args.command == "approval"
    assert args.approval_cmd == "guide"


def test_build_parser_supports_top_level_approval_doctor() -> None:
    parser, _ = build_parser()

    args = parser.parse_args(["approval", "doctor"])

    assert args.command == "approval"
    assert args.approval_cmd == "doctor"


def test_emit_approval_journey_hints_mentions_guide(capsys) -> None:
    approval = importlib.import_module("bin.bos_cli.approval")

    approval.emit_approval_journey_hints()

    output = capsys.readouterr().out
    assert "bos approval guide" in output
    assert "bos approval doctor" in output


def test_main_routes_top_level_approval_guide(capsys) -> None:
    with patch("sys.argv", ["bos_cli", "approval", "guide"]):
        main()

    output = capsys.readouterr().out
    assert "Approval Guide" in output
    assert "approval required" in output
    assert "bos approval doctor" in output


def test_approval_doctor_warns_when_no_pending_proposals(capsys) -> None:
    approval = importlib.import_module("bin.bos_cli.approval")
    doctor = getattr(approval, "handle_approval_doctor", None)
    if doctor is None:
        raise AssertionError("handle_approval_doctor is not implemented")

    with patch.object(approval, "list_pending_approvals", return_value={"status": "success", "approvals": []}):
        doctor(importlib.import_module("argparse").Namespace(json=False, proposal_id=None))

    output = capsys.readouterr().out
    assert "Journey: approval" in output
    assert "Status: warn" in output
    assert "No pending approval proposals found." in output
    assert "bos approval pending --limit 10" in output


def test_main_routes_top_level_approval_doctor(capsys) -> None:
    with patch(
        "bin.bos_cli.approval.list_pending_approvals",
        return_value={"status": "success", "approvals": []},
    ):
        with patch("sys.argv", ["bos_cli", "approval", "doctor"]):
            main()

    output = capsys.readouterr().out
    assert "Journey: approval" in output
    assert "Next suggested command: bos approval pending --limit 10" in output


def test_main_routes_top_level_approval_pending_via_approval_module() -> None:
    with patch("bin.bos_cli.approval.handle_approval_pending") as approval_pending, patch(
        "bin.bos_cli.federation.handle_federation_approval_pending"
    ) as federation_pending:
        with patch("sys.argv", ["bos_cli", "approval", "pending"]):
            main()

    approval_pending.assert_called_once()
    federation_pending.assert_not_called()


def test_main_routes_top_level_approval_show_via_approval_module() -> None:
    with patch("bin.bos_cli.approval.handle_approval_show") as approval_show, patch(
        "bin.bos_cli.federation.handle_federation_approval_show"
    ) as federation_show:
        with patch("sys.argv", ["bos_cli", "approval", "show", "proposal-1"]):
            main()

    approval_show.assert_called_once()
    federation_show.assert_not_called()


def test_main_routes_top_level_approval_submit_via_approval_module() -> None:
    with patch("bin.bos_cli.approval.handle_approval_submit") as approval_submit, patch(
        "bin.bos_cli.federation.handle_federation_approval_submit"
    ) as federation_submit:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "approval",
                "submit",
                "proposal-1",
                "--approver",
                "operator",
                "--reason",
                "validated",
            ],
        ):
            main()

    approval_submit.assert_called_once()
    federation_submit.assert_not_called()


def test_approval_doctor_with_proposal_id_surfaces_target_details(capsys) -> None:
    approval = importlib.import_module("bin.bos_cli.approval")
    doctor = getattr(approval, "handle_approval_doctor", None)
    if doctor is None:
        raise AssertionError("handle_approval_doctor is not implemented")

    with patch.object(
        approval,
        "get_pending_approval",
        return_value={
            "status": "success",
            "proposal": {
                "proposal_id": "proposal-1",
                "approval_type": "governance",
                "governance_scope": "cluster",
                "required_fields": ["proof_bundle", "rollback_plan"],
            },
        },
    ):
        doctor(importlib.import_module("argparse").Namespace(json=False, proposal_id="proposal-1"))

    output = capsys.readouterr().out
    assert "Journey: approval" in output
    assert "Status: pass" in output
    assert "Approval type: governance" in output
    assert "Scope: cluster" in output
    assert "Required fields: proof_bundle, rollback_plan" in output
    assert "Next suggested command: bos approval show proposal-1" in output


def test_approval_doctor_fails_when_target_lookup_fails(capsys) -> None:
    approval = importlib.import_module("bin.bos_cli.approval")
    doctor = getattr(approval, "handle_approval_doctor", None)
    if doctor is None:
        raise AssertionError("handle_approval_doctor is not implemented")

    with patch.object(
        approval,
        "get_pending_approval",
        return_value={"status": "error", "message": "not found"},
    ):
        doctor(importlib.import_module("argparse").Namespace(json=False, proposal_id="proposal-404"))

    output = capsys.readouterr().out
    assert "Status: fail" in output
    assert "Target proposal 'proposal-404' could not be loaded." in output
    assert "Next suggested command: bos approval pending --limit 10" in output


def test_approval_doctor_json_keeps_public_keys(capsys) -> None:
    approval = importlib.import_module("bin.bos_cli.approval")

    with patch.object(approval, "list_pending_approvals", return_value={"status": "success", "approvals": []}):
        approval.handle_approval_doctor(
            importlib.import_module("argparse").Namespace(json=True, proposal_id=None)
        )

    payload = json.loads(capsys.readouterr().out)
    assert set(payload) == {
        "journey",
        "status",
        "ready_checks",
        "blocking_findings",
        "next_suggested_command",
        "fix_hint",
    }


def test_approval_submit_routes_and_prints_informational_preflight(capsys) -> None:
    with patch(
        "bin.bos_cli.approval.get_pending_approval",
        return_value={
            "status": "success",
            "proposal": {
                "proposal_id": "proposal-1",
                "summary": "Cluster-wide approval replay",
                "approval_type": "governance",
                "blast_radius": "cluster",
                "governance_scope": "cluster",
            },
        },
    ) as get_pending_mock, patch(
        "bin.bos_cli.approval.submit_approval",
        return_value={
            "status": "approved",
            "proposal_id": "proposal-1",
            "decision_id": "decision-1",
            "result": {"applied": True},
        },
    ) as submit_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "approval",
                "submit",
                "proposal-1",
                "--approver",
                "operator",
                "--reason",
                "validated",
            ],
        ):
            main()

    get_pending_mock.assert_called_once_with("proposal-1")
    submit_mock.assert_called_once_with(
        "proposal-1",
        approver="operator",
        reason="validated",
        decision="approve",
    )
    output = capsys.readouterr().out
    assert "Approval preflight" in output
    assert "informational only" in output
    assert "Scope category: cluster" in output
    assert "local=current workspace/runtime" in output
    assert "node=single node/runtime" in output
    assert "family=governed family operations" in output
    assert "cluster=federated cluster-wide operations" in output
    assert "Proposal proposal-1 approved" in output
    assert "Decision ID: decision-1" in output


def test_federation_approval_submit_alias_delegates_to_approval_handler() -> None:
    federation = importlib.import_module("bin.bos_cli.federation")

    with patch("bin.bos_cli.approval.handle_approval_submit") as approval_submit:
        federation.handle_federation_approval_submit(
            importlib.import_module("argparse").Namespace(
                proposal_id="proposal-1",
                approver="operator",
                reason="validated",
                decision="approve",
                json=False,
            )
        )

    approval_submit.assert_called_once()


def test_approval_pending_json_matches_federation_alias(capsys) -> None:
    approval = importlib.import_module("bin.bos_cli.approval")
    federation = importlib.import_module("bin.bos_cli.federation")

    with patch.object(
        approval,
        "list_pending_approvals",
        return_value={"status": "success", "approvals": [{"proposal_id": "proposal-1"}]},
    ):
        approval.handle_approval_pending(
            importlib.import_module("argparse").Namespace(limit=5, json=True)
        )
        top_level = json.loads(capsys.readouterr().out)

        federation.handle_federation_approval_pending(
            importlib.import_module("argparse").Namespace(limit=5, json=True)
        )
        alias = json.loads(capsys.readouterr().out)

    assert top_level == alias


def test_approval_show_json_matches_federation_alias(capsys) -> None:
    approval = importlib.import_module("bin.bos_cli.approval")
    federation = importlib.import_module("bin.bos_cli.federation")

    with patch.object(
        approval,
        "get_pending_approval",
        return_value={"status": "success", "proposal": {"proposal_id": "proposal-1"}},
    ):
        approval.handle_approval_show(
            importlib.import_module("argparse").Namespace(proposal_id="proposal-1", json=True)
        )
        top_level = json.loads(capsys.readouterr().out)

        federation.handle_federation_approval_show(
            importlib.import_module("argparse").Namespace(proposal_id="proposal-1", json=True)
        )
        alias = json.loads(capsys.readouterr().out)

    assert top_level == alias


def test_approval_submit_json_matches_federation_alias(capsys) -> None:
    approval = importlib.import_module("bin.bos_cli.approval")
    federation = importlib.import_module("bin.bos_cli.federation")

    with patch.object(
        approval,
        "get_pending_approval",
        return_value={"status": "success", "proposal": {"proposal_id": "proposal-1"}},
    ), patch.object(
        approval,
        "submit_approval",
        return_value={"status": "approved", "proposal_id": "proposal-1"},
    ):
        args = importlib.import_module("argparse").Namespace(
            proposal_id="proposal-1",
            approver="operator",
            reason="validated",
            decision="approve",
            json=True,
        )
        approval.handle_approval_submit(args)
        top_level = json.loads(capsys.readouterr().out)

        federation.handle_federation_approval_submit(args)
        alias = json.loads(capsys.readouterr().out)

    assert top_level == alias
