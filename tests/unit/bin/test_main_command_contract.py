"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Regression guard for the top-level bos_cli command contract.
Authority: bin/AGENTS.md
---
"""

from __future__ import annotations

from bin.bos_cli import main as cli_main

EXPECTED_TOP_LEVEL_COMMANDS = {
    "ask",
    "assistant",
    "association",
    "call",
    "committee",
    "conductor",
    "daemon",
    "dashboard",
    "dev",
    "doctor",
    "economy",
    "execution",
    "ext",
    "federation",
    "gateway",
    "genesis",
    "governance",
    "harness",
    "harvest",
    "health",
    "help",
    "immunity",
    "init",
    "knowledge",
    "learn",
    "logos",
    "mcp",
    "memory",
    "migrate",
    "monitor",
    "monitoring",
    "plugin",
    "possess",
    "pulse",
    "results",
    "roles",
    "status",
    "swarm",
    "task",
    "tenant",
    "unpossess",
    "version",
    "vision",
    "workflow",
    "xai",
    "heal",
}


def test_build_parser_exposes_stable_top_level_command_contract() -> None:
    parser = cli_main.build_parser()

    subparsers_action = next(
        action for action in parser._actions if getattr(action, "dest", None) == "command"
    )
    registered_commands = set(subparsers_action.choices.keys())

    assert registered_commands == EXPECTED_TOP_LEVEL_COMMANDS
    assert set(type(parser)._valid_commands) == EXPECTED_TOP_LEVEL_COMMANDS
