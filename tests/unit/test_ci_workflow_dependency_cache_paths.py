# ---
# domain: D-Governance
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOW_DIR = REPO_ROOT / ".github" / "workflows"


def _iter_pip_cached_setup_steps() -> list[tuple[str, str, str, dict[str, object]]]:
    steps: list[tuple[str, str, str, dict[str, object]]] = []
    for workflow_path in sorted(WORKFLOW_DIR.glob("*.yml")):
        workflow = yaml.safe_load(workflow_path.read_text(encoding="utf-8")) or {}
        jobs = workflow.get("jobs", {})
        for job_name, job in jobs.items():
            for index, step in enumerate(job.get("steps", [])):
                if not isinstance(step, dict):
                    continue
                uses = step.get("uses")
                if not isinstance(uses, str) or not uses.startswith("actions/setup-python@"):
                    continue
                with_block = step.get("with")
                if not isinstance(with_block, dict) or with_block.get("cache") != "pip":
                    continue
                step_name = step.get("name")
                if not isinstance(step_name, str) or not step_name.strip():
                    step_name = f"step-{index}"
                steps.append((workflow_path.name, str(job_name), step_name, with_block))
    return steps


def test_setup_python_pip_cache_uses_explicit_dependency_paths() -> None:
    violations: list[str] = []
    for workflow_name, job_name, step_name, with_block in _iter_pip_cached_setup_steps():
        dependency_path = with_block.get("cache-dependency-path")
        if not isinstance(dependency_path, str) or not dependency_path.strip():
            violations.append(f"{workflow_name}::{job_name}::{step_name} missing cache-dependency-path")
            continue
        if "**" in dependency_path:
            violations.append(
                f"{workflow_name}::{job_name}::{step_name} uses recursive cache-dependency-path"
            )

    assert not violations, "\n".join(violations)


def test_regression_workflow_cache_key_avoids_recursive_hashfiles() -> None:
    regression_workflow = (WORKFLOW_DIR / "regression.yml").read_text(encoding="utf-8")
    assert "**/requirements*.txt" not in regression_workflow
    assert "**/pyproject.toml" not in regression_workflow


def test_regression_workflow_avoids_root_editable_install() -> None:
    regression_workflow = (WORKFLOW_DIR / "regression.yml").read_text(encoding="utf-8")
    assert "pip install -e ." not in regression_workflow
