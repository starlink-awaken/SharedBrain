from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: L0
Summary: Neutral approval CLI surface and shared approval messaging helpers.
Authority: bin/AGENTS.md
---
"""

import json
import sys

import click

from .api_client import (
    DaemonConnectionError,
    get_pending_approval,
    list_pending_approvals,
    submit_approval,
)
from .approval_presenter import render_approval_guide_text
from .doctor_presenter import build_continuation_packet, render_doctor_text

try:
    from .ui import console, print_error, print_info, print_success  # type: ignore[import]
except ImportError:
    import types

    console = types.SimpleNamespace(print=print)  # type: ignore[assignment]

    def print_error(msg: str) -> None:  # type: ignore[misc]
        click.echo(f"[ERROR] {msg}", err=True)

    def print_info(msg: str) -> None:  # type: ignore[misc]
        click.echo(f"[INFO] {msg}")

    def print_success(msg: str) -> None:  # type: ignore[misc]
        click.echo(f"[OK] {msg}")


APPROVAL_SHOW_COMMAND = "bos approval show <proposal_id>"
APPROVAL_SUBMIT_COMMAND = "bos approval submit <proposal_id> --approver <name> --reason <text>"
APPROVAL_GUIDE_COMMAND = "bos approval guide"
APPROVAL_DOCTOR_COMMAND = "bos approval doctor"
LEGACY_APPROVAL_SHOW_COMMAND = "bos federation approval-show <proposal_id>"
LEGACY_APPROVAL_SUBMIT_COMMAND = (
    "bos federation approval-submit <proposal_id> --approver <name> --reason <text>"
)

_SCOPE_CATEGORY_SUMMARIES = {
    "local": "current workspace/runtime",
    "node": "single node/runtime",
    "family": "governed family operations",
    "cluster": "federated cluster-wide operations",
}


def _resolve_scope_category(metadata: dict[str, object]) -> str:
    for key in ("blast_radius", "governance_scope"):
        raw = str(metadata.get(key, "") or "").strip().lower()
        if raw in _SCOPE_CATEGORY_SUMMARIES:
            return raw
    return ""


def emit_approval_preflight(metadata: dict[str, object], *, actor_label: str) -> None:
    scope_category = _resolve_scope_category(metadata)
    if not scope_category:
        return

    print_info(f"Approval preflight ({actor_label}): informational only — continuing")
    console.print(
        f"Scope category: {scope_category} — {_SCOPE_CATEGORY_SUMMARIES[scope_category]}"
    )
    console.print(
        "Scope ladder: "
        "local=current workspace/runtime | "
        "node=single node/runtime | "
        "family=governed family operations | "
        "cluster=federated cluster-wide operations"
    )

    blast_radius = str(metadata.get("blast_radius", "") or "").strip()
    governance_scope = str(metadata.get("governance_scope", "") or "").strip()
    if blast_radius:
        console.print(f"Reported blast radius: {blast_radius}")
    if governance_scope and governance_scope != blast_radius:
        console.print(f"Reported governance scope: {governance_scope}")


def emit_approval_journey_hints() -> None:
    print_info(f"Learn the journey with `{APPROVAL_GUIDE_COMMAND}`")
    print_info(f"Check readiness with `{APPROVAL_DOCTOR_COMMAND}`")
    print_info(
        f"Inspect with `{APPROVAL_SHOW_COMMAND}` (compat: `{LEGACY_APPROVAL_SHOW_COMMAND}`)"
    )
    print_info(
        "Approve with "
        f"`{APPROVAL_SUBMIT_COMMAND}` (compat: `{LEGACY_APPROVAL_SUBMIT_COMMAND}`)"
    )


def _emit_approval_required_details(
    metadata: dict[str, object], *, failure_message: str
) -> None:
    details: list[str] = []
    proposal_id = str(metadata.get("proposal_id", "") or "").strip()
    if proposal_id:
        details.append(f"proposal_id={proposal_id}")
    approval_type = str(metadata.get("approval_type", "") or "").strip()
    if approval_type:
        details.append(f"approval_type={approval_type}")
    governance_scope = str(metadata.get("governance_scope", "") or "").strip()
    if governance_scope:
        details.append(f"governance_scope={governance_scope}")
    blast_radius = str(metadata.get("blast_radius", "") or "").strip()
    if blast_radius:
        details.append(f"blast_radius={blast_radius}")
    suffix = f" ({', '.join(details)})" if details else ""
    print_error(f"{failure_message}{suffix}")

    summary = str(metadata.get("summary", "") or "").strip()
    if summary:
        console.print(f"Summary: {summary}")
    requested_by = str(metadata.get("requested_by", "") or "").strip()
    if requested_by:
        console.print(f"Requested by: {requested_by}")
    if approval_type:
        console.print(f"Approval type: {approval_type}")
    if governance_scope:
        console.print(f"Scope: {governance_scope}")
    if blast_radius:
        console.print(f"Blast radius: {blast_radius}")
    required_fields = metadata.get("required_fields", [])
    if isinstance(required_fields, list) and required_fields:
        console.print(f"Required fields: {', '.join(str(field) for field in required_fields)}")


def _emit_approval_compat_alias_hint(
    *,
    legacy_command: str,
    preferred_command: str,
    is_json: bool,
) -> None:
    if is_json:
        return
    print_info(
        f"`{legacy_command}` is a compatibility alias; prefer `{preferred_command}`."
    )


def _preferred_pending_command(args: object) -> str:
    limit = int(getattr(args, "limit", 20))
    return f"bos approval pending --limit {limit}"


def _preferred_show_command(args: object) -> str:
    proposal_id = str(getattr(args, "proposal_id", "") or "").strip()
    if proposal_id:
        return f"bos approval show {proposal_id}"
    return APPROVAL_SHOW_COMMAND


def _preferred_submit_command(args: object) -> str:
    proposal_id = str(getattr(args, "proposal_id", "") or "").strip()
    approver = str(getattr(args, "approver", "") or "").strip()
    reason = str(getattr(args, "reason", "") or "").strip()
    decision = str(getattr(args, "decision", "approve") or "approve").strip()

    parts = ["bos approval submit"]
    parts.append(proposal_id or "<proposal_id>")
    parts.append(f"--approver {approver or '<name>'}")
    parts.append(f"--reason {reason or '<text>'}")
    if decision != "approve":
        parts.append(f"--decision {decision}")
    return " ".join(parts)


def handle_federation_approval_pending_alias(args: object) -> None:
    _emit_approval_compat_alias_hint(
        legacy_command="bos federation approval-pending",
        preferred_command=_preferred_pending_command(args),
        is_json=bool(getattr(args, "json", False)),
    )
    handle_approval_pending(args)


def handle_federation_approval_show_alias(args: object) -> None:
    _emit_approval_compat_alias_hint(
        legacy_command="bos federation approval-show",
        preferred_command=_preferred_show_command(args),
        is_json=bool(getattr(args, "json", False)),
    )
    handle_approval_show(args)


def handle_federation_approval_submit_alias(args: object) -> None:
    _emit_approval_compat_alias_hint(
        legacy_command="bos federation approval-submit",
        preferred_command=_preferred_submit_command(args),
        is_json=bool(getattr(args, "json", False)),
    )
    handle_approval_submit(args)


def handle_approval_guide(args: object) -> None:
    payload = {
        "choose_when": (
            "Use this path whenever a workflow says `approval required` or you need "
            "to review governance scope before deciding."
        ),
        "primary_command": APPROVAL_SHOW_COMMAND,
        "doctor_command": APPROVAL_DOCTOR_COMMAND,
        "compat_command": LEGACY_APPROVAL_SHOW_COMMAND,
        "next_actions": [
            "Run `bos approval doctor` when you need a quick readiness and next-step summary.",
            "Run `bos approval pending --limit 10` to find the active proposal.",
            "Run `bos approval show <proposal_id>` to inspect scope, blast radius, and required fields.",
            "Run `bos approval submit <proposal_id> --approver <name> --reason <text>` only after the scope ladder is acceptable.",
        ],
    }
    if getattr(args, "json", False):
        click.echo(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    click.echo(render_approval_guide_text(payload))


def handle_approval_doctor(args: object) -> None:
    proposal_id = str(getattr(args, "proposal_id", "") or "").strip()
    blockers: list[str] = []
    checks = ["Approval guide is available."]
    status = "pass"
    continuation = build_continuation_packet(
        branch_id="approval.queue-default",
        next_suggested_command="bos approval pending --limit 10",
        fix_hint="Run the next command before approving or replaying any governed action.",
    )
    try:
        if proposal_id:
            result = get_pending_approval(proposal_id)
        else:
            result = list_pending_approvals(limit=10)
    except DaemonConnectionError:
        status = "fail"
        blockers.append("Daemon unreachable; approval queue cannot be inspected.")
        payload = {
            "journey": "approval",
            "status": status,
            "ready_checks": checks,
            "blocking_findings": blockers,
            "next_suggested_command": "bos daemon start",
            "fix_hint": "Start the daemon, then re-run `bos approval doctor`.",
        }
        if getattr(args, "json", False):
            click.echo(json.dumps(payload, indent=2, ensure_ascii=False))
            return
        click.echo(render_doctor_text(payload))
        return

    if proposal_id:
        proposal = result.get("proposal", {}) if isinstance(result, dict) else {}
        if result.get("status") != "success" or not isinstance(proposal, dict):
            status = "fail"
            blockers.append(f"Target proposal '{proposal_id}' could not be loaded.")
            continuation = build_continuation_packet(
                branch_id="approval.lookup-failure",
                next_suggested_command="bos approval pending --limit 10",
                fix_hint=(
                    "The requested proposal could not be loaded; re-list the queue and choose "
                    "a valid proposal id."
                ),
            )
        else:
            checks.append(f"Target proposal selected: {proposal_id}")
            approval_type = str(proposal.get("approval_type", "") or "").strip()
            governance_scope = str(proposal.get("governance_scope", "") or "").strip()
            required_fields = proposal.get("required_fields", [])
            if approval_type:
                checks.append(f"Approval type: {approval_type}")
            if governance_scope:
                checks.append(f"Scope: {governance_scope}")
            if isinstance(required_fields, list) and required_fields:
                checks.append("Required fields: " + ", ".join(str(field) for field in required_fields))
            continuation = build_continuation_packet(
                branch_id="approval.proposal-found",
                next_suggested_command=f"bos approval show {proposal_id}",
                fix_hint="Inspect the proposal before submitting any decision.",
            )
    else:
        approvals = result.get("approvals", []) if isinstance(result, dict) else []
        if not approvals:
            status = "warn"
            blockers.append("No pending approval proposals found.")
            continuation = build_continuation_packet(
                branch_id="approval.empty-queue",
                next_suggested_command="bos approval pending --limit 10",
                fix_hint="No proposal is ready; re-run pending before attempting show or submit.",
            )
        else:
            checks.append(f"Pending proposals available: {len(approvals)}")
    payload = {
        "journey": "approval",
        "status": status,
        "ready_checks": checks,
        "blocking_findings": blockers,
        "next_suggested_command": continuation["next_suggested_command"],
        "fix_hint": continuation["fix_hint"],
    }
    if getattr(args, "json", False):
        click.echo(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    click.echo(render_doctor_text(payload))


def _print_approval_summary(
    approval: dict[str, object],
    *,
    default_proposal_id: str | None = None,
) -> None:
    console.print(f"Proposal ID: {approval.get('proposal_id', default_proposal_id or 'unknown')}")
    console.print(f"Summary: {approval.get('summary', 'n/a')}")
    if approval.get("work_id"):
        console.print(f"Work ID: {approval['work_id']}")
    if approval.get("created_at"):
        console.print(f"Created at: {approval['created_at']}")
    if approval.get("uri"):
        console.print(f"URI: {approval['uri']}")
    if approval.get("requested_by"):
        console.print(f"Requested by: {approval['requested_by']}")
    if approval.get("approval_type"):
        console.print(f"Approval type: {approval['approval_type']}")
    if approval.get("governance_scope"):
        console.print(f"Scope: {approval['governance_scope']}")
    if approval.get("blast_radius"):
        console.print(f"Blast radius: {approval['blast_radius']}")
    required_fields = approval.get("required_fields", [])
    if isinstance(required_fields, list) and required_fields:
        console.print(f"Required fields: {', '.join(str(field) for field in required_fields)}")
    ownership = approval.get("ownership", {})
    if isinstance(ownership, dict):
        if ownership.get("truth_owner"):
            console.print(f"Truth owner: {ownership['truth_owner']}")
        if ownership.get("runtime_owner"):
            console.print(f"Runtime owner: {ownership['runtime_owner']}")
        if ownership.get("ingress_surface"):
            console.print(f"Ingress surface: {ownership['ingress_surface']}")
        if ownership.get("truth_owner") and not approval.get("work_id"):
            console.print(f"Decision owner: {ownership['truth_owner']}")


def handle_approval_pending(args: object) -> None:
    limit = int(getattr(args, "limit", 20))
    try:
        result = list_pending_approvals(limit=limit)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)

    if getattr(args, "json", False):
        click.echo(json.dumps(result, indent=2, ensure_ascii=False))
        return

    approvals = result.get("approvals", [])
    if result.get("status") != "success":
        print_error(f"Approval list failed: {result.get('message', 'Unknown error')}")
        sys.exit(1)
    if not approvals:
        print_info("No pending approvals.")
        return

    for approval in approvals:
        _print_approval_summary(approval)
        console.print("")


def handle_approval_show(args: object) -> None:
    proposal_id: str = getattr(args, "proposal_id", "")
    if not proposal_id:
        print_error("Usage: bos approval show <proposal_id>")
        sys.exit(2)

    try:
        result = get_pending_approval(proposal_id)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)

    if getattr(args, "json", False):
        click.echo(json.dumps(result, indent=2, ensure_ascii=False))
        return

    if result.get("status") != "success":
        print_error(f"Approval lookup failed: {result.get('message', 'Unknown error')}")
        sys.exit(1)

    proposal = result.get("proposal", {})
    if not isinstance(proposal, dict):
        print_error("Approval lookup failed: Invalid proposal payload")
        sys.exit(1)
    _print_approval_summary(proposal, default_proposal_id=proposal_id)


def handle_approval_submit(args: object) -> None:
    proposal_id: str = getattr(args, "proposal_id", "")
    approver: str = getattr(args, "approver", "")
    reason: str = getattr(args, "reason", "")
    decision: str = getattr(args, "decision", "approve")

    if not proposal_id or not approver or not reason:
        print_error("Usage: bos approval submit <proposal_id> --approver <name> --reason <text>")
        sys.exit(2)

    try:
        pending_result = get_pending_approval(proposal_id)
    except DaemonConnectionError:
        pending_result = {}

    proposal = pending_result.get("proposal", {}) if isinstance(pending_result, dict) else {}
    if pending_result.get("status") == "success" and isinstance(proposal, dict):
        emit_approval_preflight(proposal, actor_label="approval submit")

    try:
        result = submit_approval(
            proposal_id,
            approver=approver,
            reason=reason,
            decision=decision,
        )
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)

    if getattr(args, "json", False):
        click.echo(json.dumps(result, indent=2, ensure_ascii=False))
        return

    status = result.get("status", "unknown")
    if status == "approval_required":
        _emit_approval_required_details(
            result,
            failure_message="Approval replay still requires additional approval",
        )
        emit_approval_preflight(result, actor_label="approval replay")
        emit_approval_journey_hints()
        sys.exit(1)
    if status in {"approved", "denied"}:
        print_success(f"Proposal {result.get('proposal_id', proposal_id)} {status}")
        if "decision_id" in result:
            console.print(f"Decision ID: {result['decision_id']}")
        if status == "denied":
            if result.get("approver"):
                console.print(f"Denied by: {result['approver']}")
            if result.get("reason"):
                console.print(f"Reason: {result['reason']}")
        if isinstance(result.get("result"), dict):
            console.print(json.dumps(result["result"], indent=2, ensure_ascii=False))
        return

    print_error(f"Approval submission failed: {result.get('message', 'Unknown error')}")
    sys.exit(1)


def register_approval_parser(subparsers: object) -> None:
    """Register the neutral `bos approval` surface."""
    approval_parser = subparsers.add_parser(  # type: ignore[union-attr]
        "approval",
        help="Neutral approval journey surface (preferred over federation approval-*)",
    )
    approval_subparsers = approval_parser.add_subparsers(dest="approval_cmd", required=True)

    pending_parser = approval_subparsers.add_parser(
        "pending",
        help="List pending approval proposals",
    )
    pending_parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of pending proposals to display",
    )
    pending_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Print the raw pending approval payload as JSON",
    )

    guide_parser = approval_subparsers.add_parser(
        "guide",
        help="Explain the preferred approval journey before reviewing a proposal",
    )
    guide_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Print the guide payload as JSON",
    )

    doctor_parser = approval_subparsers.add_parser(
        "doctor",
        help="Check approval readiness and suggest the next review command",
    )
    doctor_parser.add_argument(
        "--proposal-id",
        default=None,
        help="Optional proposal identifier to bias the next suggested command",
    )
    doctor_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Print the doctor payload as JSON",
    )

    show_parser = approval_subparsers.add_parser(
        "show",
        help="Show one pending approval proposal",
    )
    show_parser.add_argument("proposal_id", help="Pending proposal identifier")
    show_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Print the raw approval proposal payload as JSON",
    )

    submit_parser = approval_subparsers.add_parser(
        "submit",
        help="Submit an approval decision for a pending approval proposal",
    )
    submit_parser.add_argument("proposal_id", help="Pending proposal identifier")
    submit_parser.add_argument(
        "--approver",
        required=True,
        help="Approver identity recorded in the decision receipt",
    )
    submit_parser.add_argument(
        "--reason",
        required=True,
        help="Reason recorded in the decision receipt",
    )
    submit_parser.add_argument(
        "--decision",
        choices=["approve", "deny"],
        default="approve",
        help="Decision to submit (default: approve)",
    )
    submit_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Print the raw approval response as JSON",
    )
