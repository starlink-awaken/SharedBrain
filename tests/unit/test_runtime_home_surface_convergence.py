# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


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


def test_quickstart_stays_on_first_success_not_docs_hub_routing() -> None:
    quickstart = (PROJECT_ROOT / "QUICKSTART.md").read_text(encoding="utf-8").lower()

    assert "first-success cli path" in quickstart
    assert "result-home" in quickstart
    assert "docs hub" not in quickstart
    assert "recommended reading order" not in quickstart
