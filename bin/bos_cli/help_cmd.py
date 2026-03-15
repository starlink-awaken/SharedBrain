"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: bos help — Contextual help system.
---
"""
from __future__ import annotations

import argparse


def register_help_parser(subparsers: argparse._SubParsersAction) -> None:
    help_parser = subparsers.add_parser("help", help="Show detailed help for a command")
    help_parser.add_argument("topic", nargs="?", help="Command to show help for")

def handle_help(parser: argparse.ArgumentParser, subparsers: argparse._SubParsersAction, args: argparse.Namespace) -> int:
    from .ui import print_error
    if args.topic:
        if args.topic in subparsers.choices:
            subparsers.choices[args.topic].print_help()
        else:
            print_error(f"Unknown command: {args.topic}")
            return 1
    else:
        parser.print_help()
    return 0
