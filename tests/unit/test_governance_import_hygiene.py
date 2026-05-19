from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Governance Import Hygiene ≡ Test
# 内涵 ≝ {Test, Governance, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceImportHygiene)}
# 功能 ⊢ {Test_Governance, Governance_Import, Import_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
GOVERNANCE_TESTS = {
    PROJECT_ROOT / "tests/unit/organs/D-Governance/test_approval_router.py",
    PROJECT_ROOT / "tests/unit/organs/D-Governance/test_committee_workflow.py",
    PROJECT_ROOT / "tests/unit/organs/D-Governance/test_governance_core.py",
}

APPROVAL_ROUTER_IMPORT_GUARD_TARGETS = (
    PROJECT_ROOT / "organs/D-Governance/organs/approval_router.py",
    PROJECT_ROOT / "organs/D_Governance/organs/approval_router.py",
)


def test_governance_unit_tests_use_local_bootstrap_without_root_path_injection() -> None:
    for path in GOVERNANCE_TESTS:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        assert (
            "from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper" in source
        )
        assert "resolve_local_bootstrap_helper(__file__, __package__)" in source
        assert "spec_from_file_location(" not in source
        assert "with_name(\"bootstrap.py\")" not in source
        assert "from bootstrap import ensure_project_root_on_sys_path" not in source
        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
        assert not any(line.lstrip().startswith("sys.path.append(") for line in lines)


def test_governance_unit_tests_import_cleanly_via_package_paths() -> None:
    package_imports = (
        "tests.unit.organs.D_Governance.test_approval_router",
        "tests.unit.organs.D_Governance.test_committee_workflow",
        "tests.unit.organs.D_Governance.test_governance_core",
    )

    for module_name in package_imports:
        result = subprocess.run(
            [sys.executable, "-c", f"import importlib; importlib.import_module('{module_name}')"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, (
            f"{module_name} failed package import with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )


def test_approval_router_event_bus_import_is_guarded() -> None:
    forbidden_snippets = (
        "import importlib as _il",
        "_eb = _il.import_module(",
        "except Exception:  # noqa: BLE001",
    )
    required = "_load_optional_event_bus_module("

    for path in APPROVAL_ROUTER_IMPORT_GUARD_TARGETS:
        source = path.read_text(encoding="utf-8")
        for forbidden in forbidden_snippets:
            assert forbidden not in source, (
                f"{path} still has unguarded event_bus handling: {forbidden}"
            )
        assert required in source, f"{path} missing explicit event_bus import guard helper"
