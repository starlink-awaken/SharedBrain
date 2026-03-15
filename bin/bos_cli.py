#!/usr/bin/env python3
# ---
# domain: bin
# layer: cli
# status: active
# ---
"""B-OS CLI — command-line interface for the SharedBrain B-OS daemon."""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

_VERSION_FILE = Path(__file__).parent.parent / "version.json"


def _load_version() -> str:
    try:
        return json.loads(_VERSION_FILE.read_text()).get("version", "dev")
    except Exception:  # noqa: BLE001
        return "dev"


def _get(path: str, port: int = 7420) -> dict:
    """Make a GET request to the BOS daemon."""
    base = os.environ.get("BOS_DAEMON_URL", f"http://127.0.0.1:{port}")
    url = f"{base}{path}"
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:  # noqa: S310
            return json.loads(resp.read())
    except urllib.error.URLError as e:
        return {"error": str(e), "reachable": False}


def cmd_status(args: argparse.Namespace) -> int:
    """Show daemon status."""
    result = _get("/health")
    if result.get("reachable") is False:
        print(f"ERROR: Daemon not reachable — {result.get('error')}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


def cmd_version(args: argparse.Namespace) -> int:
    """Show version."""
    result = _get("/version")
    local = _load_version()
    print(f"Local: {local}")
    if not result.get("error"):
        print(f"Daemon: {result.get('version', '?')}")
    return 0


def cmd_health(args: argparse.Namespace) -> int:
    """Check daemon health."""
    result = _get("/health", port=8080)
    status = result.get("status", "unknown")
    print(f"Health: {status}")
    return 0 if status == "ok" else 1


def cmd_metrics(args: argparse.Namespace) -> int:
    """Show Prometheus metrics summary."""
    result = _get("/metrics")
    if result.get("error"):
        print(f"ERROR: {result['error']}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


def cmd_vision(args: argparse.Namespace) -> int:
    """Submit a vision to the system."""
    payload = {"objective": args.objective}
    # Direct URI call via API
    url = f"http://127.0.0.1:7420/call"
    data = json.dumps({
        "uri": "bos://execution/vision/submit",
        "params": payload
    }).encode()
    
    try:
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read())
            if result.get("status") == "success":
                print(f"✅ Vision submitted successfully. Task ID: {result.get('task_id')}")
                return 0
            else:
                print(f"❌ Submission failed: {result.get('message')}")
                return 1
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="bos-cli",
        description="SharedBrain B-OS command-line interface",
        epilog="Run 'bos-cli <command> --help' for command-specific help.",
    )
    parser.add_argument("--version", action="version", version=f"bos-cli {_load_version()}")
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")

    p_status = sub.add_parser("status", help="Show daemon status")
    p_status.set_defaults(func=cmd_status)

    p_version = sub.add_parser("version", help="Show daemon version")
    p_version.set_defaults(func=cmd_version)

    p_health = sub.add_parser("health", help="Check daemon health endpoint")
    p_health.set_defaults(func=cmd_health)

    p_metrics = sub.add_parser("metrics", help="Show Prometheus metrics summary")
    p_metrics.set_defaults(func=cmd_metrics)

    p_vision = sub.add_parser("vision", help="Submit a high-level vision (Audit FIX-01)")
    p_vision.add_argument("objective", help="The goal of the vision")
    p_vision.set_defaults(func=cmd_vision)

    args = parser.parse_args()
    if not hasattr(args, "func"):
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
