from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity ≡ Module
# 内涵 ≝ {Immunity}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Immunity)}
# 功能 ⊢ {Init_Immunity, Execute_Immunity, Validate_Immunity}
# =============================================================================



import argparse
import json
import os
import platform

from .api_client import DaemonConnectionError, bos_call
from .ui import (
    console,
    create_table,
    print_error,
    print_error_payload,
    print_info,
    print_success,
)

# Exit codes (POSIX convention)
EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2

_IMMUNITY_DOCTOR_FILESYSTEM_ERRORS = (OSError,)
_IMMUNITY_DOCTOR_SUPPORTED_ERROR_MODULE_PREFIXES = ("builtins",)


def _is_supported_immunity_doctor_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _IMMUNITY_DOCTOR_SUPPORTED_ERROR_MODULE_PREFIXES
    )


def handle_immunity_doctor(args: argparse.Namespace | None) -> int:
    """Diagnose and fix physical shield issues."""
    console.rule("[bold cyan]B-OS Immunity Doctor: Physical Shield Diagnosis")

    # Check OS
    os_name = platform.system()
    console.print(f"🖥️  [bold]Platform:[/] {os_name}")

    if os_name != "Linux":
        console.print("⚠️  [yellow]Notice:[/] Cgroups v2 hardening is primarily designed for Linux.")
        if os_name == "Darwin":
            console.print("ℹ️  MacOS uses partial sandboxing via sys.addaudithook.")
        return EXIT_OK

    # Linux specific checks
    cgroup_path = "/sys/fs/cgroup/sharedbrain"
    console.print(f"📂 [bold]Cgroup Path:[/] {cgroup_path}")

    if os.path.exists(cgroup_path):
        if os.access(cgroup_path, os.W_OK):
            print_success("✅ Cgroup directory is WRITABLE.")
        else:
            print_error("❌ Cgroup directory exists but is NOT WRITABLE.")
            print_info(
                "💡 Recommendation: Run 'sudo chown -R $USER:$USER /sys/fs/cgroup/sharedbrain'"
            )
    else:
        print_error("❌ Cgroup directory does NOT exist.")
        print_info(
            "💡 Recommendation: Run 'sudo mkdir -p /sys/fs/cgroup/sharedbrain && sudo chown -R $USER:$USER /sys/fs/cgroup/sharedbrain'"
        )

    # Check for cgroup v2 support
    try:
        with open("/proc/filesystems") as f:
            if "cgroup2" in f.read():
                print_success("✅ Kernel supports cgroup2.")
            else:
                print_error("❌ Kernel does NOT support cgroup2.")
    except _IMMUNITY_DOCTOR_FILESYSTEM_ERRORS as e:
        if not _is_supported_immunity_doctor_error(e):
            raise
        print_error(f"Failed to check /proc/filesystems: {e}")

    return EXIT_OK


def handle_immunity_status(args: argparse.Namespace) -> int:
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
            table = create_table("", ["Agent ID", "Reason", "Since"])
            for agent in quarantined_agents:
                table.add_row(
                    agent.get("agent_id", "—"),
                    agent.get("reason", "—"),
                    agent.get("quarantined_since", "—"),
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


def handle_immunity_check_trace(args: argparse.Namespace) -> int:
    """Check execution trace for security issues."""
    trace_id = args.agent_id
    try:
        payload = {"trace_id": trace_id}
        result = bos_call("bos://immunity/check_trace", payload)

        if result.get("status") != "success":
            if result.get("status") == "error":
                print_error_payload(result, f"Failed to check trace {trace_id}")
            else:
                print_error(
                    result.get(
                        "message",
                        f"Trace check {trace_id} returned non-success status: {result.get('status')}",
                    )
                )
            return EXIT_ERROR

        is_healthy = result.get("is_healthy")
        is_quarantined = result.get("is_quarantined")
        result_trace_id = result.get("trace_id", trace_id)

        if not isinstance(is_healthy, bool):
            print_error(
                "Malformed response from bos://immunity/check_trace: missing boolean is_healthy"
            )
            return EXIT_ERROR
        if not isinstance(result_trace_id, str) or not result_trace_id:
            print_error(
                "Malformed response from bos://immunity/check_trace: missing trace_id echo"
            )
            return EXIT_ERROR
        if result_trace_id != trace_id:
            print_error(
                "Contract mismatch from bos://immunity/check_trace: response trace_id did not match request"
            )
            return EXIT_ERROR
        if is_quarantined is None:
            is_quarantined = False
        elif not isinstance(is_quarantined, bool):
            print_error(
                "Malformed response from bos://immunity/check_trace: invalid is_quarantined flag"
            )
            return EXIT_ERROR

        console.rule(f"[bold cyan]Immunity Trace Check: {trace_id}")

        trace_status = (
            "QUARANTINED" if is_quarantined else "CLEAN" if is_healthy else "UNHEALTHY"
        )
        status_color = "red" if is_quarantined else "green" if is_healthy else "yellow"
        console.print(f"📊 [bold]Status:[/] [{status_color}]{trace_status}[/]")
        console.print(f"🧬 [bold]Trace ID:[/] {result_trace_id}")
        console.print(f"🩺 [bold]Healthy:[/] {'yes' if is_healthy else 'no'}")
        console.print(f"🔒 [bold]Quarantined:[/] {'yes' if is_quarantined else 'no'}")

        if is_healthy and not is_quarantined:
            print_success("No security issues detected in trace")
        else:
            print_error("Trace health check reported security concerns")

        return EXIT_OK

    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Ensure the daemon is running: bos daemon start")
        return EXIT_ERROR
    except (OSError, ValueError) as e:
        print_error(str(e))
        return EXIT_ERROR


def handle_immunity_quarantine(args: argparse.Namespace) -> int:
    """Quarantine an agent."""
    agent_id = args.agent_id
    reason = args.reason or "Manual quarantine via CLI"

    try:
        payload = {"agent_id": agent_id, "reason": reason}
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


def handle_immunity_release(args: argparse.Namespace) -> int:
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


def register_immunity_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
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
        dest="immunity_cmd", required=True, help="Immunity subcommands"
    )

    # immunity status
    status_parser = immunity_subparsers.add_parser(
        "status",
        help="Check immunity system security status",
        description="Display the current security status of the Immunity system, including active quarantines and overall system health.",
    )
    status_parser.add_argument(
        "--json", action="store_true", default=False, help="Output as machine-readable JSON"
    )
    status_parser.set_defaults(func=handle_immunity_status)

    # immunity check-trace
    check_trace_parser = immunity_subparsers.add_parser(
        "check-trace",
        help="Check execution trace for security issues",
        description="Analyze an agent's execution trace for potential security issues, anomalies, or policy violations.",
    )
    check_trace_parser.add_argument("agent_id", help="Agent ID to check")
    check_trace_parser.set_defaults(func=handle_immunity_check_trace)

    # immunity quarantine
    quarantine_parser = immunity_subparsers.add_parser(
        "quarantine",
        help="Quarantine an agent",
        description="Place an agent into quarantine, restricting its execution capabilities due to security concerns or policy violations.",
    )
    quarantine_parser.add_argument("agent_id", help="Agent ID to quarantine")
    quarantine_parser.add_argument("--reason", help="Reason for quarantine (optional)")
    quarantine_parser.set_defaults(func=handle_immunity_quarantine)

    # immunity release
    release_parser = immunity_subparsers.add_parser(
        "release",
        help="Release a quarantined agent",
        description="Release an agent from quarantine, restoring its normal execution capabilities after security review.",
    )
    release_parser.add_argument("agent_id", help="Agent ID to release")
    release_parser.set_defaults(func=handle_immunity_release)

    # immunity doctor [RFC-033]
    doctor_parser = immunity_subparsers.add_parser(
        "doctor",
        help="Diagnose physical shield (cgroups) status",
        description="Diagnose physical resource isolation (cgroups v2) status and provide fix recommendations.",
    )
    doctor_parser.set_defaults(func=handle_immunity_doctor)
