"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Guard script helper reproducibility and generated artifact hygiene.
---
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _has_frontmatter(path: Path) -> bool:
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines and lines[0].startswith("#!"):
        lines = lines[1:]
    return len(lines) >= 2 and lines[0] == "# ---"


def test_new_script_helpers_have_frontmatter() -> None:
    """New script helpers must carry B-OS frontmatter even outside runtime organs."""
    helper_paths = [
        ROOT / "scripts" / "autonomous_planner.py",
        ROOT / "scripts" / "migrate_timestamps.py",
        ROOT / "scripts" / "personal_ingest" / "tracker.py",
    ]

    missing = [path.as_posix() for path in helper_paths if not _has_frontmatter(path)]

    assert not missing, "Script helpers missing YAML frontmatter: " + ", ".join(missing)


def test_personal_ingest_pipeline_imports_tracker_without_sys_path_mutation() -> None:
    """The pipeline must not require sys.path mutation to load its tracker helper."""
    source = (ROOT / "scripts" / "personal_ingest" / "run_pipeline.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert "from scripts.personal_ingest.tracker import" not in source
    assert "from .tracker import get_changed_files, mark_synced" in source


def test_personal_ingest_pipeline_uses_current_python_for_child_scripts() -> None:
    """Child parser subprocesses must run with the active virtualenv interpreter."""
    source = (ROOT / "scripts" / "personal_ingest" / "run_pipeline.py").read_text(
        encoding="utf-8"
    )

    assert '["python3",' not in source
    assert "[sys.executable," in source


def test_generated_runtime_artifacts_are_gitignored() -> None:
    """Runtime trackers and planner outputs must not appear as untracked review noise."""
    artifacts = [
        "data/personal_ingest/sync_tracker.json",
        "data/planning_results/last_result.json",
    ]

    missed = []
    for artifact in artifacts:
        result = subprocess.run(
            ["git", "check-ignore", "--quiet", artifact],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            missed.append(artifact)

    assert not missed, "Generated runtime artifacts must be ignored: " + ", ".join(missed)


def test_root_does_not_contain_pip_install_transcript_artifacts() -> None:
    """Root should not contain accidental shell redirection files from package installs."""
    transcript_artifacts = [
        path
        for path in ROOT.iterdir()
        if path.is_file()
        and path.name.startswith("=")
        and "Collecting " in path.read_text(encoding="utf-8", errors="ignore")
    ]

    assert not transcript_artifacts, (
        "Remove accidental pip transcript artifacts from the repository root: "
        + ", ".join(path.name for path in transcript_artifacts)
    )


def test_unregistered_experimental_script_packages_are_gitignored() -> None:
    """Regenerated experiments need a governance decision before entering source control."""
    result = subprocess.run(
        ["git", "check-ignore", "--quiet", "scripts/dgenesis/test_bridge.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0


def test_autonomous_planner_does_not_reference_unregistered_dgenesis_package() -> None:
    """Root cleanup must not leave script entrypoints pointing at removed experiments."""
    source = (ROOT / "scripts" / "autonomous_planner.py").read_text(encoding="utf-8")

    assert "scripts.dgenesis" not in source
    assert '"evolve"' not in source
