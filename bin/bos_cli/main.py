import argparse
import json
import os
import sys
import yaml

# Local imports
from .ui import console, print_info, print_success, print_error, print_warning, create_table
from .api_client import make_request, bos_call, DaemonConnectionError

SESSION_FILE = os.path.join(os.getcwd(), ".bos_session")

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

def handle_call(args):
    try:
        payload = json.loads(args.payload) if args.payload else {}
        result = bos_call(args.uri, payload)
        console.print_json(data=result)
    except Exception as e:
        print_error(str(e))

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
        import httpx
        import asyncio
        import json
        from rich.console import Console
        from .ui import create_table, print_error, print_info
        
        async def fetch_nodes():
            DAEMON_URL = os.environ.get("BOS_DAEMON_URL", "http://127.0.0.1:7420")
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

def main():
    parser = argparse.ArgumentParser(description="SharedBrain B-OS Command Line Interface", formatter_class=argparse.RawTextHelpFormatter)
    subparsers = parser.add_subparsers(dest="command", required=True)

    # status
    subparsers.add_parser("status", help="Get holistic B-OS health status")

    # call
    call_parser = subparsers.add_parser("call", help="Make a direct call to a BOS URI")
    call_parser.add_argument("uri", help="The URI to call (e.g., bos://economy/ledger/balance)")
    call_parser.add_argument("--payload", help="JSON payload string")

    # swarm
    swarm_parser = subparsers.add_parser("swarm", help="Interact with the Distributed Swarm")
    swarm_subparsers = swarm_parser.add_subparsers(dest="swarm_cmd", required=True)
    
    swarm_subparsers.add_parser("radar", help="Show active workers and EU usage (Local)")
    swarm_subparsers.add_parser("nodes", help="List discovered P2P nodes (Global)")

    args = parser.parse_args()

    if args.command == "status":
        handle_status(args)
    elif args.command == "call":
        handle_call(args)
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
