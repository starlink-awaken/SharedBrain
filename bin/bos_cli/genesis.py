"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos genesis — CLI surface for Genesis system management."
Tags:
  - cli
  - genesis
  - archetype
  - ego
  - spore
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

# =============================================================================
# B-OS Genesis CLI Surface
#
# Exposes Genesis system management via CLI:
# - Archetype management (list/distill)
# - Ego engine operations (spark/sense)
# - Spore distillation
#
# All operations require daemon authentication and use bos_call().
# =============================================================================

import argparse
import sys

from .api_client import bos_call, DaemonConnectionError
from .bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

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
# Command handlers - Archetype
# ---------------------------------------------------------------------------


def handle_genesis_archetype_list(args: argparse.Namespace) -> None:
    """List available archetypes.

    显示所有可用的原型列表。
    """
    try:
        result = bos_call("bos://genesis/archetype/list", {})
        if result.get("status") == "success":
            data = result.get("data", [])

            if _RICH:
                console.rule("[bold cyan]Available Archetypes")
            else:
                print("\n=== Available Archetypes ===")

            if not data:
                print_info("No archetypes found.")
                return

            for archetype in data:
                name = archetype.get("name", "unknown")
                description = archetype.get("description", "")
                print(f"  • {name}: {description}")
        else:
            print_error(f"Failed to list archetypes: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError as e:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_genesis_archetype_distill(args: argparse.Namespace) -> None:
    """Distill a new archetype.

    从现有经验中蒸馏出新的原型。
    """
    source = getattr(args, "source", None)
    name = getattr(args, "name", None)

    if not source:
        print_error("Source is required for distillation")
        print_info("Usage: bos genesis archetype distill --source <source> --name <name>")
        sys.exit(1)

    if not name:
        print_error("Name is required for distillation")
        print_info("Usage: bos genesis archetype distill --source <source> --name <name>")
        sys.exit(1)

    try:
        payload = {"source": source, "name": name}
        result = bos_call("bos://genesis/archetype/distill", payload)

        if result.get("status") == "success":
            print_success(f"Archetype distilled successfully: {name}")
            data = result.get("data", {})
            if data.get("path"):
                print_info(f"Archetype saved to: {data['path']}")
        else:
            print_error(f"Failed to distill archetype: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Command handlers - Ego
# ---------------------------------------------------------------------------


def handle_genesis_ego_spark(args: argparse.Namespace) -> None:
    """Spark the Ego engine.

    激活Ego引擎，启动认知过程。
    """
    try:
        context = getattr(args, "context", None)
        payload = {}
        if context:
            payload["context"] = context

        result = bos_call("bos://genesis/ego/spark", payload)

        if result.get("status") == "success":
            print_success("Ego engine sparked successfully")
            data = result.get("data", {})
            session_id = data.get("session_id")
            if session_id:
                print_info(f"Session ID: {session_id}")
        else:
            print_error(f"Failed to spark Ego: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_genesis_ego_sense(args: argparse.Namespace) -> None:
    """Sense through the Ego engine.

    通过Ego引擎进行感知和认知处理。
    """
    input_data = getattr(args, "input", None)

    if not input_data:
        print_error("Input is required for sense operation")
        print_info("Usage: bos genesis ego sense --input <input>")
        sys.exit(1)

    try:
        payload = {"input": input_data}
        result = bos_call("bos://genesis/ego/sense", payload)

        if result.get("status") == "success":
            print_success("Ego sense completed")
            data = result.get("data", {})
            perception = data.get("perception")
            if perception:
                print(f"  Perception: {perception}")
        else:
            print_error(f"Failed to sense through Ego: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Command handlers - Spore
# ---------------------------------------------------------------------------


def handle_genesis_spore_distill(args: argparse.Namespace) -> None:
    """Distill a Spore.

    蒸馏Spore，提取核心知识和模式。
    """
    source = getattr(args, "source", None)

    if not source:
        print_error("Source is required for spore distillation")
        print_info("Usage: bos genesis spore distill --source <source>")
        sys.exit(1)

    try:
        payload = {"source": source}
        result = bos_call("bos://genesis/spore/distill", payload)

        if result.get("status") == "success":
            print_success("Spore distilled successfully")
            data = result.get("data", {})
            spore_id = data.get("spore_id")
            if spore_id:
                print_info(f"Spore ID: {spore_id}")
            path = data.get("path")
            if path:
                print_info(f"Saved to: {path}")
        else:
            print_error(f"Failed to distill spore: {result.get('message', 'Unknown error')}")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Main dispatcher
# ---------------------------------------------------------------------------


def handle_genesis(args: argparse.Namespace) -> None:
    """Dispatch genesis subcommand."""
    cmd = args.genesis_cmd

    if cmd == "archetype":
        archetype_cmd = args.archetype_cmd
        if archetype_cmd == "list":
            handle_genesis_archetype_list(args)
        elif archetype_cmd == "distill":
            handle_genesis_archetype_distill(args)
        else:
            print_error(f"Unknown archetype subcommand: {archetype_cmd}")
            sys.exit(1)
    elif cmd == "ego":
        ego_cmd = args.ego_cmd
        if ego_cmd == "spark":
            handle_genesis_ego_spark(args)
        elif ego_cmd == "sense":
            handle_genesis_ego_sense(args)
        else:
            print_error(f"Unknown ego subcommand: {ego_cmd}")
            sys.exit(1)
    elif cmd == "spore":
        handle_genesis_spore_distill(args)
    else:
        print_error(f"Unknown genesis subcommand: {cmd}")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_genesis_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register 'bos genesis' subcommand with its sub-subcommands."""
    genesis_parser = subparsers.add_parser(
        "genesis",
        help="Genesis system management (archetype, ego, spore)",
        description=(
            "Manage the B-OS Genesis system.\n\n"
            "The Genesis system provides:\n"
            "  archetype  - Prototype management (list/distill)\n"
            "  ego        - Ego engine operations (spark/sense)\n"
            "  spore      - Spore distillation\n\n"
            "All operations require the daemon to be running."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    genesis_subparsers = genesis_parser.add_subparsers(
        dest="genesis_cmd",
        required=True,
    )

    # ------------------------------------------------------------------
    # archetype subcommand
    # ------------------------------------------------------------------
    archetype_parser = genesis_subparsers.add_parser(
        "archetype",
        help="Archetype management",
    )
    archetype_subparsers = archetype_parser.add_subparsers(
        dest="archetype_cmd",
        required=True,
    )

    # archetype list
    archetype_subparsers.add_parser(
        "list",
        help="List available archetypes",
    )

    # archetype distill
    archetype_distill_parser = archetype_subparsers.add_parser(
        "distill",
        help="Distill a new archetype from experience",
    )
    archetype_distill_parser.add_argument(
        "--source",
        required=True,
        help="Source for distillation",
    )
    archetype_distill_parser.add_argument(
        "--name",
        required=True,
        help="Name for the new archetype",
    )

    # ------------------------------------------------------------------
    # ego subcommand
    # ------------------------------------------------------------------
    ego_parser = genesis_subparsers.add_parser(
        "ego",
        help="Ego engine operations",
    )
    ego_subparsers = ego_parser.add_subparsers(
        dest="ego_cmd",
        required=True,
    )

    # ego spark
    ego_spark_parser = ego_subparsers.add_parser(
        "spark",
        help="Spark the Ego engine",
    )
    ego_spark_parser.add_argument(
        "--context",
        help="Optional context for sparking",
    )

    # ego sense
    ego_sense_parser = ego_subparsers.add_parser(
        "sense",
        help="Sense through the Ego engine",
    )
    ego_sense_parser.add_argument(
        "--input",
        required=True,
        help="Input for sense operation",
    )

    # ------------------------------------------------------------------
    # spore subcommand
    # ------------------------------------------------------------------
    spore_parser = genesis_subparsers.add_parser(
        "spore",
        help="Spore distillation",
    )
    spore_parser.add_argument(
        "--source",
        required=True,
        help="Source for spore distillation",
    )
