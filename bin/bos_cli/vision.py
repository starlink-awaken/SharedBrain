from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: bos vision — Strategic goal submission.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Vision ≡ Module
# 内涵 ≝ {Vision}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Vision)}
# 功能 ⊢ {Init_Vision, Execute_Vision, Validate_Vision}
# =============================================================================



import argparse
import sys


def register_vision_parser(subparsers: argparse._SubParsersAction) -> None:
    vision_parser = subparsers.add_parser(
        "vision",
        help="Submit a high-level goal to the swarm (Apex Evolution)",
        description="Submit a strategic vision to the B-OS mesh for autonomous decomposition and execution.",
    )
    vision_parser.add_argument("objective", help="The strategic goal or objective")


def handle_vision(args: argparse.Namespace) -> None:
    """Submit a high-level vision to the swarm."""
    from .api_client import DaemonConnectionError, bos_call
    from .ui import print_error, print_info

    try:
        result = bos_call("bos://execution/vision/submit", {"objective": args.objective})
        if result.get("status") == "success":
            print_info(f"✅ Vision submitted successfully. Task ID: {result.get('task_id')}")
        else:
            from .ui import print_error_payload

            print_error_payload(result, "Failed to submit vision")
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start — then retry bos vision '<objective>'")
        sys.exit(1)
