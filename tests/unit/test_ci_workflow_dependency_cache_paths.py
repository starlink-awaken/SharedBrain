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


def _load_workflow(workflow_name: str) -> dict[str, object]:
    return yaml.safe_load((WORKFLOW_DIR / workflow_name).read_text(encoding="utf-8")) or {}


def _job_run_commands(workflow_name: str, job_name: str) -> list[str]:
    workflow = _load_workflow(workflow_name)
    jobs = workflow.get("jobs", {})
    job = jobs[job_name]
    return [
        step["run"]
        for step in job.get("steps", [])
        if isinstance(step, dict) and isinstance(step.get("run"), str)
    ]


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


def test_doc_alignment_workflows_install_repo_requirements() -> None:
    doc_sync_runs = "\n".join(_job_run_commands("doc-sync.yml", "doc-sync-check"))
    doc_alignment_runs = "\n".join(
        _job_run_commands("doc-alignment-verify.yml", "verify-doc-alignment")
    )

    assert "pip install -r requirements.txt -r requirements-dev.txt" in doc_sync_runs
    assert "pip install -r requirements.txt -r requirements-dev.txt" in doc_alignment_runs


def test_doc_alignment_verify_workflow_uses_real_docs_alignment_cli() -> None:
    workflow_text = (WORKFLOW_DIR / "doc-alignment-verify.yml").read_text(encoding="utf-8")
    assert "python -m docs.tools.cli" not in workflow_text
    assert "python -m bin.devtools.docs_alignment.cli" in workflow_text
    assert "--skip-tests" not in workflow_text


def test_architecture_governance_repo_cli_jobs_install_repo_requirements() -> None:
    technical_debt_runs = "\n".join(
        _job_run_commands("architecture-governance.yml", "technical-debt-report")
    )
    adr_validation_runs = "\n".join(_job_run_commands("architecture-governance.yml", "adr-validation"))
    governance_summary_runs = "\n".join(
        _job_run_commands("architecture-governance.yml", "governance-summary")
    )

    assert "pip install -r requirements.txt -r requirements-dev.txt" in technical_debt_runs
    assert "pip install -r requirements.txt -r requirements-dev.txt" in adr_validation_runs
    assert "pip install -r requirements.txt -r requirements-dev.txt" in governance_summary_runs


def test_authority_audit_job_installs_repo_requirements() -> None:
    authority_audit_runs = "\n".join(_job_run_commands("authority-audit.yml", "authority-audit"))

    assert "pip install -r requirements.txt -r requirements-dev.txt" in authority_audit_runs


def test_authority_audit_workflow_uses_current_auditor_entrypoint() -> None:
    workflow_text = (WORKFLOW_DIR / "authority-audit.yml").read_text(encoding="utf-8")

    assert "bin/devtools/authority_audit.py" not in workflow_text
    assert "bin/devtools/governance/auditors/authority_auditor.py" in workflow_text
    assert "--format json > audit_result.json" not in workflow_text


def test_docs_quality_gate_uses_supported_upload_artifact_action() -> None:
    workflow_text = (WORKFLOW_DIR / "docs-quality-gate.yml").read_text(encoding="utf-8")

    assert "actions/upload-artifact@v3" not in workflow_text
    assert "actions/upload-artifact@v4" in workflow_text


def test_docs_deploy_skips_pages_deploy_when_repository_has_no_pages() -> None:
    workflow = _load_workflow("docs-deploy.yml")
    deploy_job = workflow["jobs"]["deploy"]

    assert deploy_job.get("if") == "${{ github.event.repository.has_pages == true }}"
