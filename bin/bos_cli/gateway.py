from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos gateway — CLI surface for Gateway system (P2P, federation, swarm, healing)."
Tags:
  - cli
  - gateway
  - p2p
  - networking
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Gateway ≡ Module
# 内涵 ≝ {Gateway}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Gateway)}
# 功能 ⊢ {Init_Gateway, Execute_Gateway, Validate_Gateway}
# =============================================================================



# =============================================================================
# B-OS Gateway CLI Surface
#
# Exposes Gateway system management via CLI:
# - P2P network management (status/broadcast/query)
# - Federation network management (route)
# - Swarm management (heal)
# - Healing coordination (propose/vote/consensus/pending/history)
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
# Command handlers - P2P
# ---------------------------------------------------------------------------


def handle_gateway_p2p_status(args: argparse.Namespace) -> None:
    """Get P2P network status.

    获取P2P网络的状态信息。
    """
    try:
        result = bos_call("bos://gateway/p2p/status", {})

        if result.get("status") == "success":
            data = result.get("data", {})

            if getattr(args, "json", False):
                print(json.dumps(data, indent=2, ensure_ascii=False))
                return

            if _RICH:
                console.rule("[bold cyan]P2P Network Status")
                peers = data.get("peers", [])
                console.print(f"🌐 [bold]Connected Peers:[/] {len(peers)}")
                console.print(
                    f"📊 [bold]Network Status:[/] {data.get('network_status', 'unknown')}"
                )

                if peers:
                    console.print("\n[bold cyan]Connected Peers:[/]")
                    for peer in peers[:20]:
                        peer_id = peer.get("peer_id", "?")
                        addr = peer.get("address", "?")
                        console.print(f"  • {peer_id} @ {addr}")
            else:
                print("\n=== P2P Network Status ===")
                print(f"Connected peers: {data.get('peers', 0)}")
                print(f"Network status: {data.get('network_status', 'unknown')}")
        else:
            print_error(f"Failed to get P2P status: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_gateway_p2p_broadcast(args: argparse.Namespace) -> None:
    """Broadcast facts to P2P network.

    向P2P网络广播事实数据。
    """
    facts = getattr(args, "facts", None)

    if not facts:
        print_error("Facts are required for broadcast")
        print_info("Usage: bos gateway p2p broadcast <facts>")
        sys.exit(1)

    try:
        payload = {"facts": [facts]}
        result = bos_call("bos://gateway/p2p/broadcast", payload)

        if result.get("status") == "success":
            data = result.get("data", {})
            count = data.get("broadcasted", 0)
            print_success(f"Broadcasted to {count} peers")
        else:
            print_error(f"Failed to broadcast: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_gateway_p2p_query(args: argparse.Namespace) -> None:
    """Query facts from P2P network.

    从P2P网络查询事实数据。
    """
    query = getattr(args, "query", None)

    if not query:
        print_error("Query is required")
        print_info("Usage: bos gateway p2p query <query>")
        sys.exit(1)

    try:
        payload = {"query": query}
        result = bos_call("bos://gateway/p2p/query_facts", payload)

        if result.get("status") == "success":
            data = result.get("data", {})
            results = data.get("results", [])

            if getattr(args, "json", False):
                print(json.dumps(results, indent=2, ensure_ascii=False))
                return

            if _RICH:
                console.rule("[bold cyan]P2P Query Results")
                console.print(f"📊 [bold]Results:[/] {len(results)}")

                if results:
                    console.print("\n[bold cyan]Matches:[/]")
                    for i, r in enumerate(results[:20], 1):
                        console.print(f"  [{i}] {r}")
            else:
                print("\n=== Query Results ===")
                print(f"Found {len(results)} results")
                for r in results[:10]:
                    print(f"  • {r}")
        else:
            print_error(f"Failed to query: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Command handlers - Federation
# ---------------------------------------------------------------------------


def handle_gateway_federation_route(args: argparse.Namespace) -> None:
    """Route message to federated node.

    向联邦节点路由消息。
    """
    node_id = getattr(args, "node_id", None)
    envelope = getattr(args, "envelope", None)

    if not node_id or not envelope:
        print_error("node_id and envelope are required")
        print_info("Usage: bos gateway federation route <node_id> --envelope <data>")
        sys.exit(1)

    try:
        payload = {
            "node_id": node_id,
            "envelope": envelope,
        }
        result = bos_call("bos://gateway/federation/route_to_node", payload)

        if result.get("status") == "success":
            print_success(f"Message routed to node {node_id}")
        else:
            print_error(f"Failed to route: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Command handlers - Swarm
# ---------------------------------------------------------------------------


def handle_gateway_swarm_heal(args: argparse.Namespace) -> None:
    """Heal the swarm.

    启动群体自愈过程。
    """
    try:
        result = bos_call("bos://gateway/swarm/heal", {})

        if result.get("status") == "success":
            data = result.get("data", {})

            if getattr(args, "json", False):
                print(json.dumps(data, indent=2, ensure_ascii=False))
                return

            if _RICH:
                console.rule("[bold cyan]Swarm Healing")
                status = data.get("healing_status", "unknown")
                console.print(f"🔄 [bold]Status:[/] {status}")

                healed = data.get("nodes_healed", 0)
                console.print(f"💚 [bold]Nodes Healed:[/] {healed}")
            else:
                print("\n=== Swarm Healing ===")
                print(f"Status: {data.get('healing_status', 'unknown')}")
                print(f"Nodes healed: {data.get('nodes_healed', 0)}")
        else:
            print_error(f"Failed to heal swarm: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Command handlers - Healing
# ---------------------------------------------------------------------------


def handle_gateway_healing_propose(args: argparse.Namespace) -> None:
    """Propose a healing action.

    提议一个自愈行动。
    """
    try:
        payload = {
            "action": getattr(args, "action", "heal"),
            "target": getattr(args, "target", None),
        }
        result = bos_call("bos://gateway/healing/propose", payload)

        if result.get("status") == "success":
            data = result.get("data", {})
            proposal_id = data.get("proposal_id")
            print_success(f"Healing proposal created: {proposal_id}")
        else:
            print_error(f"Failed to propose: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_gateway_healing_vote(args: argparse.Namespace) -> None:
    """Vote on a healing proposal.

    对自愈提案进行投票。
    """
    proposal_id = getattr(args, "proposal_id", None)
    approve = getattr(args, "approve", False)

    if not proposal_id:
        print_error("Proposal ID is required")
        print_info("Usage: bos gateway healing vote <proposal_id> [--approve]")
        sys.exit(1)

    try:
        payload = {
            "proposal_id": proposal_id,
            "vote": "approve" if approve else "reject",
        }
        result = bos_call("bos://gateway/healing/vote", payload)

        if result.get("status") == "success":
            print_success(f"Vote recorded for proposal {proposal_id}")
        else:
            print_error(f"Failed to vote: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_gateway_healing_consensus(args: argparse.Namespace) -> None:
    """Get healing consensus status.

    获取自愈共识状态。
    """
    try:
        result = bos_call("bos://gateway/healing/consensus", {})

        if result.get("status") == "success":
            data = result.get("data", {})

            if getattr(args, "json", False):
                print(json.dumps(data, indent=2, ensure_ascii=False))
                return

            if _RICH:
                console.rule("[bold cyan]Healing Consensus")
                console.print(f"📊 [bold]Status:[/] {data.get('status', 'unknown')}")
            else:
                print("\n=== Healing Consensus ===")
                print(f"Status: {data.get('status', 'unknown')}")
        else:
            print_error(f"Failed to get consensus: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_gateway_healing_pending(args: argparse.Namespace) -> None:
    """Get pending healing proposals.

    获取待处理的自愈提案。
    """
    try:
        result = bos_call("bos://gateway/healing/pending", {})

        if result.get("status") == "success":
            data = result.get("data", {})
            proposals = data.get("proposals", [])

            if getattr(args, "json", False):
                print(json.dumps(proposals, indent=2, ensure_ascii=False))
                return

            if _RICH:
                console.rule("[bold cyan]Pending Healing Proposals")
                console.print(f"📋 [bold]Count:[/] {len(proposals)}")
            else:
                print(f"\n=== Pending Proposals ({len(proposals)}) ===")

            for i, p in enumerate(proposals[:20], 1):
                pid = p.get("proposal_id", "?")
                action = p.get("action", "?")
                print(f"  [{i}] {pid}: {action}")
        else:
            print_error(f"Failed to get pending: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_gateway_healing_history(args: argparse.Namespace) -> None:
    """Get healing history.

    获取自愈历史记录。
    """
    try:
        result = bos_call("bos://gateway/healing/history", {})

        if result.get("status") == "success":
            data = result.get("data", {})
            history = data.get("history", [])

            if getattr(args, "json", False):
                print(json.dumps(history, indent=2, ensure_ascii=False))
                return

            if _RICH:
                console.rule("[bold cyan]Healing History")
                console.print(f"📊 [bold]Entries:[/] {len(history)}")
            else:
                print(f"\n=== Healing History ({len(history)}) ===")

            limit = getattr(args, "limit", 20)
            for i, h in enumerate(history[:limit], 1):
                action = h.get("action", "?")
                status = h.get("status", "?")
                print(f"  [{i}] {action} → {status}")
        else:
            print_error(f"Failed to get history: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_gateway_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register 'bos gateway' subcommand with its sub-subcommands."""
    gateway_parser = subparsers.add_parser(
        "gateway",
        help="Gateway system management (P2P, federation, swarm, healing)",
        description=(
            "Manage the B-OS Gateway system.\n\n"
            "The Gateway system provides:\n"
            "  p2p        - P2P network management\n"
            "  federation - Federation network management\n"
            "  swarm      - Swarm management\n"
            "  healing    - Federated healing coordination\n\n"
            "All operations require the daemon to be running."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    gateway_subparsers = gateway_parser.add_subparsers(
        dest="gateway_cmd",
        required=True,
    )

    # ------------------------------------------------------------------
    # p2p subcommand
    # ------------------------------------------------------------------
    p2p_parser = gateway_subparsers.add_parser(
        "p2p",
        help="P2P network management",
    )
    p2p_subparsers = p2p_parser.add_subparsers(
        dest="p2p_cmd",
        required=True,
    )

    # p2p status
    status_parser = p2p_subparsers.add_parser(
        "status",
        help="Get P2P network status",
    )
    status_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON",
    )
    status_parser.set_defaults(func=handle_gateway_p2p_status)

    # p2p broadcast
    broadcast_parser = p2p_subparsers.add_parser(
        "broadcast",
        help="Broadcast facts to P2P network",
    )
    broadcast_parser.add_argument(
        "facts",
        help="Fact(s) to broadcast",
    )
    broadcast_parser.set_defaults(func=handle_gateway_p2p_broadcast)

    # p2p query
    query_parser = p2p_subparsers.add_parser(
        "query",
        help="Query facts from P2P network",
    )
    query_parser.add_argument(
        "query",
        help="Query string",
    )
    query_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON",
    )
    query_parser.set_defaults(func=handle_gateway_p2p_query)

    # ------------------------------------------------------------------
    # federation subcommand
    # ------------------------------------------------------------------
    federation_parser = gateway_subparsers.add_parser(
        "federation",
        help="Federation network management",
    )
    federation_subparsers = federation_parser.add_subparsers(
        dest="federation_cmd",
        required=True,
    )

    # federation route
    route_parser = federation_subparsers.add_parser(
        "route",
        help="Route message to federated node",
    )
    route_parser.add_argument(
        "node_id",
        help="Target node ID",
    )
    route_parser.add_argument(
        "--envelope",
        required=True,
        help="Message envelope to route",
    )
    route_parser.set_defaults(func=handle_gateway_federation_route)

    # ------------------------------------------------------------------
    # swarm subcommand
    # ------------------------------------------------------------------
    swarm_parser = gateway_subparsers.add_parser(
        "swarm",
        help="Swarm management",
    )
    swarm_subparsers = swarm_parser.add_subparsers(
        dest="swarm_cmd",
        required=True,
    )

    # swarm heal
    heal_parser = swarm_subparsers.add_parser(
        "heal",
        help="Heal the swarm",
    )
    heal_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON",
    )
    heal_parser.set_defaults(func=handle_gateway_swarm_heal)

    # ------------------------------------------------------------------
    # healing subcommand
    # ------------------------------------------------------------------
    healing_parser = gateway_subparsers.add_parser(
        "healing",
        help="Federated healing coordination",
    )
    healing_subparsers = healing_parser.add_subparsers(
        dest="healing_cmd",
        required=True,
    )

    # healing propose
    propose_parser = healing_subparsers.add_parser(
        "propose",
        help="Propose a healing action",
    )
    propose_parser.add_argument(
        "--action",
        default="heal",
        help="Action to propose",
    )
    propose_parser.add_argument(
        "--target",
        help="Target for healing",
    )
    propose_parser.set_defaults(func=handle_gateway_healing_propose)

    # healing vote
    vote_parser = healing_subparsers.add_parser(
        "vote",
        help="Vote on healing proposal",
    )
    vote_parser.add_argument(
        "proposal_id",
        help="Proposal ID to vote on",
    )
    vote_parser.add_argument(
        "--approve",
        action="store_true",
        help="Vote to approve",
    )
    vote_parser.set_defaults(func=handle_gateway_healing_vote)

    # healing consensus
    consensus_parser = healing_subparsers.add_parser(
        "consensus",
        help="Get healing consensus status",
    )
    consensus_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON",
    )
    consensus_parser.set_defaults(func=handle_gateway_healing_consensus)

    # healing pending
    pending_parser = healing_subparsers.add_parser(
        "pending",
        help="Get pending healing proposals",
    )
    pending_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON",
    )
    pending_parser.set_defaults(func=handle_gateway_healing_pending)

    # healing history
    history_parser = healing_subparsers.add_parser(
        "history",
        help="Get healing history",
    )
    history_parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Number of entries to show",
    )
    history_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON",
    )
    history_parser.set_defaults(func=handle_gateway_healing_history)
