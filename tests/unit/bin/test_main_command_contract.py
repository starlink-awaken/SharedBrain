from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Main Command Contract ≡ Test
# 内涵 ≝ {Test, Main, Command, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMainCommandContract)}
# 功能 ⊢ {Test_Main, Main_Command, Command_Init}
# =============================================================================



import json
from pathlib import Path

from bin.bos_cli import main as cli_main

EXPECTED_TOP_LEVEL_COMMANDS = {
    "approval",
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
    "ecosystem",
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
    parser, _subparsers = cli_main.build_parser()

    subparsers_action = next(
        action for action in parser._actions if getattr(action, "dest", None) == "command"
    )
    registered_commands = set(subparsers_action.choices.keys())

    assert registered_commands == EXPECTED_TOP_LEVEL_COMMANDS
    assert set(type(parser)._valid_commands) == EXPECTED_TOP_LEVEL_COMMANDS


def test_build_parser_help_clarifies_command_surface_taxonomy() -> None:
    parser, _subparsers = cli_main.build_parser()

    help_text = parser.format_help()

    assert "Primary live observability stream" in help_text
    assert "Compatibility alias for bos pulse --follow" in help_text
    assert "Full-screen interactive operations dashboard" in help_text
    assert "Extension lifecycle across market, Git, and federation" in help_text
    assert "Local SynapsePlugin packaging and installation" in help_text
    assert "Manifest-backed ecosystem onboarding and diagnostics" in help_text


def test_command_descriptions_distinguish_primary_and_compatibility_surfaces() -> None:
    parser, _subparsers = cli_main.build_parser()

    subparsers_action = next(
        action for action in parser._actions if getattr(action, "dest", None) == "command"
    )
    commands = subparsers_action.choices

    assert "primary live observability surface" in commands["pulse"].description.lower()
    assert "compatibility alias for bos pulse --follow" in commands["monitor"].description.lower()
    assert "full-screen interactive control center" in commands["dashboard"].description.lower()
    assert "market, git, and federation" in commands["ext"].description.lower()
    assert "local synapseplugin packaging and installation" in commands["plugin"].description.lower()
    assert "manifest-backed ecosystem onboarding and diagnostics" in commands["ecosystem"].description.lower()


def test_cli_capability_baseline_matches_command_contract() -> None:
    baseline_path = (
        Path(__file__).resolve().parents[3]
        / "docs"
        / "04-releases"
        / "_truth"
        / "cli-capability-baseline.json"
    )
    payload = json.loads(baseline_path.read_text(encoding="utf-8"))
    baseline_commands = set(payload["command_contract"]["top_level_commands"])
    assert baseline_commands == EXPECTED_TOP_LEVEL_COMMANDS
