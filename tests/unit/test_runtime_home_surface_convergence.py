# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _assert_in_order(content: str, *snippets: str) -> None:
    cursor = -1
    for snippet in snippets:
        position = content.find(snippet, cursor + 1)
        assert position != -1, snippet
        assert position > cursor, snippet
        cursor = position


def test_root_entry_surfaces_describe_sharedbrain_as_family_host() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8").lower()
    quickstart = (PROJECT_ROOT / "QUICKSTART.md").read_text(encoding="utf-8").lower()

    assert "default research/result-home path" in readme
    assert "result-home" in quickstart
    assert "continue" in quickstart


def test_docs_hubs_continue_the_runtime_home_story() -> None:
    docs_hub = (PROJECT_ROOT / "docs/README.md").read_text(encoding="utf-8").lower()
    users_hub = (PROJECT_ROOT / "docs/01-users/README.md").read_text(
        encoding="utf-8"
    ).lower()
    active_program = (
        PROJECT_ROOT
        / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8").lower()

    assert "result-home" in docs_hub
    assert "first meaningful task" in users_hub
    assert "workspace root truth sync" in active_program
    assert "runtime-home surface convergence" in active_program


def test_root_readme_stays_on_positioning_not_command_manual() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8").lower()

    assert "family-aware runtime console" in readme
    assert "operator home" in readme
    assert "follow the canonical onboarding guide" in readme
    assert "bin/bos doctor" in readme
    assert "bin/bos task submit --intent" in readme
    assert "bin/bos pulse --follow" in readme
    assert "1.  **initialize**" not in readme
    assert "**inspect progress**" not in readme


def test_root_readme_leads_with_runtime_control_plane_before_legacy_mythology() -> None:
    readme_head = "\n".join(
        (PROJECT_ROOT / "README.md").read_text(encoding="utf-8").splitlines()[:20]
    ).lower()

    assert "trusted runtime control plane" in readme_head
    assert "operator home" in readme_head
    assert "hive consciousness" not in readme_head
    assert "digital lifeform" not in readme_head


def test_quickstart_stays_on_first_success_not_docs_hub_routing() -> None:
    quickstart = (PROJECT_ROOT / "QUICKSTART.md").read_text(encoding="utf-8").lower()

    assert "first-success cli path" in quickstart
    assert "result-home" in quickstart
    assert "docs hub" not in quickstart
    assert "recommended reading order" not in quickstart


def test_root_docs_and_first_task_share_one_first_success_chain() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    quickstart = (PROJECT_ROOT / "QUICKSTART.md").read_text(encoding="utf-8")
    first_task = (
        PROJECT_ROOT / "docs/01-users/01-getting-started/03-first-task.md"
    ).read_text(encoding="utf-8")

    _assert_in_order(
        readme,
        "bin/bos init",
        "bin/bos doctor",
        "bin/bos daemon start",
        'bin/bos task submit --intent "<goal>"',
        "bin/bos results show <task_id>",
        "bin/bos pulse --follow",
    )
    _assert_in_order(
        quickstart,
        "bin/bos init",
        "bin/bos doctor",
        "bin/bos daemon start",
        'bin/bos task submit --intent "Summarise the current repository status" --yes',
        "bin/bos results show <task_id>",
        "bin/bos pulse --follow",
    )
    _assert_in_order(
        first_task,
        "bin/bos init",
        "bin/bos doctor",
        "bin/bos daemon start",
        'bin/bos task submit --intent "echo Hello, SharedBrain!" --yes',
        "bin/bos results show <task_id>",
        "bin/bos pulse --follow",
    )


def test_help_quick_start_commands_begin_with_the_runtime_home_chain() -> None:
    from bin.bos_cli.help_cmd import QUICK_START_COMMANDS

    expected_prefix = [
        "bos init --wizard",
        "bos doctor",
        "bos daemon start",
        'bos task submit --intent "Summarise the current repository status" --yes',
        "bos task status <task_id>",
        "bos results show <task_id>",
        "bos pulse --follow",
    ]

    actual_prefix = [command for command, _description in QUICK_START_COMMANDS[:7]]
    assert actual_prefix == expected_prefix


def test_builder_surfaces_expose_first_mcp_as_the_first_growth_path() -> None:
    from bin.bos_cli.help_cmd import QUICK_START_COMMANDS

    cli_guide = (PROJECT_ROOT / "docs/01-users/03-guides/cli-guide.md").read_text(encoding="utf-8")
    packaging_guide = (
        PROJECT_ROOT / "docs/01-users/03-guides/role-ecosystem-packaging.md"
    ).read_text(encoding="utf-8")
    mcp_doc = (
        PROJECT_ROOT / "docs/02-developers/03-api/66-mcp-resources-and-prompts.md"
    ).read_text(encoding="utf-8")

    quick_start_commands = [command for command, _description in QUICK_START_COMMANDS]
    assert "bos mcp start" in quick_start_commands
    assert "bos mcp status" in quick_start_commands
    assert quick_start_commands.index("bos mcp start") < quick_start_commands.index("bos mcp status")

    assert "Builder first win: MCP bridge" in cli_guide
    _assert_in_order(
        cli_guide,
        "Builder first win: MCP bridge",
        "bos mcp start",
        "bos mcp status",
        "docs/02-developers/03-api/66-mcp-resources-and-prompts.md",
    )

    assert "First builder win" in packaging_guide
    _assert_in_order(
        packaging_guide,
        "First builder win",
        "MCP",
        "bos mcp start",
        "bos mcp status",
        "docs/02-developers/03-api/66-mcp-resources-and-prompts.md",
    )

    assert "Builder first win" in mcp_doc
