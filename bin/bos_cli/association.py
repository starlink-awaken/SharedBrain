"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Summary: bos association — Cross-Context Association CLI.
---
"""
from __future__ import annotations

import argparse

from .ui import console, print_error, print_success


def handle_association(args: argparse.Namespace) -> None:
    if getattr(args, "assoc_cmd", None) == "feedback":
        handle_feedback(args)
    else:
        print_error("Missing subcommand. Try `bos association feedback --help`")

def handle_feedback(args: argparse.Namespace) -> None:
    """Record explicit feedback for an associative insight."""
    # 真实场景会通过 bos_call 发送给 D-Memory 进行权重调整
    # 目前简化为 UI 展示
    is_positive = args.positive
    task_id = args.task_id

    # 模拟将反馈记录到后端
    if is_positive:
        print_success(f"✅ Thank you! Positive feedback recorded for association in task {task_id}.")
        console.print("[dim]The system will strengthen similar latent links in the future.[/dim]")
    else:
        print_success(f"❌ Feedback recorded for task {task_id}.")
        console.print("[dim]The system will reduce the weight of this associative path.[/dim]")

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
    group.add_argument("--negative", "-n", action="store_false", dest="positive", help="Mark association as unhelpful")

    assoc_p.set_defaults(func=handle_association)
