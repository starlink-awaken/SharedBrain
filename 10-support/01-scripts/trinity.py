#!/usr/bin/env python3
"""
Trinity Kernel CLI — Unified Interface for SharedBrain v2.0

The central command-line interface for interacting with the Trinity Kernel.
Dispatches commands to specialized scripts across three layers:

    gov   — Governance (Super-Ego): Compliance, RFC, rules
    cog   — Cognitive (Ego): Knowledge graph, indexing, linking
    exec  — Execution (Id): Tasks, planning, boot

Authority: RFC-TRINITY-KERNEL-20260215
Version: 2.0.0
Author: @Worker-OpenCode
"""

import sys
import os
import subprocess
from pathlib import Path

# ──────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────

VERSION = "2.0.0"
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT_DIR / "10-support" / "01-scripts"

    C_CYAN = "\033[96m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_RED = "\033[91m"
C_DIM = "\033[2m"
C_BOLD = "\033[1m"
C_RESET = "\033[0m"

TRINITY_LOGO = rf"""
{C_CYAN}{C_BOLD}
  ████████╗██████╗ ██╗███╗   ██╗██╗████████╗██╗   ██╗
  ╚══██╔══╝██╔══██╗██║████╗  ██║██║╚══██╔══╝╚██╗ ██╔╝
     ██║   ██████╔╝██║██╔██╗ ██║██║   ██║    ╚████╔╝
     ██║   ██╔══██╗██║██║╚██╗██║██║   ██║     ╚██╔╝
     ██║   ██║  ██║██║██║ ╚████║██║   ██║      ██║
     ╚═╝   ╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝╚═╝   ╚═╝      ╚═╝
{C_RESET}{C_DIM}  SharedBrain Kernel CLI v{VERSION} — Genesis (v2.0){C_RESET}
"""

# ──────────────────────────────────────────────
# Script Registry
# Maps (group, subcommand) -> script filename
# ──────────────────────────────────────────────

COMMAND_REGISTRY: dict[str, dict[str, dict]] = {
    "gov": {
        "_description": "Governance layer (Super-Ego) — compliance, RFC, rules",
        "check": {
            "script": "rfc_check.py",
            "help": "Validate RFC documents against governance standards",
            "usage": "trinity gov check [file] [--all] [--active] [--verbose]",
        },
        "sync": {
            "script": "governance_sync.py",
            "help": "Synchronize governance rules (Rule Injection)",
            "usage": "trinity gov sync [--scope SCOPE]",
        },
        "validate": {
            "script": "governance_check.py",
            "help": "Run full governance compliance validation",
            "usage": "trinity gov validate",
        },
        "pccp": {
            "script": "pccp_check.py",
            "help": "Run PCCP (Protocol Closure Check Protocol)",
            "usage": "trinity gov pccp",
        },
        "promote": {
            "script": "lpp_promote.py",
            "help": "Layer Promotion Protocol — promote documents between layers",
            "usage": "trinity gov promote",
        },
    },
    "cog": {
        "_description": "Cognitive layer (Ego) — knowledge graph, indexing, linking",
        "compile": {
            "script": "synapse.py",
            "help": "Compile knowledge graph (Synapse v2 build)",
            "usage": "trinity cog compile [build|validate|health|query|retrieve]",
        },
        "index": {
            "script": "synapse_scan.py",
            "help": "Scan and index knowledge base structure",
            "usage": "trinity cog index",
        },
        "link-check": {
            "script": "link_check.py",
            "help": "Check for broken internal links",
            "usage": "trinity cog link-check",
        },
        "link-fix": {
            "script": "link_fixer.py",
            "help": "Auto-fix broken internal links",
            "usage": "trinity cog link-fix",
        },
    },
    "exec": {
        "_description": "Execution layer (Id) — tasks, planning, boot",
        "boot": {
            "script": "kernel_boot.py",
            "help": "Run Kernel Bootloader (Cold Start sequence)",
            "usage": "trinity exec boot",
        },
        "task": {
            "script": "task_scanner.py",
            "help": "Scan and discover active tasks from GLOBAL_TODO",
            "usage": "trinity exec task [--update-bulletin] [--dry-run]",
        },
        "hive": {
            "script": "hive.py",
            "help": "Hive communication system CLI",
            "usage": "trinity exec hive [subcommand]",
        },
    },
}


# ──────────────────────────────────────────────
# Core dispatch logic
# ──────────────────────────────────────────────


def dispatch(script_name: str, extra_args: list[str]) -> int:
    """Run a script from SCRIPTS_DIR, forwarding extra_args. Returns exit code."""
    script_path = SCRIPTS_DIR / script_name

    if not script_path.exists():
        print(f"{C_RED}✗ Script not found:{C_RESET} {script_name}\n  Expected at: {script_path}")
        return 127

    cmd = [sys.executable, str(script_path)] + extra_args
    try:
        result = subprocess.run(cmd, cwd=str(ROOT_DIR))
        return result.returncode
    except KeyboardInterrupt:
        print(f"\n{C_YELLOW}⚠ Interrupted.{C_RESET}")
        return 130
    except Exception as exc:
        print(f"{C_RED}✗ Failed to run {script_name}:{C_RESET} {exc}")
        return 1


# ──────────────────────────────────────────────
# Help formatters
# ──────────────────────────────────────────────


def print_main_help() -> None:
    """Print top-level help with ASCII art and command tree."""
    print(TRINITY_LOGO)
    print(f"  {C_BOLD}USAGE{C_RESET}")
    print(f"    trinity <group> <command> [args...]\n")
    print(f"  {C_BOLD}COMMAND GROUPS{C_RESET}")

    for group_name, group_data in COMMAND_REGISTRY.items():
        desc = group_data.get("_description", "")
        print(f"    {C_GREEN}{group_name:<8}{C_RESET}  {desc}")

    print(f"\n  {C_BOLD}QUICK START{C_RESET}")
    print(f"    trinity gov check --all        {C_DIM}# Validate all RFCs{C_RESET}")
    print(f"    trinity gov sync               {C_DIM}# Sync governance rules{C_RESET}")
    print(f"    trinity cog compile build      {C_DIM}# Build knowledge graph{C_RESET}")
    print(f"    trinity exec boot              {C_DIM}# Run kernel bootloader{C_RESET}")
    print(f"    trinity exec task --dry-run    {C_DIM}# Scan tasks (preview){C_RESET}")

    print(f"\n  {C_BOLD}OPTIONS{C_RESET}")
    print(f"    --help, -h     Show this help message")
    print(f"    --version, -v  Show version information")

    print(f"\n  {C_DIM}Run 'trinity <group> --help' for group-specific commands.{C_RESET}\n")


def print_group_help(group_name: str) -> None:
    """Print help for a specific command group."""
    group_data = COMMAND_REGISTRY.get(group_name)
    if not group_data:
        print(f"{C_RED}✗ Unknown group:{C_RESET} {group_name}")
        print(f"  Available groups: {', '.join(COMMAND_REGISTRY.keys())}")
        return

    desc = group_data.get("_description", "")
    print(f"\n  {C_BOLD}trinity {group_name}{C_RESET} — {desc}\n")
    print(f"  {C_BOLD}COMMANDS{C_RESET}")

    for cmd_name, cmd_data in group_data.items():
        if cmd_name.startswith("_"):
            continue
        help_text = cmd_data.get("help", "")
        script = cmd_data.get("script", "?")
        exists = (SCRIPTS_DIR / script).exists()
        status = f"{C_GREEN}●{C_RESET}" if exists else f"{C_RED}○{C_RESET}"
        print(f"    {status} {C_GREEN}{cmd_name:<14}{C_RESET}  {help_text}")

    print(f"\n  {C_BOLD}USAGE{C_RESET}")
    for cmd_name, cmd_data in group_data.items():
        if cmd_name.startswith("_"):
            continue
        usage = cmd_data.get("usage", f"trinity {group_name} {cmd_name}")
        print(f"    {C_DIM}{usage}{C_RESET}")

    print(f"\n  {C_DIM}● = script available  ○ = script missing{C_RESET}\n")


def print_version() -> None:
    """Print version info."""
    print(f"Trinity Kernel CLI v{VERSION}")
    print(f"SharedBrain Genesis (v2.0)")
    print(f"Root: {ROOT_DIR}")


# ──────────────────────────────────────────────
# Main entry point
# ──────────────────────────────────────────────


def main() -> int:
    args = sys.argv[1:]

    # No args or help flag → main help
    if not args or args[0] in ("--help", "-h", "help"):
        print_main_help()
        return 0

    # Version flag
    if args[0] in ("--version", "-v"):
        print_version()
        return 0

    group_name = args[0]
    remaining = args[1:]

    # Validate group
    if group_name not in COMMAND_REGISTRY:
        print(f"{C_RED}✗ Unknown group:{C_RESET} '{group_name}'")
        print(f"  Available groups: {', '.join(COMMAND_REGISTRY.keys())}")
        print(f"  Run 'trinity --help' for usage.")
        return 2

    # Group-level help
    if not remaining or remaining[0] in ("--help", "-h", "help"):
        print_group_help(group_name)
        return 0

    cmd_name = remaining[0]
    extra_args = remaining[1:]

    group_data = COMMAND_REGISTRY[group_name]

    # Validate command
    if cmd_name not in group_data or cmd_name.startswith("_"):
        print(f"{C_RED}✗ Unknown command:{C_RESET} '{group_name} {cmd_name}'")
        available = [k for k in group_data if not k.startswith("_")]
        print(f"  Available: {', '.join(available)}")
        print(f"  Run 'trinity {group_name} --help' for details.")
        return 2

    cmd_data = group_data[cmd_name]
    script_name = cmd_data["script"]

    # Dispatch
    return dispatch(script_name, extra_args)


if __name__ == "__main__":
    sys.exit(main())
