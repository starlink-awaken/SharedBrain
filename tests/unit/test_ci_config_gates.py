# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
"""CI configuration gate tests.

Validates that pyproject.toml quality gates and CI workflow settings
meet the minimum thresholds required for an infrastructure project.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PYPROJECT = ROOT / "pyproject.toml"
CI_YML = ROOT / ".github" / "workflows" / "ci.yml"
WORKFLOWS_DIR = ROOT / ".github" / "workflows"
ARCHITECTURE_GOVERNANCE_YML = WORKFLOWS_DIR / "architecture-governance.yml"
AUTHORITY_AUDIT_YML = WORKFLOWS_DIR / "authority-audit.yml"
DOC_ALIGNMENT_VERIFY_YML = WORKFLOWS_DIR / "doc-alignment-verify.yml"
DOC_SYNC_YML = WORKFLOWS_DIR / "doc-sync.yml"
LAYER_VALIDATION_YML = WORKFLOWS_DIR / "layer-validation.yml"
REGRESSION_YML = WORKFLOWS_DIR / "regression.yml"
TEST_COVERAGE_YML = WORKFLOWS_DIR / "test-coverage.yml"
BASE_REQUIREMENTS = ROOT / "requirements" / "base.txt"


def _load_pyproject() -> dict:
    return tomllib.loads(PYPROJECT.read_text())


def _load_workflow(path: Path) -> dict:
    return yaml.safe_load(path.read_text())


def _installs_base_requirements(step: dict) -> bool:
    return "pip install -r requirements/base.txt" in step.get("run", "")


def _setup_python_version(job: dict) -> str | None:
    for step in job.get("steps", []):
        if step.get("uses") in {"actions/setup-python@v4", "actions/setup-python@v5"}:
            return step.get("with", {}).get("python-version")
    return None


# ── Coverage gate ───────────────────────────────────────────────────


def test_coverage_fail_under_at_least_70() -> None:
    cfg = _load_pyproject()
    fail_under = cfg["tool"]["coverage"]["report"]["fail_under"]
    assert fail_under >= 70, (
        f"Coverage fail_under is {fail_under}; infrastructure projects require >= 70"
    )


# ── MyPy strict overrides ──────────────────────────────────────────


def test_mypy_strict_for_syscall_modules() -> None:
    cfg = _load_pyproject()
    overrides = cfg["tool"]["mypy"]["overrides"]
    syscall_strict = any(
        ovr.get("strict") is True
        and any(
            "nucleus.Z_Microkernel.syscall" in m
            for m in (
                ovr.get("module")
                if isinstance(ovr.get("module"), list)
                else [ovr.get("module", "")]
            )
        )
        for ovr in overrides
    )
    assert syscall_strict, (
        "nucleus.Z_Microkernel.syscall.* must have strict = true in mypy overrides"
    )


def test_mypy_strict_for_interface_contracts() -> None:
    cfg = _load_pyproject()
    overrides = cfg["tool"]["mypy"]["overrides"]
    contracts_strict = any(
        ovr.get("strict") is True
        and any(
            "nucleus.interfaces.contracts" in m
            for m in (
                ovr.get("module")
                if isinstance(ovr.get("module"), list)
                else [ovr.get("module", "")]
            )
        )
        for ovr in overrides
    )
    assert contracts_strict, (
        "nucleus.interfaces.contracts.* must have strict = true in mypy overrides"
    )


def test_mypy_warn_return_any_enabled() -> None:
    cfg = _load_pyproject()
    assert cfg["tool"]["mypy"].get("warn_return_any") is True, "mypy warn_return_any must be true"


def test_mypy_warn_unused_configs_enabled() -> None:
    cfg = _load_pyproject()
    assert cfg["tool"]["mypy"].get("warn_unused_configs") is True, (
        "mypy warn_unused_configs must be true"
    )


# ── CI workflow: type-check must block merges ───────────────────────


def test_ci_typecheck_does_not_continue_on_error() -> None:
    """The mypy step in ci.yml must NOT have continue-on-error: true."""
    if not CI_YML.exists():
        return  # No CI workflow — nothing to assert

    ci = yaml.safe_load(CI_YML.read_text())
    jobs = ci.get("jobs", {})
    for job_name, job_def in jobs.items():
        for step in job_def.get("steps", []):
            step_name = step.get("name", "")
            if "type check" in step_name.lower() or "mypy" in step_name.lower():
                coe = step.get("continue-on-error", False)
                assert coe is not True, (
                    f"Job '{job_name}' step '{step_name}' has continue-on-error: true — "
                    "type failures must block merges"
                )


def test_setup_python_pip_cache_uses_explicit_dependency_paths() -> None:
    """Pip caching must not recurse through the repo and symlink loops."""
    workflow_paths = sorted(WORKFLOWS_DIR.glob("*.yml"))
    missing_dependency_paths: list[str] = []

    for workflow_path in workflow_paths:
        text = workflow_path.read_text()
        setup_python_blocks = re.findall(
            r"(^[ \t]*-[ \t]+(?:name:.*\n[ \t]+)?uses:[ \t]*actions/setup-python@v5.*?)(?=^[ \t]*-[ \t]+(?:name|uses):|\Z)",
            text,
            flags=re.MULTILINE | re.DOTALL,
        )
        for index, block in enumerate(setup_python_blocks, start=1):
            if re.search(r"cache:\s*[\"']pip[\"']", block) and "cache-dependency-path:" not in block:
                missing_dependency_paths.append(f"{workflow_path.name}:setup-python-{index}")

    assert missing_dependency_paths == [], (
        "setup-python pip caching must set cache-dependency-path to avoid symlink-loop scans: "
        + ", ".join(missing_dependency_paths)
    )


def test_regression_workflow_avoids_editable_install_from_repo_root() -> None:
    """Editable installs currently fail because the repo is not packaged as a flat setuptools project."""
    assert "pip install -e ." not in REGRESSION_YML.read_text(), (
        "regression.yml must avoid editable installs from the repo root; install requirements explicitly"
    )


def test_architecture_governance_cli_jobs_install_python_dependencies_first() -> None:
    """Jobs running governance.py must install Python dependencies before invoking the CLI."""
    workflow = _load_workflow(ARCHITECTURE_GOVERNANCE_YML)
    missing_install_steps: list[str] = []

    for job_name, job_def in workflow.get("jobs", {}).items():
        steps = job_def.get("steps", [])
        for index, step in enumerate(steps):
            if "governance.py" not in step.get("run", ""):
                continue
            prior_steps = steps[:index]
            has_dependency_install = any("pip install" in prior_step.get("run", "") for prior_step in prior_steps)
            if not has_dependency_install:
                missing_install_steps.append(job_name)
                break

    assert missing_install_steps == [], (
        "architecture-governance jobs invoking governance.py must install dependencies first: "
        + ", ".join(missing_install_steps)
    )


def test_base_requirements_use_python_frontmatter_package() -> None:
    """Base requirements must depend on the published python-frontmatter package."""
    requirement_lines = [
        line.strip()
        for line in BASE_REQUIREMENTS.read_text().splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]

    assert any(line.startswith("python-frontmatter") for line in requirement_lines), (
        "requirements/base.txt must install python-frontmatter explicitly"
    )
    assert not any(line.startswith("frontmatter") for line in requirement_lines), (
        "requirements/base.txt must not reference the unpublished frontmatter package name"
    )


def test_authority_audit_workflow_references_existing_cli_script() -> None:
    """Authority audit workflow commands must point at a real CLI entrypoint."""
    workflow_text = AUTHORITY_AUDIT_YML.read_text()
    script_paths = re.findall(r"python3?\s+(bin/\S*authority_audit\w*\.py)", workflow_text)

    assert script_paths, "authority-audit workflow must invoke an authority audit CLI script"
    missing_paths = [script_path for script_path in script_paths if not (ROOT / script_path).exists()]
    assert missing_paths == [], (
        "authority-audit workflow references missing CLI script paths: " + ", ".join(missing_paths)
    )


def test_authority_audit_workflow_installs_click_before_running_cli() -> None:
    """Authority audit workflow must install click before invoking the CLI."""
    workflow = _load_workflow(AUTHORITY_AUDIT_YML)
    steps = workflow["jobs"]["audit"]["steps"]
    run_indexes = [
        index for index, step in enumerate(steps) if "authority_audit" in step.get("run", "")
    ]

    assert run_indexes, "authority-audit workflow must invoke the authority audit CLI"
    prior_steps = steps[: run_indexes[0]]
    assert any("pip install" in step.get("run", "") and "click" in step.get("run", "") for step in prior_steps), (
        "authority-audit workflow must install click before running authority_auditor.py"
    )


def test_architecture_governance_adr_validation_installs_pyyaml() -> None:
    """ADR validation depends on governance tooling that imports yaml."""
    workflow = _load_workflow(ARCHITECTURE_GOVERNANCE_YML)
    adr_steps = workflow["jobs"]["adr-validation"]["steps"]
    install_step = next(
        (step for step in adr_steps if "install" in step.get("name", "").lower()),
        None,
    )

    assert install_step is not None, "adr-validation must define an install step"
    assert _installs_base_requirements(install_step) or "pyyaml" in install_step.get("run", ""), (
        "adr-validation install step must include pyyaml for governance tooling"
    )


def test_architecture_governance_adr_validation_installs_httpx() -> None:
    """Voice-session anchor tests import llm_registry, which depends on httpx."""
    workflow = _load_workflow(ARCHITECTURE_GOVERNANCE_YML)
    adr_steps = workflow["jobs"]["adr-validation"]["steps"]
    install_step = next(
        (step for step in adr_steps if "install" in step.get("name", "").lower()),
        None,
    )

    assert install_step is not None, "adr-validation must define an install step"
    assert "httpx" in install_step.get("run", ""), (
        "adr-validation install step must include httpx for voice-session anchor imports"
    )


def test_architecture_governance_adr_validation_installs_pydantic() -> None:
    """Voice-session anchor imports traverse bos_uri, which depends on pydantic."""
    workflow = _load_workflow(ARCHITECTURE_GOVERNANCE_YML)
    adr_steps = workflow["jobs"]["adr-validation"]["steps"]
    install_step = next(
        (step for step in adr_steps if "install" in step.get("name", "").lower()),
        None,
    )

    assert install_step is not None, "adr-validation must define an install step"
    assert _installs_base_requirements(install_step) or "pydantic" in install_step.get("run", ""), (
        "adr-validation install step must include pydantic for bos_uri imports"
    )


def test_architecture_governance_adr_validation_installs_fastapi() -> None:
    """Dashboard voice-session anchor imports bos_web_dashboard, which exits without fastapi."""
    workflow = _load_workflow(ARCHITECTURE_GOVERNANCE_YML)
    adr_steps = workflow["jobs"]["adr-validation"]["steps"]
    install_step = next(
        (step for step in adr_steps if "install" in step.get("name", "").lower()),
        None,
    )

    assert install_step is not None, "adr-validation must define an install step"
    assert _installs_base_requirements(install_step) or "fastapi" in install_step.get("run", ""), (
        "adr-validation install step must include fastapi for dashboard anchor imports"
    )


def test_architecture_governance_adr_validation_installs_base_requirements() -> None:
    """ADR anchor tests import runtime modules that rely on the shared base dependency set."""
    workflow = _load_workflow(ARCHITECTURE_GOVERNANCE_YML)
    adr_steps = workflow["jobs"]["adr-validation"]["steps"]
    install_step = next(
        (step for step in adr_steps if "install" in step.get("name", "").lower()),
        None,
    )

    assert install_step is not None, "adr-validation must define an install step"
    assert _installs_base_requirements(install_step), (
        "adr-validation install step must install requirements/base.txt before running runtime anchors"
    )


def test_layer_validation_workflow_uses_python_313_or_newer() -> None:
    """Layer validation imports project modules that require Python 3.13+ syntax."""
    workflow = _load_workflow(LAYER_VALIDATION_YML)
    setup_step = next(
        step for step in workflow["jobs"]["validate-layers"]["steps"] if step.get("uses") == "actions/setup-python@v4"
    )
    python_version = setup_step["with"]["python-version"]

    assert python_version in {"3.13", "3.14"}, (
        "layer-validation workflow must run on Python 3.13+ to parse current runtime syntax"
    )


def test_test_coverage_workflow_uses_python_313_or_newer() -> None:
    """Coverage workflow jobs import project code and must run on Python 3.13+ syntax."""
    workflow = _load_workflow(TEST_COVERAGE_YML)

    for job_name in ("test", "benchmark", "lint"):
        python_version = _setup_python_version(workflow["jobs"][job_name])
        assert python_version in {"3.13", "3.14"}, (
            f"test-coverage job '{job_name}' must use Python 3.13+ for current runtime syntax"
        )


def test_ci_runtime_jobs_use_python_313_or_newer() -> None:
    """CI jobs that import runtime modules must not stay on Python 3.11."""
    workflow = _load_workflow(CI_YML)

    for job_name in ("membrane-validation", "governance-health-check"):
        python_version = _setup_python_version(workflow["jobs"][job_name])
        assert python_version in {"3.13", "3.14"}, (
            f"ci job '{job_name}' must use Python 3.13+ for current runtime syntax"
        )


def test_ci_governance_health_check_mypy_targets_python_313() -> None:
    """Governance mypy gate should parse the same Python version the repo targets."""
    workflow = _load_workflow(CI_YML)
    mypy_step = next(
        step for step in workflow["jobs"]["governance-health-check"]["steps"] if "mypy" in step.get("name", "").lower()
    )

    assert "--python-version=3.13" in mypy_step.get("run", ""), (
        "governance-health-check mypy gate must target Python 3.13"
    )


def test_layer_validation_workflow_installs_base_requirements() -> None:
    """Layer validation imports runtime modules and needs the base dependency set."""
    workflow = _load_workflow(LAYER_VALIDATION_YML)
    steps = workflow["jobs"]["validate-layers"]["steps"]
    validate_index = next(
        index for index, step in enumerate(steps) if "validate architecture layers" in step.get("name", "").lower()
    )
    prior_steps = steps[:validate_index]

    assert any("pip install -r requirements/base.txt" in step.get("run", "") for step in prior_steps), (
        "layer-validation workflow must install requirements/base.txt before running validate_layer_isolation.py"
    )


def test_authority_audit_workflow_captures_json_before_failing_gate() -> None:
    """Authority audit JSON export must not fail-fast when findings make the CLI exit nonzero."""
    workflow = _load_workflow(AUTHORITY_AUDIT_YML)
    run_step = next(step for step in workflow["jobs"]["audit"]["steps"] if step.get("name") == "Run Authority Audit")
    script = run_step.get("run", "")

    assert "set +e" in script, "authority-audit JSON export step must tolerate nonzero findings"
    assert "GITHUB_OUTPUT" in script, "authority-audit JSON export step must persist the CLI exit code"
    assert "--format json > audit_result.json" in script, (
        "authority-audit JSON export step must still write audit_result.json"
    )


def test_doc_sync_workflow_installs_click_for_docs_alignment_cli() -> None:
    """doc-sync workflow imports the docs_alignment package, which depends on click."""
    workflow = _load_workflow(DOC_SYNC_YML)
    steps = workflow["jobs"]["doc-sync-check"]["steps"]
    run_index = next(
        index for index, step in enumerate(steps) if "bin.devtools.docs_alignment.cli" in step.get("run", "")
    )
    prior_steps = steps[:run_index]

    assert any("pip install" in step.get("run", "") and "click" in step.get("run", "") for step in prior_steps), (
        "doc-sync workflow must install click before running the docs alignment CLI"
    )


def test_doc_sync_workflow_uses_docs_alignment_baseline_gate() -> None:
    """doc-sync should tolerate current docs debt while still blocking regressions."""
    workflow = _load_workflow(DOC_SYNC_YML)
    job = workflow["jobs"]["doc-sync-check"]
    env = job.get("env", {})
    run_step = next(step for step in job["steps"] if step.get("name") == "Run doc alignment check")
    gate_step = next(step for step in job["steps"] if step.get("name") == "Check alignment rate")

    assert env.get("DOC_ALIGNMENT_MIN_RATE") == "90.0"
    assert env.get("DOC_ALIGNMENT_TYPE_B_BASELINE") == "24"
    assert "set +e" in run_step.get("run", "")
    assert "GITHUB_OUTPUT" in run_step.get("run", "")
    assert ".doc-alignment-output/diff-report.json" in gate_step.get("run", "")
    assert "DOC_ALIGNMENT_TYPE_B_BASELINE" in gate_step.get("run", "")


def test_doc_alignment_workflow_uses_existing_docs_alignment_module_path() -> None:
    """The doc alignment workflow must invoke the real package path that exists in this repo."""
    workflow_text = DOC_ALIGNMENT_VERIFY_YML.read_text()

    assert "python -m docs.tools.cli" not in workflow_text, (
        "doc-alignment workflow must not reference the nonexistent docs.tools.cli module"
    )
    assert "python -m bin.devtools.docs_alignment.cli" in workflow_text, (
        "doc-alignment workflow must use bin.devtools.docs_alignment.cli"
    )


def test_doc_alignment_workflow_installs_click_for_docs_alignment_cli() -> None:
    """doc-alignment workflow imports the docs_alignment package, which depends on click."""
    workflow = _load_workflow(DOC_ALIGNMENT_VERIFY_YML)
    steps = workflow["jobs"]["verify-doc-alignment"]["steps"]
    run_index = next(
        index for index, step in enumerate(steps) if "bin.devtools.docs_alignment.cli" in step.get("run", "")
    )
    prior_steps = steps[:run_index]

    assert any("pip install" in step.get("run", "") and "click" in step.get("run", "") for step in prior_steps), (
        "doc-alignment workflow must install click before running the docs alignment CLI"
    )


def test_doc_alignment_workflow_avoids_unsupported_skip_tests_flag() -> None:
    """The docs alignment CLI scan command does not define a --skip-tests flag."""
    workflow_text = DOC_ALIGNMENT_VERIFY_YML.read_text()
    assert "--skip-tests" not in workflow_text, (
        "doc-alignment workflow must not pass unsupported --skip-tests to the docs alignment CLI"
    )


def test_doc_alignment_workflow_uses_docs_alignment_baseline_gate() -> None:
    """verify-doc-alignment should compare current docs debt against a stored baseline."""
    workflow = _load_workflow(DOC_ALIGNMENT_VERIFY_YML)
    job = workflow["jobs"]["verify-doc-alignment"]
    env = job.get("env", {})
    verify_step = next(step for step in job["steps"] if step.get("name") == "运行验证")
    gate_step = next(step for step in job["steps"] if step.get("name") == "检查文档对齐基线")

    assert env.get("DOC_ALIGNMENT_MIN_RATE") == "90.0"
    assert env.get("DOC_ALIGNMENT_TYPE_B_BASELINE") == "24"
    assert "set +e" in verify_step.get("run", "")
    assert "GITHUB_OUTPUT" in verify_step.get("run", "")
    assert ".doc-alignment-output/diff-report.json" in gate_step.get("run", "")
    assert "DOC_ALIGNMENT_TYPE_B_BASELINE" in gate_step.get("run", "")


def test_authority_audit_workflow_uses_baseline_guardrails() -> None:
    """Authority audit should block regressions beyond the current repository debt baseline."""
    workflow = _load_workflow(AUTHORITY_AUDIT_YML)
    job = workflow["jobs"]["audit"]
    env = job.get("env", {})
    gate_step = next(step for step in job["steps"] if step.get("name") == "Check for critical issues")

    expected_baselines = {
        "AUTHORITY_BASELINE_MISSING_AUTHORITY": "35",
        "AUTHORITY_BASELINE_BROKEN_REFERENCES": "17",
        "AUTHORITY_BASELINE_CIRCULAR_DEPENDENCIES": "0",
        "AUTHORITY_BASELINE_ORPHAN_NODES": "275",
        "AUTHORITY_BASELINE_AUTHORITY_CONFLICTS": "0",
        "AUTHORITY_BASELINE_CONSTRAINT_VIOLATIONS": "110",
    }
    for key, value in expected_baselines.items():
        assert env.get(key) == value
        assert key in gate_step.get("run", "")

    assert "audit_result.json" in gate_step.get("run", "")


def test_authority_audit_workflow_declares_comment_permissions() -> None:
    """Authority audit PR comments need explicit write permissions."""
    workflow = _load_workflow(AUTHORITY_AUDIT_YML)
    permissions = workflow.get("permissions", {})

    assert permissions.get("contents") == "read"
    assert permissions.get("issues") == "write"
    assert permissions.get("pull-requests") == "write"


def test_authority_audit_comment_step_awaits_issue_comment_call() -> None:
    """github-script must await createComment so permission errors are caught by try/catch."""
    workflow = _load_workflow(AUTHORITY_AUDIT_YML)
    comment_step = next(
        step for step in workflow["jobs"]["audit"]["steps"] if step.get("name") == "Comment on PR with audit results"
    )
    script = comment_step.get("with", {}).get("script", "")

    assert "await github.rest.issues.createComment" in script, (
        "authority-audit PR comment step must await createComment inside try/catch"
    )
