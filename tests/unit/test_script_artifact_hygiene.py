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


def test_workflow_modules_have_frontmatter() -> None:
    """Canonical workflow modules must carry B-OS frontmatter before source control."""
    workflow_root = ROOT / "workflows"
    if not workflow_root.exists():
        return

    missing = [
        path.as_posix()
        for path in workflow_root.rglob("*.py")
        if "__pycache__" not in path.parts and not _has_frontmatter(path)
    ]

    assert not missing, "Workflow modules missing YAML frontmatter: " + ", ".join(missing)


def test_personal_ingest_pipeline_imports_tracker_without_sys_path_mutation() -> None:
    """The pipeline must not require sys.path mutation to load its tracker helper."""
    source = (ROOT / "scripts" / "personal_ingest" / "run_pipeline.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert "from scripts.personal_ingest.tracker import" not in source
    assert "from .tracker import get_changed_files, mark_synced" in source


def test_script_workflow_compat_modules_delegate_to_workflows() -> None:
    """Migrated script packages should be compatibility facades over workflows."""
    import importlib

    public_bindings = [
        ("scripts.perception.fact_injector", "workflows.perception.fact_injector", "inject_facts"),
        ("scripts.perception.run_perception", "workflows.perception.run_perception", "run_perceive"),
        ("scripts.perception.scrape", "workflows.perception.scrape", "scrape_url"),
        ("scripts.perception.search", "workflows.perception.search", "web_search"),
        ("scripts.reflection.bridge", "workflows.reflection.bridge", "run_reflect"),
        ("scripts.planner_state", "workflows.planner_state", "get_resume_state"),
    ]

    offenders = []
    for script_module_name, workflow_module_name, binding_name in public_bindings:
        script_module = importlib.import_module(script_module_name)
        workflow_module = importlib.import_module(workflow_module_name)
        if getattr(script_module, binding_name) is not getattr(workflow_module, binding_name):
            offenders.append(f"{script_module_name}.{binding_name}")

    assert not offenders, "Script compatibility modules must delegate to workflows: " + ", ".join(offenders)


def test_script_scenario_modules_delegate_to_workflows() -> None:
    """Migrated scenario scripts should be facades over canonical workflows."""
    import importlib

    public_bindings = [
        ("scripts.scenario2.apply_weighted_merge", "workflows.scenario2.apply_weighted_merge", "load_and_weight"),
        ("scripts.scenario2.apply_weighted_merge", "workflows.scenario2.apply_weighted_merge", "apply_weights"),
        ("scripts.scenario2.detect_conflicts", "workflows.scenario2.detect_conflicts", "get_all_conflicts"),
        ("scripts.scenario2.inject_personal_conflicts", "workflows.scenario2.inject_personal_conflicts", "inject_conflicts"),
        ("scripts.scenario2.recall_verification", "workflows.scenario2.recall_verification", "run_verification"),
        ("scripts.scenario2.run_council_deliberation", "workflows.scenario2.run_council_deliberation", "run_deterministic_council"),
        ("scripts.scenario2.run_pipeline", "workflows.scenario2.run_pipeline", "phase1_inject"),
        ("scripts.scenario3.insight_generator", "workflows.scenario3.insight_generator", "analyze_facts"),
        ("scripts.scenario3.knowledge_retriever", "workflows.scenario3.knowledge_retriever", "retrieve"),
        ("scripts.scenario3.task_decomposer", "workflows.scenario3.task_decomposer", "decompose"),
        ("scripts.scenario3.run_pipeline", "workflows.scenario3.run_pipeline", "phase1_decompose"),
    ]

    offenders = []
    for script_module_name, workflow_module_name, binding_name in public_bindings:
        script_module = importlib.import_module(script_module_name)
        workflow_module = importlib.import_module(workflow_module_name)
        if getattr(script_module, binding_name) is not getattr(workflow_module, binding_name):
            offenders.append(f"{script_module_name}.{binding_name}")

    assert not offenders, "Scenario script modules must delegate to workflows: " + ", ".join(offenders)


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
    import importlib

    planner = importlib.import_module("scripts.autonomous_planner")

    assert "evolve" not in planner.DEFAULT_PIPELINE_STEPS
    assert "evolve" not in planner.FULL_PIPELINE_STEPS
    assert planner.STEPS["evolve"].get("enabled") is False
