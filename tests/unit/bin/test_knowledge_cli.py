"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: bin/AGENTS.md
Layer: L3
Summary: Regression guards for the `bos knowledge` CLI group.
---
"""

from __future__ import annotations

import argparse
import importlib


def test_knowledge_parser_registers_stats_subcommand() -> None:
    knowledge = importlib.import_module("bin.bos_cli.knowledge")

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    knowledge.register_knowledge_parser(subparsers)

    args = parser.parse_args(["knowledge", "stats"])
    assert args.command == "knowledge"
    assert args.knowledge_cmd == "stats"
    assert args.func is knowledge.handle_knowledge_stats
