from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos monitoring — CLI surface for Monitoring system (topology) management."
Tags:
  - cli
  - monitoring
  - topology
  - metrics
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Monitoring ≡ Monitor
# 内涵 ≝ {Monitoring}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Monitoring)}
# 功能 ⊢ {Init_Monitoring, Execute_Monitoring, Validate_Monitoring}
# =============================================================================



# =============================================================================
# B-OS Monitoring CLI Surface
#
# Exposes Monitoring system management via CLI:
# - Topology graph management (snapshot/pulse/register/add_edge/remove)
#
# All operations require daemon authentication and use bos_call().
# =============================================================================
import argparse
import json
import sys

from .api_client import DaemonConnectionError, bos_call

# ---------------------------------------------------------------------------
# Optional rich console (graceful fallback)
# ---------------------------------------------------------------------------
console: object

try:
    from .ui import console as rich_console
    from .ui import print_error, print_info, print_success

    console = rich_console
    _RICH = True
except ImportError:
    import types

    console = types.SimpleNamespace(print=print, rule=lambda *a, **kw: None)
    _RICH = False

    def print_error(msg: str) -> None:
        print(f"[ERROR] {msg}", file=sys.stderr)

    def print_info(msg: str) -> None:
        print(f"[INFO] {msg}")

    def print_success(msg: str) -> None:
        print(f"[SUCCESS] {msg}")


# ---------------------------------------------------------------------------
# Command handlers - Topology
# ---------------------------------------------------------------------------


def handle_monitoring_topology_snapshot(args: argparse.Namespace) -> None:
    """Get topology graph snapshot.

    获取拓扑图的当前快照。
    """
    try:
        result = bos_call("bos://monitoring/topology/snapshot", {})

        if result.get("status") == "success":
            data = result.get("data", {})

            if getattr(args, "json", False):
                print(json.dumps(data, indent=2, ensure_ascii=False))
                return

            if _RICH:
                console.rule("[bold cyan]Topology Snapshot")
                nodes = data.get("nodes", [])
                edges = data.get("edges", [])

                console.print(f"📊 [bold]Nodes:[/] {len(nodes)}")
                console.print(f"🔗 [bold]Edges:[/] {len(edges)}")

                if nodes:
                    console.print("\n[bold cyan]Nodes:[/]")
                    for node in nodes[:20]:  # Limit display
                        console.print(f"  • {node.get('id', '?')}: {node.get('type', 'unknown')}")

                if edges:
                    console.print("\n[bold cyan]Edges:[/]")
                    for edge in edges[:20]:
                        console.print(f"  • {edge.get('from', '?')} → {edge.get('to', '?')}")
            else:
                print("\n=== Topology Snapshot ===")
                print(f"Nodes: {data.get('nodes', 0)}")
                print(f"Edges: {data.get('edges', 0)}")
        else:
            print_error(
                f"Failed to get topology snapshot: {result.get('message', 'Unknown error')}"
            )
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_monitoring_topology_pulse(args: argparse.Namespace) -> None:
    """Get topology pulse status.

    获取拓扑脉动状态（活跃节点检测）。
    """
    try:
        result = bos_call("bos://monitoring/topology/pulse", {})

        if result.get("status") == "success":
            data = result.get("data", {})

            if getattr(args, "json", False):
                print(json.dumps(data, indent=2, ensure_ascii=False))
                return

            if _RICH:
                console.rule("[bold cyan]Topology Pulse")
                active_nodes = data.get("active_nodes", [])
                inactive_nodes = data.get("inactive_nodes", [])

                console.print(f"💚 [bold]Active Nodes:[/] {len(active_nodes)}")
                console.print(f"💔 [bold]Inactive Nodes:[/] {len(inactive_nodes)}")

                if active_nodes:
                    console.print("\n[bold green]Active:[/]")
                    for node in active_nodes[:10]:
                        console.print(f"  • {node.get('id', '?')}: {node.get('last_seen', '?')}")
            else:
                print("\n=== Topology Pulse ===")
                print(f"Active nodes: {data.get('active_nodes', 0)}")
                print(f"Inactive nodes: {data.get('inactive_nodes', 0)}")
        else:
            print_error(f"Failed to get topology pulse: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_monitoring_topology_register(args: argparse.Namespace) -> None:
    """Register a node in topology.

    在拓扑图中注册一个新节点。
    """
    node_id = getattr(args, "node_id", None)
    node_type = getattr(args, "node_type", "worker")

    if not node_id:
        print_error("Node ID is required")
        print_info("Usage: bos monitoring topology register <node_id> [--type TYPE]")
        sys.exit(1)

    try:
        payload = {
            "node_id": node_id,
            "node_type": node_type,
        }
        result = bos_call("bos://monitoring/topology/register_node", payload)

        if result.get("status") == "success":
            print_success(f"Node {node_id} registered successfully")
        else:
            print_error(f"Failed to register node: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_monitoring_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register 'bos monitoring' subcommand with its sub-subcommands."""
    monitoring_parser = subparsers.add_parser(
        "monitoring",
        help="Monitoring system management (topology, metrics)",
        description=(
            "Manage the B-OS Monitoring system.\n\n"
            "The Monitoring system provides:\n"
            "  topology  - Topology graph management\n\n"
            "All operations require the daemon to be running."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    monitoring_subparsers = monitoring_parser.add_subparsers(
        dest="monitoring_cmd",
        required=True,
    )

    # ------------------------------------------------------------------
    # topology subcommand
    # ------------------------------------------------------------------
    topology_parser = monitoring_subparsers.add_parser(
        "topology",
        help="Topology graph management",
    )
    topology_subparsers = topology_parser.add_subparsers(
        dest="topology_cmd",
        required=True,
    )

    # topology snapshot
    snapshot_parser = topology_subparsers.add_parser(
        "snapshot",
        help="Get topology graph snapshot",
    )
    snapshot_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON",
    )
    snapshot_parser.set_defaults(func=handle_monitoring_topology_snapshot)

    # topology pulse
    pulse_parser = topology_subparsers.add_parser(
        "pulse",
        help="Get topology pulse status",
    )
    pulse_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON",
    )
    pulse_parser.set_defaults(func=handle_monitoring_topology_pulse)

    # topology register
    register_parser = topology_subparsers.add_parser(
        "register",
        help="Register a node in topology",
    )
    register_parser.add_argument(
        "node_id",
        help="Node ID to register",
    )
    register_parser.add_argument(
        "--type",
        dest="node_type",
        default="worker",
        help="Node type (default: worker)",
    )
    register_parser.set_defaults(func=handle_monitoring_topology_register)
