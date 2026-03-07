"""
---
Type: Tool
Status: ACTIVE
Version: 1.2.0
Owner: "@Builder"
Layer: L0
Summary: SharedBrain B-OS unified command-line interface (CLI).
Tags:
  - cli
  - toolchain
  - observability
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Main ≡ Module
# 内涵 ≝ {Main}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Main)}
# 功能 ⊢ {Init_Main, Execute_Main, Validate_Main}
# =============================================================================

import argparse
import json
import os
import sys

import yaml

from .api_client import DaemonConnectionError, bos_call, make_request

# Local imports
from .ui import console, create_table, print_error, print_info, print_success, print_warning

__version__ = "1.2.0"
SESSION_FILE = os.path.join(os.getcwd(), ".bos_session")

# Exit codes (POSIX convention)
EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2

def handle_status(args):
    try:
        data = make_request("/status")
        # Ensure 'status' or 'components' are in the data. If it's a wrapper, unwrap it.
        # Fallback to printing dict if it's unexpected structure

        console.rule("[bold cyan]B-OS System Status")

        # Microkernel Info
        mk = data.get("microkernel", {})
        console.print(f"🧠 [bold]Kernel Status:[/] {mk.get('status', 'UNKNOWN')}")
        console.print(f"⏱️  [bold]Uptime:[/] {mk.get('uptime_seconds', 0):.1f}s")

        # Components
        comps = data.get("components", {})
        table = create_table("Subsystems", ["Component", "Status", "Details"])
        for k, v in comps.items():
            status = v.get("status", "UNKNOWN")
            status_fmt = f"[green]{status}[/]" if status == "ACTIVE" else f"[red]{status}[/]"
            details = str(v.get("details", ""))
            table.add_row(k, status_fmt, details)

        console.print(table)

    except DaemonConnectionError as e:
        print_error(str(e))
        print_info("Hint: Run `python3 bin/bos_daemon/main.py` in another terminal.")


def handle_health(args):
    """Offline health check — verifies CLI dependencies and config (no daemon required)."""
    import importlib
    issues = []

    required_modules = ["yaml", "rich", "httpx"]
    for mod in required_modules:
        try:
            importlib.import_module(mod)
        except ImportError:
            issues.append(f"Missing dependency: {mod}")

    # Check BOS_ROOT
    bos_root = os.environ.get("BOS_ROOT", os.getcwd())
    if not os.path.isdir(os.path.join(bos_root, "nucleus")):
        issues.append(f"nucleus/ directory not found under BOS_ROOT={bos_root}")
    if not os.path.isdir(os.path.join(bos_root, "organs")):
        issues.append(f"organs/ directory not found under BOS_ROOT={bos_root}")

    # Check daemon URL reachability (non-fatal)
    daemon_url = os.environ.get("BOS_DAEMON_URL", "http://127.0.0.1:7420")
    try:
        import urllib.request
        with urllib.request.urlopen(f"{daemon_url}/health", timeout=1.0):
            daemon_ok = True
    except Exception:
        daemon_ok = False

    console.rule("[bold cyan]B-OS CLI Health Check")
    if issues:
        for issue in issues:
            print_error(issue)
        console.print(f"\n[yellow]Daemon reachable:[/] {'[green]YES[/]' if daemon_ok else '[yellow]NO (offline mode)[/]'}")
        sys.exit(EXIT_ERROR)
    else:
        print_success("All CLI dependencies satisfied")
        console.print(f"[info]Daemon reachable:[/] {'[green]YES[/]' if daemon_ok else '[yellow]NO (offline mode)[/]'}")
        console.print(f"[info]BOS_ROOT:[/] {bos_root}")
        console.print(f"[info]CLI version:[/] {__version__}")

def handle_possess(args):
    """载入 soul 文件并在守护进程中创建会话。"""
    # Validate file existence before attempting to open
    if not os.path.isfile(args.soul_path):
        print_error(f"Soul file not found: {args.soul_path}")
        print_info("Usage: bos possess <path/to/soul.yaml>")
        sys.exit(EXIT_USAGE)

    try:
        with open(args.soul_path) as f:
            soul_data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        print_error(f"Invalid YAML in soul file: {e}")
        sys.exit(EXIT_ERROR)
    except Exception as e:
        print_error(f"无法读取 soul 文件: {e}")
        sys.exit(EXIT_ERROR)

    # Validate required soul structure
    if not isinstance(soul_data, dict):
        print_error("Soul file must be a YAML mapping (dictionary).")
        sys.exit(EXIT_USAGE)
    if "identity" not in soul_data:
        print_error("Soul file missing required 'identity' key.")
        sys.exit(EXIT_USAGE)

    # --- Local in-process possession (always runs, even without daemon) ---
    try:
        from organs.D_Gateway.organs.possession_manager import (
            PossessionError,
            PossessionManager,
        )

        pm = PossessionManager()
        local_session = pm.enter_possession(soul_data)
        role_ctx = local_session.role_context()
        caps = role_ctx.get("capabilities", [])
        constraints = role_ctx.get("constraints", [])
        print_info(
            f"🧠 Role context: {len(caps)} capability(-ies), {len(constraints)} constraint(s)"
        )
    except PossessionError as e:
        print_error(f"Local possession failed: {e}")
        sys.exit(EXIT_ERROR)
    except ImportError:
        # PossessionManager not available; degrade gracefully
        local_session = None
        print_warning("PossessionManager unavailable — running in stub mode.")

    # --- Remote pathway: notify daemon (best-effort) ---
    session_id: str | None = local_session.session_id if local_session else None
    role_id: str = soul_data.get("identity", {}).get("role_id", "unknown")

    try:
        result = make_request("/bos/session/create", method="POST", payload={"soul_data": soul_data})
        if result.get("status") == "success":
            # Prefer the daemon-assigned session_id for the SESSION_FILE so that
            # remote components share the same ID.
            session_id = result.get("session_id", session_id)
    except DaemonConnectionError:
        print_warning("Daemon unreachable — using local session ID only.")
    except Exception as e:
        print_warning(f"Daemon call failed (non-fatal): {e}")

    if session_id is None:
        print_error("Could not obtain a session ID (daemon + local both failed).")
        sys.exit(EXIT_ERROR)

    # 保存本地会话上下文
    with open(SESSION_FILE, "w") as f:
        json.dump({"session_id": session_id, "role_id": role_id}, f)

    print_success(f"🎭 [Possession] 成功附身角色: {role_id}")
    print_info(f"🔑 会话 ID: {session_id}")


def handle_unpossess(args):
    """退出当前角色附身会话。"""
    if not os.path.isfile(SESSION_FILE):
        print_error("No active possession session found.")
        print_info("Use 'bos possess <soul.yaml>' to start a session.")
        sys.exit(EXIT_USAGE)

    try:
        with open(SESSION_FILE) as f:
            session_data = json.load(f)
    except Exception as e:
        print_error(f"Failed to read session file: {e}")
        sys.exit(EXIT_ERROR)

    session_id = session_data.get("session_id")
    role_id = session_data.get("role_id", "unknown")

    if not session_id:
        print_error("Session file is corrupt — no session_id found.")
        sys.exit(EXIT_ERROR)

    # --- Local exit ---
    try:
        from organs.D_Gateway.organs.possession_manager import (
            PossessionError,
            PossessionManager,
        )

        pm = PossessionManager()
        # Re-enter the same session so exit_possession works correctly.
        # (The manager is stateless across CLI invocations; we use the
        #  session_id from the file to provide a proper lifecycle record.)
        pm._session = None  # ensure clean state
        # Synthesise a minimal PossessionSession for exit bookkeeping
        from nucleus.interfaces.possession import PossessionSession, PossessionState
        import time as _time

        pm._session = PossessionSession(
            session_id=session_id,
            role_id=role_id,
            soul_data={"identity": {"role_id": role_id}},
            state=PossessionState.POSSESSED,
            started_at=_time.time(),
            last_heartbeat=_time.time(),
        )
        pm.exit_possession(session_id)
        print_success(f"🎭 [Unpossess] 已退出角色: {role_id}")
    except PossessionError as e:
        print_error(f"Local unpossess failed: {e}")
    except ImportError:
        print_warning("PossessionManager unavailable — clearing session file only.")

    # Remove session file regardless of whether local exit succeeded
    try:
        os.remove(SESSION_FILE)
    except FileNotFoundError:
        pass

    print_info(f"🔑 Session {session_id} cleared.")

def handle_call(args):
    payload = {}
    if args.payload:
        try:
            payload = json.loads(args.payload)
        except json.JSONDecodeError as e:
            print_error(f"Invalid JSON payload: {e}")
            print_info("Usage: bos call <uri> --payload '{\"key\": \"value\"}'")
            sys.exit(EXIT_USAGE)
    try:
        result = bos_call(args.uri, payload)
        console.print_json(data=result)
    except DaemonConnectionError as e:
        print_error(str(e))
        sys.exit(EXIT_ERROR)
    except Exception as e:
        print_error(str(e))
        sys.exit(EXIT_ERROR)

def handle_swarm_radar(args):
    try:
        result = bos_call("bos://execution/swarm/radar")
        if result.get("status") == "success":
            workers = result.get("data", [])
            if not workers:
                print_info("No active workers in the swarm.")
                return

            table = create_table("Active Swarm Workers", ["Worker ID", "State", "EU Budget", "Consumed", "Caps"])
            for w in workers:
                budget = w.get("eu_budget", 0)
                consumed = w.get("eu_consumed", 0)
                pct = (consumed / budget * 100) if budget > 0 else 0
                state = w.get("state", "UNKNOWN")
                state_fmt = f"[green]{state}[/]" if state == "ACTIVE" else state

                table.add_row(
                    w.get("worker_id"),
                    state_fmt,
                    f"{budget:.1f}",
                    f"{consumed:.1f} ({pct:.1f}%)",
                    ", ".join(w.get("capabilities", []))
                )
            console.print(table)
        else:
            print_error(result.get("message", "Unknown error"))
    except Exception as e:
        print_error(str(e))

def handle_swarm_nodes(args):
    try:
        import asyncio
        import json

        import httpx
        from rich.console import Console

        from .ui import create_table, print_error, print_info

        async def fetch_nodes():
            os.environ.get("BOS_DAEMON_URL", "http://127.0.0.1:7420")
            # We assume gateway runs on port 8080 by default for D-Gateway API
            # Wait, daemon is 7420, gateway is 8080
            GATEWAY_URL = os.environ.get("BOS_GATEWAY_URL", "http://127.0.0.1:8080")
            url = f"{GATEWAY_URL}/api/v1/swarm/nodes"
            async with httpx.AsyncClient() as client:
                resp = await client.get(url)
                return resp.json()

        result = asyncio.run(fetch_nodes())

        if result.get("success"):
            nodes = result.get("data", {}).get("nodes", [])
            if not nodes:
                print_info("No remote Swarm nodes discovered yet.")
                return

            table = create_table("Distributed Swarm Nodes (P2P)", ["Node ID", "IP:Port", "Status", "Soul Verified", "Capabilities"])

            for n in nodes:
                node_id = n.get("node_id")
                ip_port = f"{n.get('ip')}:{n.get('port')}"
                status = n.get("status")
                status_fmt = f"[green]{status}[/]" if status == "ALIVE" else f"[red]{status}[/]"
                verified = "[green]Yes[/]" if n.get("soul_verified") else "[yellow]No[/]"

                try:
                    caps = json.loads(n.get("capabilities", "{}"))
                    caps_str = ", ".join(caps.get("workers", []))
                    if not caps_str:
                        caps_str = str(caps)
                except Exception:
                    caps_str = str(n.get("capabilities"))

                table.add_row(node_id, ip_port, status_fmt, verified, caps_str)

            Console().print(table)
        else:
            print_error(result.get("message", "Failed to retrieve nodes"))

    except Exception as e:
        print_error(str(e))


def handle_task_submit(args):
    import time

    import yaml
    from rich.live import Live
    from rich.prompt import Confirm
    from rich.spinner import Spinner

    intent_data = {}
    if args.file:
        try:
            with open(args.file) as f:
                intent_data = yaml.safe_load(f)
        except Exception as e:
            print_error(f"Failed to read intent file: {e}")
            return
    elif args.intent:
        intent_data = {"goal": args.intent}
    else:
        print_error("You must provide either --file or --intent")
        return

    console.print(f"📄 [bold cyan]Intent Payload:[/bold cyan]\n{yaml.dump(intent_data, default_flow_style=False)}")

    if not Confirm.ask("Do you want to submit this intent to the Swarm?"):
        print_warning("Aborted.")
        return

    with Live(Spinner("dots", text="Submitting intent to Z-Microkernel..."), transient=True) as live:
        try:
            result = bos_call("bos://execution/intent/digest", intent_data)
            time.sleep(0.5) # UX delay
        except Exception as e:
            live.stop()
            print_error(str(e))
            return

    if result.get("status") == "success":
        print_success(f"Intent accepted! Task ID: {result.get('data', {}).get('task_id', 'unknown')}")
    else:
        print_error(result.get("message", "Unknown error occurred"))

def handle_task_list(args):
    try:
        # Assuming there is a list endpoint or we route through D-Execution
        result = bos_call("bos://execution/task/list")
        if result.get("status") == "success":
            tasks = result.get("data", [])
            if not tasks:
                print_info("No active or recent tasks found.")
                return

            table = create_table("B-OS Swarm Tasks", ["Task ID", "Status", "Phase", "Progress"])
            for t in tasks:
                status = t.get("status", "UNKNOWN")
                status_fmt = f"[green]{status}[/]" if status == "COMPLETED" else f"[yellow]{status}[/]"
                table.add_row(
                    t.get("task_id", "N/A"),
                    status_fmt,
                    t.get("phase", "N/A"),
                    f"{t.get('progress', 0)}%"
                )
            console.print(table)
        else:
            print_error(result.get("message", "Failed to list tasks"))
    except Exception as e:
        print_error(str(e))

def handle_task_status(args):
    try:
        result = bos_call("bos://execution/task/status", {"task_id": args.task_id})
        if result.get("status") == "success":
            data = result.get("data", {})
            console.rule(f"[bold magenta]Task Status: {args.task_id}")
            console.print(f"**Intent**: {data.get('intent', 'N/A')}")
            console.print(f"**Phase**: {data.get('phase', 'N/A')}")
            console.print(f"**Worker**: {data.get('assigned_worker', 'Unassigned')}")

            # Simple progress bar
            progress = data.get("progress", 0)
            bar_len = 40
            filled = int(bar_len * progress / 100)
            bar = "█" * filled + "░" * (bar_len - filled)
            console.print(f"**Progress**: [{bar}] {progress}%")

            if data.get("error"):
                console.print(f"[red]**Error**:[/] {data.get('error')}")
        else:
            print_error(result.get("message", "Failed to get task status"))
    except Exception as e:
        print_error(str(e))


def handle_memory_query(args):
    try:
        from rich.tree import Tree

        # Use our FactGraph API
        # By default we can call a BOS URI bos://memory/fact_graph/query
        payload = {"entity": args.entity, "depth": args.depth}
        result = bos_call("bos://memory/fact_graph/query", payload)

        if result.get("status") == "success":
            data = result.get("data", {})
            nodes = data.get("nodes", [])
            edges = data.get("edges", [])

            if not nodes and not edges:
                print_info(f"No memories found for entity: {args.entity}")
                return

            console.rule(f"[bold cyan]FactGraph Subgraph: {args.entity}")

            # Build a simple tree for visualization
            tree = Tree(f"🧠 [bold yellow]{args.entity}[/]")

            # This is a naive rendering: target just nodes connected directly
            added = set()
            for edge in edges:
                source = edge.get("source")
                target = edge.get("target")
                relation = edge.get("relation")

                if source == args.entity and target not in added:
                    tree.add(f"[cyan]{relation}[/] -> [green]{target}[/]")
                    added.add(target)
                elif target == args.entity and source not in added:
                    tree.add(f"[cyan]<- {relation}[/] [green]{source}[/]")
                    added.add(source)

            console.print(tree)
        else:
            print_error(result.get("message", "Failed to query FactGraph"))
    except Exception as e:
        print_error(str(e))


def handle_dashboard(args):
    try:
        import datetime
        import time

        from rich.align import Align
        from rich.layout import Layout
        from rich.live import Live
        from rich.panel import Panel

        def generate_dashboard() -> Layout:
            layout = Layout()
            layout.split(
                Layout(name="header", size=3),
                Layout(name="main")
            )
            layout["main"].split_row(
                Layout(name="left", ratio=1),
                Layout(name="right", ratio=2)
            )

            # Fetch data safely
            try:
                status_data = make_request("/status")
            except Exception:
                status_data = {"microkernel": {"status": "OFFLINE"}}

            try:
                radar_data = bos_call("bos://execution/swarm/radar").get("data", [])
            except Exception:
                radar_data = []

            # Header
            sys_status = status_data.get("microkernel", {}).get("status", "UNKNOWN")
            header_color = "bold green" if sys_status == "ACTIVE" else "bold red"
            header = Panel(Align.center(f"[{header_color}]SharedBrain B-OS Holographic Dashboard[/] | System: {sys_status} | Time: {datetime.datetime.now().strftime('%H:%M:%S')}"))
            layout["header"].update(header)

            # Left: Components
            comps = status_data.get("components", {})
            comp_lines = []
            for k, v in comps.items():
                s = v.get("status", "UNKNOWN")
                c = "green" if s == "ACTIVE" else "yellow"
                comp_lines.append(f"[{c}]●[/] {k}: {s}")
            layout["left"].update(Panel("\n".join(comp_lines), title="[cyan]Subsystems"))

            # Right: Swarm
            swarm_lines = []
            if not radar_data:
                swarm_lines.append("[dim]No active workers...[/]")
            for w in radar_data:
                state = w.get("state", "UNKNOWN")
                budget = w.get("eu_budget", 0)
                consumed = w.get("eu_consumed", 0)
                pct = (consumed / budget * 100) if budget > 0 else 0
                bar_len = 20
                filled = int(bar_len * pct / 100)
                bar = "[blue]" + "█" * filled + "[/]" + "[dim]" + "░" * (bar_len - filled) + "[/]"
                swarm_lines.append(f"🤖 {w.get('worker_id')} [{state}]")
                swarm_lines.append(f"   EU: {bar} {consumed:.1f}/{budget:.1f}")

            layout["right"].update(Panel("\n".join(swarm_lines), title="[magenta]Swarm Radar"))

            return layout

        with Live(generate_dashboard(), refresh_per_second=1, screen=True) as live:
            while True:
                time.sleep(1)
                live.update(generate_dashboard())

    except KeyboardInterrupt:
        pass
    except ImportError:
        print_error("Rich library is required for the dashboard. Run: pip install rich")
    except Exception as e:
        print_error(f"Dashboard error: {e}")

def main():
    parser = argparse.ArgumentParser(
        description="SharedBrain B-OS Command Line Interface",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=(
            "Exit codes:\n"
            "  0  success\n"
            "  1  runtime / daemon error\n"
            "  2  usage / argument error\n\n"
            "Examples:\n"
            "  bos status\n"
            "  bos health\n"
            "  bos possess roles/my_soul.yaml\n"
            "  bos unpossess\n"
            "  bos call bos://economy/ledger/balance\n"
            "  bos swarm radar\n"
            "  bos task submit --intent 'summarise docs'\n"
        ),
    )
    parser.add_argument(
        "--version", "-V",
        action="version",
        version=f"bos-cli {__version__}",
        help="Show CLI version and exit",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # status
    subparsers.add_parser("status", help="Get holistic B-OS health status")

    # health (offline)
    subparsers.add_parser("health", help="Offline health check — verify CLI deps and config (no daemon required)")

    # possess
    possess_parser = subparsers.add_parser("possess", help="Possess a role by loading a soul file")
    possess_parser.add_argument("soul_path", help="Path to the soul.yaml file")

    # unpossess
    subparsers.add_parser("unpossess", help="Exit the current possession session and clear role context")

    # call
    call_parser = subparsers.add_parser("call", help="Make a direct call to a BOS URI")
    call_parser.add_argument("uri", help="The URI to call (e.g., bos://economy/ledger/balance)")
    call_parser.add_argument("--payload", help="JSON payload string (must be valid JSON)")

    # swarm
    swarm_parser = subparsers.add_parser("swarm", help="Interact with the Distributed Swarm")
    swarm_subparsers = swarm_parser.add_subparsers(dest="swarm_cmd", required=True)

    swarm_subparsers.add_parser("radar", help="Show active workers and EU usage (Local)")
    swarm_subparsers.add_parser("nodes", help="List discovered P2P nodes (Global)")


    # tasks
    task_parser = subparsers.add_parser("task", help="Manage Swarm intents and tasks")
    task_subparsers = task_parser.add_subparsers(dest="task_cmd", required=True)

    task_submit = task_subparsers.add_parser("submit", help="Submit a new intent")
    task_submit.add_argument("--file", "-f", help="Path to YAML/JSON intent file")
    task_submit.add_argument("--intent", "-i", help="Direct text intent")

    task_subparsers.add_parser("list", help="List all tasks")

    task_status = task_subparsers.add_parser("status", help="Get specific task status")
    task_status.add_argument("task_id", help="Task ID")


    # memory
    memory_parser = subparsers.add_parser("memory", help="Query the global FactGraph and memory stores")
    memory_subparsers = memory_parser.add_subparsers(dest="memory_cmd", required=True)

    memory_query = memory_subparsers.add_parser("query", help="Query the FactGraph for an entity")
    memory_query.add_argument("entity", help="The central entity to query")
    memory_query.add_argument("--depth", type=int, default=1, help="Search depth (default 1)")

    # dashboard
    subparsers.add_parser("dashboard", help="Launch live TUI dashboard")

    args = parser.parse_args()

    if args.command == "status":
        handle_status(args)
    elif args.command == "health":
        handle_health(args)
    elif args.command == "possess":
        handle_possess(args)
    elif args.command == "unpossess":
        handle_unpossess(args)
    elif args.command == "call":
        handle_call(args)
    elif args.command == "task":
        if args.task_cmd == "submit":
            handle_task_submit(args)
        elif args.task_cmd == "list":
            handle_task_list(args)
        elif args.command == "task" and args.task_cmd == "status":
            handle_task_status(args)
    elif args.command == "dashboard":
        handle_dashboard(args)
    elif args.command == "memory":
        if args.memory_cmd == "query":
            handle_memory_query(args)
    elif args.command == "swarm":
        if args.swarm_cmd == "radar":
            handle_swarm_radar(args)
        elif args.swarm_cmd == "nodes":
            handle_swarm_nodes(args)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("[yellow]Operation cancelled by user.[/]")
        sys.exit(130)
