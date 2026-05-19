from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Summary: bos association — Cross-Context Association CLI.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Association ≡ Module
# 内涵 ≝ {Association}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Association)}
# 功能 ⊢ {Init_Association, Execute_Association, Validate_Association}
# =============================================================================



import argparse

from .api_client import DaemonConnectionError, bos_call
from .ui import console, print_error, print_success


def handle_association(args: argparse.Namespace) -> None:
    if getattr(args, "assoc_cmd", None) == "feedback":
        handle_feedback(args)
    else:
        print_error("Missing subcommand. Try `bos association feedback --help`")


def handle_feedback(args: argparse.Namespace) -> None:
    """Record explicit feedback for an associative insight."""
    is_positive = args.positive
    task_id = args.task_id

    # [RFC-031] 发送真实的反馈记录到经济域声誉账本
    try:
        res = bos_call(
            "bos://economy/reputation/feedback",
            {
                "node_id": task_id,
                "is_positive": is_positive,
            },  # 这里用 task_id 作为 node_id 占位，真实中可能是被联想的那个 Agent 的 ID
        )
        if res.get("status") == "success":
            new_rep = res.get("new_reputation", 0.5)
            if is_positive:
                print_success(
                    f"✅ Thank you! Positive feedback recorded for {task_id}. (New Reputation: {new_rep:.3f})"
                )
                console.print(
                    "[dim]The system will strengthen similar latent links in the future.[/dim]"
                )
            else:
                print_success(
                    f"❌ Feedback recorded for {task_id}. (New Reputation: {new_rep:.3f})"
                )
                console.print(
                    "[dim]The system will reduce the weight of this associative path.[/dim]"
                )
        else:
            print_error(f"Failed to record feedback: {res.get('message')}")
    except DaemonConnectionError as exc:
        print_error(str(exc))


def register_association_parser(subparsers: argparse._SubParsersAction) -> None:
    assoc_p = subparsers.add_parser(
        "association",
        help="Manage Cross-Context Associations (RFC-030)",
    )
    assoc_sub = assoc_p.add_subparsers(dest="assoc_cmd", help="Association commands")

    fb_p = assoc_sub.add_parser("feedback", help="Provide feedback on a recent association")
    fb_p.add_argument("--task-id", required=True, help="Task ID where the association occurred")
    group = fb_p.add_mutually_exclusive_group(required=True)
    group.add_argument("--positive", "-p", action="store_true", help="Mark association as helpful")
    group.add_argument(
        "--negative",
        "-n",
        action="store_false",
        dest="positive",
        help="Mark association as unhelpful",
    )

    assoc_p.set_defaults(func=handle_association)
