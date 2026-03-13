"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: L0
Summary: Real-time BOS-URI pulse monitor (RFC-001).
---
"""
import time
from typing import Any

from .api_client import bos_call
from .ui import console, create_table, print_error

def register_pulse_parser(subparsers):
    parser = subparsers.add_parser(
        "pulse",
        help="Real-time BOS-URI holographic pulse monitor",
        description="Monitor BOS-URI calls, trace IDs, and metabolic costs in real-time."
    )
    parser.add_argument("--limit", type=int, default=20, help="Number of recent pulses to show")
    parser.add_argument("--follow", "-f", action="store_true", help="Follow the pulse stream")
    parser.add_argument("--interval", type=float, default=2.0, help="Refresh interval in seconds")

def handle_pulse(args):
    """Handle the 'bos pulse' command."""
    seen_ids = set()

    def fetch_and_render():
        try:
            result = bos_call("bos://execution/log", {"limit": args.limit})
            if result.get("status") != "success":
                print_error(f"Failed to fetch logs: {result.get('message')}")
                return False

            logs = result.get("logs", [])
            if not logs:
                return True

            # Sort by timestamp
            logs.sort(key=lambda x: x.get("timestamp", 0))

            table = create_table(
                "BOS-URI Pulse Stream",
                ["Timestamp", "Trace ID", "URI", "Status", "EU Cost"]
            )

            new_entries = False
            for entry in logs:
                # Create a unique ID for the entry to avoid duplicates in follow mode
                # Use timestamp + uri as a simple proxy if no unique log id exists
                entry_id = f"{entry.get('timestamp')}-{entry.get('uri')}"
                
                if entry_id in seen_ids and args.follow:
                    continue
                
                seen_ids.add(entry_id)
                new_entries = True

                ts = time.strftime("%H:%M:%S", time.localtime(entry.get("timestamp", 0)))
                
                # Extract trace_id from params if present (RFC-001)
                params = entry.get("params", {}) or {}
                trace_ctx = params.get("_trace_context", {}) if isinstance(params, dict) else {}
                trace_id = trace_ctx.get("trace_id", "—")[:8]
                
                uri = entry.get("uri", "—")
                status = entry.get("status", "unknown")
                status_fmt = f"[green]{status}[/]" if status == "success" else f"[red]{status}[/]"
                
                # Try to get EU cost from result if coordinated
                res_data = entry.get("result", {}) or {}
                eu_cost = "—"
                if isinstance(res_data, dict) and "eu_consumed" in res_data:
                    eu_cost = f"{res_data['eu_consumed']:.4f}"

                table.add_row(ts, trace_id, uri, status_fmt, eu_cost)

            if new_entries:
                console.print(table)
            return True
        except Exception as e:
            print_error(f"Pulse error: {e}")
            return False

    if not args.follow:
        fetch_and_render()
    else:
        console.print("[bold cyan]Monitoring BOS-URI pulse stream... (Ctrl+C to stop)[/]")
        try:
            while True:
                if not fetch_and_render():
                    break
                time.sleep(args.interval)
        except KeyboardInterrupt:
            console.print("\n[yellow]Stopped pulse monitor.[/]")
