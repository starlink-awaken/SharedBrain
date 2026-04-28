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
WORKFLOWS_DIR = ROOT / ".github" / "workflows"
CI_YML = ROOT / ".github" / "workflows" / "ci.yml"


def _load_pyproject() -> dict:
    return tomllib.loads(PYPROJECT.read_text())


def _version_tuple(version: str) -> tuple[int, int]:
    major, minor, *_ = version.strip("'\"").split(".")
    return int(major), int(minor)


def _minimum_python_version() -> tuple[int, int]:
    requires_python = _load_pyproject()["project"]["requires-python"]
    return _version_tuple(requires_python.removeprefix(">="))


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


def test_workflow_python_versions_match_project_floor() -> None:
    """GitHub Actions must not test or type-check below pyproject's Python floor."""
    minimum = _minimum_python_version()
    offenders: list[str] = []
    version_pattern = re.compile(r"(?P<version>3\.\d+)")

    for workflow in sorted(WORKFLOWS_DIR.glob("*.yml")) + sorted(
        WORKFLOWS_DIR.glob("*.yaml")
    ):
        for line_number, line in enumerate(workflow.read_text().splitlines(), 1):
            if "python-version" not in line and "--python-version=" not in line:
                continue
            if "${{" in line:
                continue
            for match in version_pattern.finditer(line):
                version = match.group("version")
                if _version_tuple(version) < minimum:
                    offenders.append(f"{workflow.name}:{line_number}:{version}")

    assert not offenders, "Workflow Python versions below pyproject floor: " + ", ".join(
        offenders
    )
