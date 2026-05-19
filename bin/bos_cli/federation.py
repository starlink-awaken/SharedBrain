from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: L0
Summary: "bos federation subcommands: status, connect, disconnect, ping."
Authority: bin/bos_cli/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Federation ≡ Module
# 内涵 ≝ {handle_federation_status, handle_federation_ping, register_federation_parser}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Federation)}
# 功能 ⊢ {Show_Status, Ping_Node, Register_Parser}
# =============================================================================
import asyncio
import json
import os
import sys
from pathlib import Path

import click

from .approval import emit_approval_journey_hints, emit_approval_preflight
from .doctor_presenter import build_continuation_packet, render_doctor_text
from .federation_presenter import render_federation_guide_text

# ---------------------------------------------------------------------------
# Optional rich console (graceful fallback for bare environments)
# ---------------------------------------------------------------------------

try:
    from .ui import (  # type: ignore[import]
        console,
        print_error,
        print_info,
        print_success,
        print_warning,
    )
except ImportError:
    import types

    console = types.SimpleNamespace(print=print, rule=lambda *a, **kw: None)  # type: ignore[assignment]

    def print_error(msg: str) -> None:  # type: ignore[misc]
        click.echo(f"[ERROR] {msg}", err=True)

    def print_info(msg: str) -> None:  # type: ignore[misc]
        click.echo(f"[INFO] {msg}")

    def print_success(msg: str) -> None:  # type: ignore[misc]
        click.echo(f"[OK] {msg}")

    def print_warning(msg: str) -> None:  # type: ignore[misc]
        click.echo(f"[WARN] {msg}")


# ---------------------------------------------------------------------------
# Config helpers
# ---------------------------------------------------------------------------

_BOS_ROOT = Path(os.environ.get("BOS_ROOT", Path(__file__).resolve().parents[2]))
_FEDERATION_CONFIG = _BOS_ROOT / "config" / "federation.yaml"
_IDENTITY_PATH = _BOS_ROOT / "config" / "node_identity.json"


def _load_federation_config(*, emit_warnings: bool = True) -> dict:
    """Load and return the federation.yaml content, or an empty dict on error."""
    try:
        import yaml  # type: ignore[import]

        return yaml.safe_load(_FEDERATION_CONFIG.read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        if emit_warnings:
            print_warning(f"federation.yaml not found at {_FEDERATION_CONFIG}")
        return {}
    except (yaml.YAMLError, ValueError, ImportError) as exc:
        if emit_warnings:
            print_error(f"Failed to parse federation.yaml: {exc}")
        return {}


def _load_local_identity() -> dict | None:
    """Load node_identity.json and return it as a dict (without private key)."""
    try:
        raw = json.loads(_IDENTITY_PATH.read_text(encoding="utf-8"))
        raw.pop("_private_key", None)
        return raw
    except FileNotFoundError:
        return None
    except (json.JSONDecodeError, ValueError) as exc:
        print_warning(f"Could not load node identity: {exc}")
        return None


def _emit_approval_required(result: dict[str, object], *, failure_message: str) -> None:
    details: list[str] = []
    proposal_id = str(result.get("proposal_id", "") or "").strip()
    if proposal_id:
        details.append(f"proposal_id={proposal_id}")
    approval_type = str(result.get("approval_type", "") or "").strip()
    if approval_type:
        details.append(f"approval_type={approval_type}")
    governance_scope = str(result.get("governance_scope", "") or "").strip()
    if governance_scope:
        details.append(f"governance_scope={governance_scope}")
    blast_radius = str(result.get("blast_radius", "") or "").strip()
    if blast_radius:
        details.append(f"blast_radius={blast_radius}")
    suffix = f" ({', '.join(details)})" if details else ""
    print_error(f"{failure_message}{suffix}")

    summary = str(result.get("summary", "") or "").strip()
    if summary:
        console.print(f"Summary: {summary}")
    requested_by = str(result.get("requested_by", "") or "").strip()
    if requested_by:
        console.print(f"Requested by: {requested_by}")
    if approval_type:
        console.print(f"Approval type: {approval_type}")
    if governance_scope:
        console.print(f"Scope: {governance_scope}")
    if blast_radius:
        console.print(f"Blast radius: {blast_radius}")
    required_fields = result.get("required_fields", [])
    if isinstance(required_fields, list) and required_fields:
        console.print(f"Required fields: {', '.join(str(field) for field in required_fields)}")
    emit_approval_preflight(result, actor_label="approval replay")
    emit_approval_journey_hints()


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------


def _federation_guide_payload() -> dict[str, object]:
    return {
        "default_tier": "single-node",
        "choose_when": (
            "Use federation only when the rollout question is topology expansion "
            "rather than local packaging or a runtime-core task flow."
        ),
        "promotion_boundary": (
            "promotion-review is required before trusted-cluster or "
            "wan-federation rollout"
        ),
        "rollback_target": "single-node",
        "proof_artifact": "analysis/wave5_evidence/S11_federation_multinode.log",
        "doctor_command": "bos federation doctor",
        "next_actions": [
            "Run `bos health` to confirm the single-node baseline is healthy.",
            "Run `bos federation doctor` to confirm readiness before any promotion step.",
            "Run `bos pulse --follow --metrics --slo` to confirm the local SLO baseline before promotion.",
            "Open `docs/03-operations/federation-productization-profile.md` before attempting promotion-review.",
        ],
        "health_checks": [
            "bos health",
            "bos pulse --follow --metrics --slo",
            "kubectl get pods -n sharedbrain",
        ],
    }


def handle_federation_guide(args: object) -> None:
    payload = _federation_guide_payload()
    if getattr(args, "json", False):
        click.echo(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    click.echo(render_federation_guide_text(payload))


def _federation_doctor_payload(*, emit_warnings: bool = True) -> dict[str, object]:
    identity = _load_local_identity()
    config = _load_federation_config(emit_warnings=emit_warnings)
    fed = config.get("federation", {}) if isinstance(config, dict) else {}
    peers = fed.get("peers", []) if isinstance(fed, dict) else []
    checks = [
        "Federation guide is available for the safe first hop.",
        "single-node is still the only default rollout tier.",
    ]
    blockers: list[str] = []
    status = "pass"
    continuation = build_continuation_packet(
        branch_id="federation.identity-missing",
        next_suggested_command="bos health",
        fix_hint="Initialize the local node identity and confirm the single-node baseline first.",
    )
    if identity is None:
        status = "fail"
        blockers.append("Missing node identity; federation baseline is not initialized.")
    else:
        checks.append(f"Local node identity loaded: {identity.get('node_id', 'unknown')}")
    enabled = bool(fed.get("enabled", False)) if isinstance(fed, dict) else False
    if enabled:
        checks.append("Federation is enabled in config.")
    else:
        if status == "pass":
            status = "warn"
        blockers.append("Federation is disabled in config.")
        continuation = build_continuation_packet(
            branch_id="federation.disabled",
            next_suggested_command="bos health",
            fix_hint=(
                "Federation remains disabled; stay on the single-node baseline until "
                "promotion ownership is established."
            ),
        )
    checks.append(f"Static peers configured: {len(peers) if isinstance(peers, list) else 0}")
    if identity is not None and enabled:
        if isinstance(peers, list) and len(peers) == 0:
            status = "warn"
            continuation = build_continuation_packet(
                branch_id="federation.zero-peers",
                next_suggested_command="bos federation guide",
                fix_hint=(
                    "No peers are configured; review the promotion path before attempting "
                    "federation growth."
                ),
            )
        else:
            continuation = build_continuation_packet(
                branch_id="federation.peers-configured",
                next_suggested_command="bos federation status",
                fix_hint=(
                    "Inspect configured peers and confirm the topology before any promotion "
                    "or connect action."
                ),
            )
    return {
        "journey": "federation",
        "status": status,
        "ready_checks": checks,
        "blocking_findings": blockers,
        "next_suggested_command": continuation["next_suggested_command"],
        "fix_hint": continuation["fix_hint"],
    }


def handle_federation_doctor(args: object) -> None:
    payload = _federation_doctor_payload(emit_warnings=not getattr(args, "json", False))
    if getattr(args, "json", False):
        click.echo(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    click.echo(render_doctor_text(payload))


def handle_federation_status(args: object) -> None:  # noqa: ARG001
    """Show all known federation nodes and their status."""
    cfg = _load_federation_config()
    fed = cfg.get("federation", {})
    identity = _load_local_identity()

    console.rule("[bold cyan]B-OS Federation Status")

    # --- Local node ---
    if identity:
        print_success(
            f"Local node:  {identity.get('node_id', 'N/A')}  "
            f"({identity.get('display_name', 'unknown')})"
        )
    else:
        print_warning("Local node identity not yet generated — run `bos health` to initialise.")

    enabled = fed.get("enabled", False)
    status_label = "[green]enabled[/green]" if enabled else "[yellow]disabled[/yellow]"
    console.print(f"Federation:  {status_label}")
    console.print(
        f"Heartbeat:   {fed.get('heartbeat_interval_seconds', 30)}s  |  "
        f"Timeout: {fed.get('handshake_timeout_seconds', 5)}s  |  "
        f"Offline threshold: {fed.get('offline_threshold_failures', 3)} failures"
    )

    # --- Peer nodes ---
    peers: list[dict] = fed.get("peers", []) or []
    if not peers:
        print_info("No static peers configured.  Add entries to config/federation.yaml.")
        return

    try:
        from .ui import create_table  # type: ignore[import]

        table = create_table("Peers", ["Node ID", "Host", "Port", "Display Name", "Status"])
        for peer in peers:
            table.add_row(
                peer.get("node_id", "—"),
                peer.get("host", "—"),
                str(peer.get("port", "—")),
                peer.get("display_name", "—"),
                "[yellow]unknown[/yellow]",
            )
        console.print(table)
    except ImportError:
        console.print(f"{'Node ID':<40} {'Host':<20} {'Port':<6} {'Name'}")
        for peer in peers:
            console.print(
                f"{peer.get('node_id', '—'):<40} "
                f"{peer.get('host', '—'):<20} "
                f"{peer.get('port', '—'):<6} "
                f"{peer.get('display_name', '—')}"
            )


def handle_federation_ping(args: object) -> None:
    """Ping a specific node by node_id or host:port."""
    target: str = getattr(args, "target", "")
    if not target:
        print_error("Usage: bos federation ping <host:port | node_id>")
        sys.exit(2)

    # Resolve target — if it looks like host:port use it directly,
    # otherwise look up in federation.yaml peers by node_id.
    host, port = _resolve_target(target)
    if not host:
        print_error(
            f"Cannot resolve target '{target}' — not a host:port and not found in federation.yaml"
        )
        sys.exit(1)

    console.print(f"Pinging [cyan]{host}:{port}[/cyan] …")

    async def _ping() -> bool:
        # Inline minimal identity for the ping payload
        identity = _load_local_identity() or {}
        node_id = identity.get("node_id", "cli-ping")

        import urllib.error
        import urllib.request

        url = f"http://{host}:{port}/synapse/ping"
        payload = json.dumps({"node_id": node_id}).encode()
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            import time

            t0 = time.monotonic()
            with urllib.request.urlopen(req, timeout=5) as resp:
                elapsed_ms = (time.monotonic() - t0) * 1000
                data = json.loads(resp.read().decode())
            print_success(f"Pong from {data.get('node_id', 'unknown')} in {elapsed_ms:.1f} ms")
            return True
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print_error(f"Ping failed: {exc}")
            return False

    asyncio.run(_ping())


def _resolve_target(target: str) -> tuple[str, int]:
    """Return (host, port) from a 'host:port' string or a node_id lookup."""
    if ":" in target:
        parts = target.rsplit(":", 1)
        try:
            return parts[0], int(parts[1])
        except ValueError:
            return "", 0

    # Look up by node_id in federation.yaml
    cfg = _load_federation_config()
    peers: list[dict] = cfg.get("federation", {}).get("peers", []) or []
    for peer in peers:
        if peer.get("node_id") == target:
            return peer.get("host", ""), int(peer.get("port", 0))

    return "", 0


def _save_federation_config(cfg: dict) -> None:
    """Write the updated federation config back to disk."""
    try:
        import yaml  # type: ignore[import]

        _FEDERATION_CONFIG.parent.mkdir(parents=True, exist_ok=True)
        _FEDERATION_CONFIG.write_text(
            yaml.dump(cfg, default_flow_style=False, allow_unicode=True),
            encoding="utf-8",
        )
    except (yaml.YAMLError, ValueError, ImportError) as exc:
        print_error(f"Failed to save federation.yaml: {exc}")
        raise


def handle_federation_connect(args: object) -> None:
    """Add a new peer node: ``bos federation connect <host> <port> [--name NAME]``.

    Steps
    -----
    1. Attempt a handshake ``POST /synapse/ping`` to get the remote node identity.
    2. Add the peer entry to ``config/federation.yaml``.
    3. Print success with the resolved ``node_id``.
    """
    host: str = getattr(args, "host", "")
    port: int = int(getattr(args, "port", 0))
    display_name: str | None = getattr(args, "name", None)

    if not host or not port:
        print_error("Usage: bos federation connect <host> <port> [--name NAME]")
        sys.exit(2)

    console.print(f"Connecting to [cyan]{host}:{port}[/cyan] …")

    # Step 1: handshake
    remote_node_id: str | None = None
    remote_display: str | None = display_name
    try:
        import urllib.request

        identity = _load_local_identity() or {}
        local_node_id = identity.get("node_id", "cli")
        payload = json.dumps({"node_id": local_node_id}).encode()
        req = urllib.request.Request(
            f"http://{host}:{port}/synapse/ping",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
        remote_node_id = data.get("node_id") or data.get("id")
        if not remote_display:
            remote_display = data.get("display_name") or data.get("name") or f"{host}:{port}"
        print_success(f"Handshake successful — remote node_id: {remote_node_id}")
    except (json.JSONDecodeError, ValueError, OSError, ImportError) as exc:
        print_warning(f"Handshake failed ({exc}) — adding peer without confirmed identity.")
        import uuid

        remote_node_id = remote_node_id or f"unknown-{uuid.uuid4().hex[:8]}"
        remote_display = remote_display or f"{host}:{port}"

    # Step 2: persist to config/federation.yaml
    cfg = _load_federation_config()
    fed: dict = cfg.setdefault("federation", {})
    peers: list = fed.setdefault("peers", []) or []

    # De-duplicate by node_id or host+port
    peers = [
        p
        for p in peers
        if p.get("node_id") != remote_node_id
        and not (p.get("host") == host and p.get("port") == port)
    ]
    peers.append(
        {
            "node_id": remote_node_id,
            "host": host,
            "port": port,
            "display_name": remote_display,
        }
    )
    fed["peers"] = peers
    cfg["federation"] = fed

    try:
        _save_federation_config(cfg)
    except OSError:
        sys.exit(1)

    # Step 3: success
    print_success(
        f"Peer added — node_id: [bold]{remote_node_id}[/bold]  ({remote_display}) at {host}:{port}"
    )
    console.print(f"📋 Config saved to [dim]{_FEDERATION_CONFIG}[/dim]")


def handle_federation_disconnect(args: object) -> None:
    """Remove a peer node: ``bos federation disconnect <node-id>``.

    Removes the matching peer entry from ``config/federation.yaml``.
    """
    node_id: str = getattr(args, "node_id", "")
    if not node_id:
        print_error("Usage: bos federation disconnect <node-id>")
        sys.exit(2)

    cfg = _load_federation_config()
    fed: dict = cfg.get("federation", {})
    peers: list = fed.get("peers", []) or []

    updated = [p for p in peers if p.get("node_id") != node_id]
    if len(updated) == len(peers):
        print_warning(f"Node '{node_id}' not found in federation.yaml — nothing removed.")
        sys.exit(1)

    fed["peers"] = updated
    cfg["federation"] = fed
    try:
        _save_federation_config(cfg)
    except OSError:
        sys.exit(1)

    print_success(f"Peer [bold]{node_id}[/bold] removed from federation.")
    console.print(f"📋 Config saved to [dim]{_FEDERATION_CONFIG}[/dim]")


def handle_federation_approval_submit(args: object) -> None:
    """Compatibility alias for `bos approval submit`."""
    from .approval import handle_federation_approval_submit_alias

    handle_federation_approval_submit_alias(args)


def handle_federation_approval_pending(args: object) -> None:
    """Compatibility alias for `bos approval pending`."""
    from .approval import handle_federation_approval_pending_alias

    handle_federation_approval_pending_alias(args)


def handle_federation_approval_show(args: object) -> None:
    """Compatibility alias for `bos approval show`."""
    from .approval import handle_federation_approval_show_alias

    handle_federation_approval_show_alias(args)


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_federation_parser(subparsers: object) -> None:
    """Register the 'federation' subcommand group."""
    fed_parser = subparsers.add_parser(  # type: ignore[union-attr]
        "federation",
        help="Manage B-OS node federation (status, ping, connect)",
    )
    fed_subparsers = fed_parser.add_subparsers(dest="federation_cmd", required=True)

    # status
    fed_subparsers.add_parser("status", help="Show local identity and all known peer nodes")

    guide_parser = fed_subparsers.add_parser(
        "guide",
        help="Explain the safe federation entry path before any promotion",
    )
    guide_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Print the guide payload as JSON",
    )

    doctor_parser = fed_subparsers.add_parser(
        "doctor",
        help="Check federation readiness and suggest the next safe command",
    )
    doctor_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Print the doctor payload as JSON",
    )

    # ping
    ping_parser = fed_subparsers.add_parser(
        "ping", help="Ping a remote node by host:port or node_id"
    )
    ping_parser.add_argument(
        "target",
        help="Remote node address as host:port or UUIDv4 node_id (resolved from federation.yaml)",
    )

    # connect
    connect_parser = fed_subparsers.add_parser(
        "connect", help="Add a new peer node to the federation"
    )
    connect_parser.add_argument("host", help="Remote node host (e.g. 192.168.1.10)")
    connect_parser.add_argument("port", type=int, help="Remote node port (e.g. 8080)")
    connect_parser.add_argument(
        "--name", dest="name", default=None, help="Optional display name for the peer"
    )

    # disconnect
    disconnect_parser = fed_subparsers.add_parser(
        "disconnect", help="Remove a peer node from the federation"
    )
    disconnect_parser.add_argument("node_id", help="node_id of the peer to remove")

    approval_submit_parser = fed_subparsers.add_parser(
        "approval-submit",
        help="Compatibility alias for `bos approval submit`",
    )
    approval_submit_parser.add_argument("proposal_id", help="Pending proposal identifier")
    approval_submit_parser.add_argument(
        "--approver",
        required=True,
        help="Approver identity recorded in the decision receipt",
    )
    approval_submit_parser.add_argument(
        "--reason",
        required=True,
        help="Reason recorded in the decision receipt",
    )
    approval_submit_parser.add_argument(
        "--decision",
        choices=["approve", "deny"],
        default="approve",
        help="Decision to submit (default: approve)",
    )
    approval_submit_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Print the raw approval response as JSON",
    )

    approval_pending_parser = fed_subparsers.add_parser(
        "approval-pending",
        help="Compatibility alias for `bos approval pending`",
    )
    approval_pending_parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of pending proposals to display",
    )
    approval_pending_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Print the raw pending approval payload as JSON",
    )

    approval_show_parser = fed_subparsers.add_parser(
        "approval-show",
        help="Compatibility alias for `bos approval show`",
    )
    approval_show_parser.add_argument("proposal_id", help="Pending proposal identifier")
    approval_show_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Print the raw approval proposal payload as JSON",
    )
