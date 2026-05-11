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
MAKEFILE = ROOT / "Makefile"


def _load_pyproject() -> dict:
    return tomllib.loads(PYPROJECT.read_text())


def _version_tuple(version: str) -> tuple[int, int]:
    major, minor, *_ = version.strip("'\"").split(".")
    return int(major), int(minor)


def _minimum_python_version() -> tuple[int, int]:
    requires_python = _load_pyproject()["project"]["requires-python"]
    return _version_tuple(requires_python.removeprefix(">="))


def _workflow_run_blocks(workflow: Path) -> list[tuple[int, str]]:
    blocks: list[tuple[int, str]] = []
    lines = workflow.read_text().splitlines()
    for index, line in enumerate(lines):
        multiline_match = re.match(r"^(?P<indent>\s*)run:\s*[|>][+-]?\s*$", line)
        if multiline_match is not None:
            run_indent = len(multiline_match.group("indent"))
            block_lines: list[str] = []
            for child in lines[index + 1 :]:
                if child.strip() and len(child) - len(child.lstrip()) <= run_indent:
                    break
                block_lines.append(child)
            blocks.append((index + 1, "\n".join(block_lines)))
            continue

        single_line_match = re.match(r"^(?P<indent>\s*)run:\s*(?P<command>\S.*)\s*$", line)
        if single_line_match is not None:
            blocks.append((index + 1, single_line_match.group("command")))
    return blocks


def _extract_pytest_ignore_paths(run_block: str) -> list[str]:
    return [match.group("path") for match in re.finditer(r"--ignore=(?P<path>\S+)", run_block)]


def _has_ignore_justification(run_block: str) -> bool:
    for line in run_block.splitlines():
        stripped = line.strip()
        if not stripped.startswith("#"):
            continue
        lowered = stripped.lower()
        if "ignore" in lowered and any(
            marker in lowered for marker in ("because", "justif", "audit", "legacy", "reason")
        ):
            return True
    return False


def test_workflow_run_blocks_includes_single_line_run_entries(tmp_path) -> None:
    workflow = tmp_path / "workflow.yml"
    workflow.write_text(
        "name: test\n"
        "jobs:\n"
        "  demo:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - name: single\n"
        "        run: python3 bin/check_import_topology.py --include-organ-tests\n"
        "      - name: block\n"
        "        run: |\n"
        "          echo block\n",
        encoding="utf-8",
    )

    blocks = _workflow_run_blocks(workflow)
    commands = [block for _, block in blocks]
    assert any("check_import_topology.py --include-organ-tests" in block for block in commands)
    assert any("echo block" in block for block in commands)


# ── Coverage gate ───────────────────────────────────────────────────


def test_coverage_fail_under_at_least_70() -> None:
    cfg = _load_pyproject()
    fail_under = cfg["tool"]["coverage"]["report"]["fail_under"]
    assert fail_under >= 70, (
        f"Coverage fail_under is {fail_under}; infrastructure projects require >= 70"
    )


def test_workflow_coverage_thresholds_match_pyproject() -> None:
    """CI coverage gates must use the same fail-under threshold as local config."""
    cfg = _load_pyproject()
    fail_under = cfg["tool"]["coverage"]["report"]["fail_under"]
    offenders: list[str] = []

    for workflow in sorted(WORKFLOWS_DIR.glob("*.yml")) + sorted(
        WORKFLOWS_DIR.glob("*.yaml")
    ):
        for line_number, block in _workflow_run_blocks(workflow):
            if "--cov-fail-under" not in block:
                continue
            for match in re.finditer(r"--cov-fail-under[=\s](?P<threshold>\d+)", block):
                threshold = int(match.group("threshold"))
                if threshold != fail_under:
                    offenders.append(f"{workflow.name}:{line_number}:{threshold}")

    assert not offenders, (
        f"Workflow coverage thresholds must match pyproject fail_under={fail_under}: "
        + ", ".join(offenders)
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


def test_ci_pytest_ignored_paths_exist() -> None:
    """CI pytest --ignore entries must point to real paths."""
    if not CI_YML.exists():
        return

    offenders: list[str] = []
    for line_number, block in _workflow_run_blocks(CI_YML):
        if "pytest" not in block or "--ignore=" not in block:
            continue
        for ignored_path in _extract_pytest_ignore_paths(block):
            if not (ROOT / ignored_path).exists():
                offenders.append(f"ci.yml:{line_number}:{ignored_path}")

    assert not offenders, (
        "CI pytest --ignore entries must reference existing paths: "
        + ", ".join(offenders)
    )


def test_ci_unit_pytest_gate_has_no_ignore_drift() -> None:
    """Unit pytest gate must stay inclusive and clear hidden addopts ignore drift."""
    if not CI_YML.exists():
        return

    unit_gate_blocks = [
        block for _, block in _workflow_run_blocks(CI_YML) if "pytest" in block and "tests/unit/" in block
    ]
    assert unit_gate_blocks, "ci.yml must run a unit pytest gate for tests/unit/"

    offenders: list[str] = []
    for block in unit_gate_blocks:
        if "--ignore=" in block:
            offenders.append("found --ignore in tests/unit gate")
        if '--override-ini="addopts="' not in block and "--override-ini='addopts='" not in block:
            offenders.append("missing --override-ini addopts reset in tests/unit gate")

    assert not offenders, "Unit pytest gate drift detected: " + ", ".join(offenders)


def test_ci_runs_dual_import_topology_gates() -> None:
    """ci.yml must run both organ-only and organ+env topology gates."""
    if not CI_YML.exists():
        return

    run_blocks = [block for _, block in _workflow_run_blocks(CI_YML)]

    has_organ_only_gate = any(
        "bin/check_import_topology.py" in block
        and "--include-organ-tests" in block
        and "--check-env-mutations" not in block
        for block in run_blocks
    )
    assert has_organ_only_gate, (
        "ci.yml must run bin/check_import_topology.py with --include-organ-tests"
    )

    has_env_mutation_gate = any(
        "bin/check_import_topology.py" in block
        and "--include-organ-tests" in block
        and "--check-env-mutations" in block
        for block in run_blocks
    )
    assert has_env_mutation_gate, (
        "ci.yml must run bin/check_import_topology.py with "
        "--include-organ-tests --check-env-mutations"
    )


def test_ci_personal_ingestion_working_directory_is_repo_relative() -> None:
    if not CI_YML.exists():
        return

    data = yaml.safe_load(CI_YML.read_text())
    job = data.get("jobs", {}).get("personal-ingestion-tests", {})
    run_defaults = job.get("defaults", {}).get("run", {})
    working_directory = run_defaults.get("working-directory")
    if working_directory is None:
        return

    assert not Path(working_directory).is_absolute(), (
        "personal-ingestion-tests working-directory must be repo-relative on GitHub runners"
    )


def test_ci_pytest_ignore_usage_requires_justification() -> None:
    """Any CI pytest --ignore usage must be explicit and justified in the same run block."""
    if not CI_YML.exists():
        return

    offenders: list[str] = []
    for line_number, block in _workflow_run_blocks(CI_YML):
        if "pytest" not in block or "--ignore=" not in block:
            continue
        if not _has_ignore_justification(block):
            offenders.append(f"ci.yml:{line_number}")

    assert not offenders, (
        "CI pytest --ignore usage must include inline justification comments: "
        + ", ".join(offenders)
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


def test_pytest_asyncio_auto_mode_enabled() -> None:
    """The current async test suite relies on pytest-asyncio auto mode."""
    cfg = _load_pyproject()
    asyncio_mode = cfg["tool"]["pytest"]["ini_options"].get("asyncio_mode")
    assert asyncio_mode == "auto", (
        "pytest asyncio_mode must stay 'auto' until all async tests and fixtures are "
        "explicitly marked for strict mode"
    )


def test_mypy_workflow_pipelines_are_fail_closed() -> None:
    """Workflow mypy commands piped through tail/head must preserve mypy's exit code."""
    offenders: list[str] = []

    for workflow in sorted(WORKFLOWS_DIR.glob("*.yml")) + sorted(
        WORKFLOWS_DIR.glob("*.yaml")
    ):
        for line_number, block in _workflow_run_blocks(workflow):
            if "mypy" not in block:
                continue
            command_body = "\n".join(
                line.strip()
                for line in block.splitlines()
                if line.strip() and not line.strip().startswith("#")
            )
            if "|" in command_body and "pipefail" not in command_body:
                offenders.append(f"{workflow.name}:{line_number}")

    assert not offenders, (
        "Workflow mypy pipelines must use pipefail so mypy failures block CI: "
        + ", ".join(offenders)
    )


def test_mypy_workflow_blocks_do_not_reset_exit_code() -> None:
    """A successful command after mypy must not become the step's final exit code."""
    offenders: list[str] = []

    for workflow in sorted(WORKFLOWS_DIR.glob("*.yml")) + sorted(
        WORKFLOWS_DIR.glob("*.yaml")
    ):
        for line_number, block in _workflow_run_blocks(workflow):
            if "mypy" not in block:
                continue
            for command_line in block.splitlines():
                stripped = command_line.strip()
                if re.match(r"echo\s+.*\$\?", stripped):
                    offenders.append(f"{workflow.name}:{line_number}:{stripped}")

    assert not offenders, (
        "Workflow mypy blocks must not echo $? after mypy because it resets the step exit code: "
        + ", ".join(offenders)
    )


def test_workflow_mypy_flags_do_not_downgrade_contract_strictness() -> None:
    """CI mypy checks for interface contracts must not weaken strict optional typing."""
    offenders: list[str] = []

    for workflow in sorted(WORKFLOWS_DIR.glob("*.yml")) + sorted(
        WORKFLOWS_DIR.glob("*.yaml")
    ):
        for line_number, block in _workflow_run_blocks(workflow):
            normalized = re.sub(r"\s+", " ", block.replace("\\\n", " "))
            if "mypy" not in normalized or "nucleus/interfaces/contracts/" not in normalized:
                continue
            if "--no-strict-optional" in normalized:
                offenders.append(f"{workflow.name}:{line_number}")

    assert not offenders, (
        "Workflow mypy checks for nucleus/interfaces/contracts/ must not use "
        "--no-strict-optional: " + ", ".join(offenders)
    )


def test_workflow_mypy_targets_use_clean_baseline() -> None:
    """Workflow mypy gates must target the current clean typed baseline, not broad roots."""
    offenders: list[str] = []
    broad_targets = (
        re.compile(r"\b(?:python3?\s+-m\s+)?mypy\s+nucleus/\s+organs/"),
        re.compile(r"\b(?:python3?\s+-m\s+)?mypy\s+organs/\s+nucleus/"),
    )

    for workflow in sorted(WORKFLOWS_DIR.glob("*.yml")) + sorted(
        WORKFLOWS_DIR.glob("*.yaml")
    ):
        for line_number, block in _workflow_run_blocks(workflow):
            if "mypy" not in block:
                continue
            normalized = re.sub(r"\s+", " ", block.replace("\\\n", " "))
            if any(pattern.search(normalized) for pattern in broad_targets):
                offenders.append(f"{workflow.name}:{line_number}")

    assert not offenders, (
        "Workflow mypy gates must not use broad roots until the full repo baseline is clean: "
        + ", ".join(offenders)
    )


def test_makefile_type_check_uses_clean_mypy_baseline() -> None:
    """Local make type-check must match the fail-closed CI mypy baseline."""
    makefile = MAKEFILE.read_text()
    target_match = re.search(
        r"^type-check:.*\n(?P<command>\t[^\n]+)",
        makefile,
        flags=re.MULTILINE,
    )
    assert target_match is not None, "Makefile must define a type-check target"

    command = target_match.group("command")
    assert not re.search(r"\bmypy\s+nucleus/\s+organs/", command), (
        "Makefile type-check must not use broad roots until the full repo baseline is clean"
    )
    assert "nucleus/interfaces/contracts/" in command
    assert "--follow-imports=skip" in command
    assert "--python-version=3.13" in command


def test_makefile_python_targets_use_python_variable() -> None:
    """Python-backed Makefile recipes must use PYTHON so local gates prefer .venv."""
    offenders: list[str] = []

    for line_number, line in enumerate(MAKEFILE.read_text().splitlines(), 1):
        if not line.startswith("\t"):
            continue
        command = line.lstrip()
        if command.startswith("python3 "):
            offenders.append(f"Makefile:{line_number}:{command}")

    assert not offenders, (
        "Makefile recipe lines must use $(PYTHON) instead of direct python3: "
        + ", ".join(offenders)
    )


def test_makefile_tool_targets_use_tool_variables() -> None:
    """Makefile tool recipes must prefer .venv-backed tool variables over global PATH."""
    makefile = MAKEFILE.read_text()
    required_variables = {
        "RUFF": "$(RUFF)",
        "PRE_COMMIT": "$(PRE_COMMIT)",
        "MKDOCS": "$(MKDOCS)",
    }
    for variable in required_variables:
        assert f"{variable} ?=" in makefile, f"Makefile must define {variable} ?="

    offenders: list[str] = []
    direct_tools = {
        "ruff": "$(RUFF)",
        "pre-commit": "$(PRE_COMMIT)",
        "mkdocs": "$(MKDOCS)",
    }
    for line_number, line in enumerate(makefile.splitlines(), 1):
        if not line.startswith("\t"):
            continue
        command = line.lstrip()
        for tool, variable in direct_tools.items():
            if re.search(rf"(^|[;&|]\s*){re.escape(tool)}\b", command):
                offenders.append(f"Makefile:{line_number}:{tool}->{variable}")

    assert not offenders, (
        "Makefile recipe lines must use tool variables instead of global commands: "
        + ", ".join(offenders)
    )


def test_makefile_ruff_commands_do_not_pipe_through_grep() -> None:
    """Ruff recipe exit codes must come from ruff, not grep filtering."""
    offenders: list[str] = []

    for line_number, line in enumerate(MAKEFILE.read_text().splitlines(), 1):
        if not line.startswith("\t") or "$(RUFF)" not in line:
            continue
        if "grep -v E902" in line:
            offenders.append(f"Makefile:{line_number}")

    assert not offenders, (
        "Makefile ruff recipes must use --ignore E902 instead of piping through grep: "
        + ", ".join(offenders)
    )


def test_makefile_lint_ci_preserves_legacy_debt_ignores() -> None:
    """Makefile lint-ci must preserve pyproject's tracked legacy debt ignores."""
    makefile = MAKEFILE.read_text()
    target_match = re.search(
        r"^lint-ci:.*\n(?P<command>\t[^\n]+)",
        makefile,
        flags=re.MULTILINE,
    )
    assert target_match is not None, "Makefile must define a lint-ci target"

    command = target_match.group("command")
    for rule in ("B008", "UP040", "UP046", "UP047"):
        assert rule in command, f"Makefile lint-ci must ignore {rule} until legacy debt is paid"


def test_makefile_import_check_targets_cover_organ_tests_and_env_mutations() -> None:
    """Import topology gates must include organ-local tests and env mutation checks."""
    makefile = MAKEFILE.read_text()

    import_check_organ_match = re.search(
        r"^import-check-organ:.*\n(?P<command>\t[^\n]+)",
        makefile,
        flags=re.MULTILINE,
    )
    assert import_check_organ_match is not None, "Makefile must define an import-check-organ target"
    assert "--include-organ-tests" in import_check_organ_match.group("command")

    import_check_env_match = re.search(
        r"^import-check-env:.*\n(?P<command>\t[^\n]+)",
        makefile,
        flags=re.MULTILINE,
    )
    assert import_check_env_match is not None, "Makefile must define an import-check-env target"
    command = import_check_env_match.group("command")
    assert "--include-organ-tests" in command
    assert "--check-env-mutations" in command


def test_makefile_ci_gates_depends_on_strict_import_checks() -> None:
    """ci-gates must execute strict import topology checks, not just legacy scan."""
    makefile = MAKEFILE.read_text()
    target_match = re.search(
        r"^ci-gates:\s*(?P<deps>[^\n]+)",
        makefile,
        flags=re.MULTILINE,
    )
    assert target_match is not None, "Makefile must define a ci-gates target"
    deps = target_match.group("deps")
    assert "import-check-organ" in deps
    assert "import-check-env" in deps


def test_makefile_install_dev_uses_venv_pre_commit_after_install() -> None:
    """install-dev must run pre-commit from the Python environment it just installed into."""
    makefile = MAKEFILE.read_text()
    target_match = re.search(
        r"^install-dev:.*\n(?P<commands>(?:\t[^\n]+\n?)+)",
        makefile,
        flags=re.MULTILINE,
    )
    assert target_match is not None, "Makefile must define an install-dev target"

    commands = target_match.group("commands")
    assert "$(PYTHON) -m pip install -r requirements-dev.txt" in commands
    assert "$(PYTHON) -m pre_commit install" in commands
    assert "$(PRE_COMMIT) install" not in commands, (
        "install-dev must not resolve PRE_COMMIT before pip installs dev dependencies"
    )
