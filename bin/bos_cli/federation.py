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

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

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
        print(f"[ERROR] {msg}", file=sys.stderr)

    def print_info(msg: str) -> None:  # type: ignore[misc]
        print(f"[INFO] {msg}")

    def print_success(msg: str) -> None:  # type: ignore[misc]
        print(f"[OK] {msg}")

    def print_warning(msg: str) -> None:  # type: ignore[misc]
        print(f"[WARN] {msg}")


# ---------------------------------------------------------------------------
# Config helpers
# ---------------------------------------------------------------------------

_BOS_ROOT = Path(os.environ.get("BOS_ROOT", Path(__file__).resolve().parents[2]))
_FEDERATION_CONFIG = _BOS_ROOT / "config" / "federation.yaml"
_IDENTITY_PATH = _BOS_ROOT / "config" / "node_identity.json"


def _load_federation_config() -> dict:
    """Load and return the federation.yaml content, or an empty dict on error."""
    try:
        import yaml  # type: ignore[import]

        return yaml.safe_load(_FEDERATION_CONFIG.read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        print_warning(f"federation.yaml not found at {_FEDERATION_CONFIG}")
        return {}
    except Exception as exc:  # noqa: BLE001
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
    except Exception as exc:  # noqa: BLE001
        print_warning(f"Could not load node identity: {exc}")
        return None


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------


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
        print_error(f"Cannot resolve target '{target}' — not a host:port and not found in federation.yaml")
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
        except Exception as exc:  # noqa: BLE001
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

    # ping
    ping_parser = fed_subparsers.add_parser("ping", help="Ping a remote node by host:port or node_id")
    ping_parser.add_argument(
        "target",
        help="Remote node address as host:port or UUIDv4 node_id (resolved from federation.yaml)",
    )
