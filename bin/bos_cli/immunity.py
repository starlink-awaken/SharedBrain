"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: B-OS Immunity system - agent security and quarantine management.
Tags:
  - cli
  - immunity
  - security
  - quarantine
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

import json

from .api_client import DaemonConnectionError, bos_call
from .ui import console, create_table, print_error, print_error_payload, print_success, print_info

# Exit codes (POSIX convention)
EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2


def handle_immunity_status(args):
    """Check immunity system security status."""
    try:
        payload = {}
        result = bos_call("bos://immunity/status", payload)

        if result.get("status") == "error":
            print_error_payload(result, "Failed to fetch immunity status")
            return EXIT_ERROR

        # Support --json output
        if getattr(args, "json", False) is True:
            print(json.dumps(result, indent=2))
            return EXIT_OK

        # Pretty print status
        console.rule("[bold cyan]B-OS Immunity System Status")

        data = result.get("data", {})
        system_status = data.get("system_status", "UNKNOWN")
        active_quarantines = data.get("active_quarantines", 0)
        total_agents = data.get("total_agents", 0)

        status_color = "green" if system_status == "HEALTHY" else "red"
        console.print(f"🛡️  [bold]System Status:[/] [{status_color}]{system_status}[/]")
        console.print(f"🔒 [bold]Active Quarantines:[/] {active_quarantines}")
        console.print(f"🤖 [bold]Total Agents:[/] {total_agents}")

        # Show quarantined agents if any
        quarantined_agents = data.get("quarantined_agents", [])
        if quarantined_agents:
            console.print("\n[bold yellow]Quarantined Agents:[/]")
            table = create_table(
                "",
                ["Agent ID", "Reason", "Since"]
            )
            for agent in quarantined_agents:
                table.add_row(
                    agent.get("agent_id", "—"),
                    agent.get("reason", "—"),
                    agent.get("quarantined_since", "—")
                )
            console.print(table)

        return EXIT_OK

    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Ensure the daemon is running: bos daemon start")
        return EXIT_ERROR
    except (OSError, ValueError) as e:
        print_error(str(e))
        return EXIT_ERROR


def handle_immunity_check_trace(args):
    """Check execution trace for security issues."""
    agent_id = args.agent_id
    try:
        payload = {"agent_id": agent_id}
        result = bos_call("bos://immunity/check_trace", payload)

        if result.get("status") == "error":
            print_error_payload(result, f"Failed to check trace for agent {agent_id}")
            return EXIT_ERROR

        console.rule(f"[bold cyan]Immunity Trace Check: {agent_id}")

        data = result.get("data", {})
        trace_status = data.get("status", "UNKNOWN")
        issues = data.get("issues", [])
        score = data.get("security_score", 0)

        status_color = "green" if trace_status == "CLEAN" else "yellow"
        console.print(f"📊 [bold]Status:[/] [{status_color}]{trace_status}[/]")
        console.print(f"🎯 [bold]Security Score:[/] {score}/100")

        if issues:
            console.print("\n[bold red]Detected Issues:[/]")
            for idx, issue in enumerate(issues, 1):
                severity = issue.get("severity", "INFO")
                severity_color = {
                    "CRITICAL": "bold red",
                    "HIGH": "red",
                    "MEDIUM": "yellow",
                    "LOW": "dim",
                    "INFO": "dim"
                }.get(severity, "white")
                console.print(f"{idx}. [{severity_color}]{severity}[/] {issue.get('description', 'Unknown issue')}")
        else:
            print_success("No security issues detected in trace")

        return EXIT_OK

    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Ensure the daemon is running: bos daemon start")
        return EXIT_ERROR
    except (OSError, ValueError) as e:
        print_error(str(e))
        return EXIT_ERROR


def handle_immunity_quarantine(args):
    """Quarantine an agent."""
    agent_id = args.agent_id
    reason = args.reason or "Manual quarantine via CLI"

    try:
        payload = {
            "agent_id": agent_id,
            "reason": reason
        }
        result = bos_call("bos://immunity/quarantine", payload)

        if result.get("status") == "error":
            print_error_payload(result, f"Failed to quarantine agent {agent_id}")
            return EXIT_ERROR

        print_success(f"✅ Agent {agent_id} quarantined successfully")

        data = result.get("data", {})
        quarantine_id = data.get("quarantine_id", "—")
        console.print(f"🔒 Quarantine ID: {quarantine_id}")
        console.print(f"📝 Reason: {reason}")

        return EXIT_OK

    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Ensure the daemon is running: bos daemon start")
        return EXIT_ERROR
    except (OSError, ValueError) as e:
        print_error(str(e))
        return EXIT_ERROR


def handle_immunity_release(args):
    """Release a quarantined agent."""
    agent_id = args.agent_id

    try:
        payload = {"agent_id": agent_id}
        result = bos_call("bos://immunity/release", payload)

        if result.get("status") == "error":
            print_error_payload(result, f"Failed to release agent {agent_id}")
            return EXIT_ERROR

        print_success(f"✅ Agent {agent_id} released from quarantine")

        data = result.get("data", {})
        console.print(f"🔄 Status: {data.get('status', 'ACTIVE')}")

        return EXIT_OK

    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Ensure the daemon is running: bos daemon start")
        return EXIT_ERROR
    except (OSError, ValueError) as e:
        print_error(str(e))
        return EXIT_ERROR


def register_immunity_parser(subparsers):
    """Register the immunity subcommand parser with its subcommands."""
    # Main immunity parser
    immunity_parser = subparsers.add_parser(
        "immunity",
        help="B-OS Immunity system - agent security and quarantine",
        description=(
            "Manage B-OS Immunity system for agent security and quarantine.\n\n"
            "Subcommands:\n"
            "  status       - Check immunity system security status\n"
            "  check-trace  - Check execution trace for security issues\n"
            "  quarantine   - Quarantine an agent\n"
            "  release      - Release a quarantined agent\n\n"
            "All commands require the daemon to be running: bos daemon start"
        ),
    )

    immunity_subparsers = immunity_parser.add_subparsers(
        dest="immunity_cmd",
        required=True,
        help="Immunity subcommands"
    )

    # immunity status
    status_parser = immunity_subparsers.add_parser(
        "status",
        help="Check immunity system security status",
        description="Display the current security status of the Immunity system, including active quarantines and overall system health.",
    )
    status_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as machine-readable JSON"
    )
    status_parser.set_defaults(func=handle_immunity_status)

    # immunity check-trace
    check_trace_parser = immunity_subparsers.add_parser(
        "check-trace",
        help="Check execution trace for security issues",
        description="Analyze an agent's execution trace for potential security issues, anomalies, or policy violations.",
    )
    check_trace_parser.add_argument(
        "agent_id",
        help="Agent ID to check"
    )
    check_trace_parser.set_defaults(func=handle_immunity_check_trace)

    # immunity quarantine
    quarantine_parser = immunity_subparsers.add_parser(
        "quarantine",
        help="Quarantine an agent",
        description="Place an agent into quarantine, restricting its execution capabilities due to security concerns or policy violations.",
    )
    quarantine_parser.add_argument(
        "agent_id",
        help="Agent ID to quarantine"
    )
    quarantine_parser.add_argument(
        "--reason",
        help="Reason for quarantine (optional)"
    )
    quarantine_parser.set_defaults(func=handle_immunity_quarantine)

    # immunity release
    release_parser = immunity_subparsers.add_parser(
        "release",
        help="Release a quarantined agent",
        description="Release an agent from quarantine, restoring its normal execution capabilities after security review.",
    )
    release_parser.add_argument(
        "agent_id",
        help="Agent ID to release"
    )
    release_parser.set_defaults(func=handle_immunity_release)
