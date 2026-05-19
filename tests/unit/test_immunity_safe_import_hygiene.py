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
# Test Immunity Safe Import Hygiene ≡ Test
# 内涵 ≝ {Test, Immunity, Safe, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestImmunitySafeImportHygiene)}
# 功能 ⊢ {Test_Immunity, Immunity_Safe, Safe_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
IMMUNITY_CONFTEST = PROJECT_ROOT / "tests/unit/organs/D-Immunity/conftest.py"
IMMUNITY_SAFE_TESTS = {
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_audit_ledger.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_bayesian_updater.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_behavioral_fingerprint.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_devil_audit_gate.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_causality_resonance_coverage.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_error_paths.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_immunity_basemembrane.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_phagocyte_audit.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_resource_guard.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_rbac_module.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_rule_engine.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_runtime_call_tracker.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_self_healer.py",
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_m2_security_reliability.py",
}


def test_immunity_conftest_uses_local_bootstrap_without_root_path_injection() -> None:
    source = IMMUNITY_CONFTEST.read_text(encoding="utf-8")
    lines = source.splitlines()

    assert "from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper" in source
    assert "resolve_local_bootstrap_helper(__file__, __package__)" in source
    assert 'with_name("bootstrap.py")' not in source
    assert "ensure_project_root_on_sys_path = import_module(" not in source
    assert '.bootstrap"' not in source
    assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
    assert not any(line.lstrip().startswith("sys.path.append(") for line in lines)


def test_immunity_safe_unit_tests_use_local_bootstrap_without_root_path_injection() -> None:
    for path in IMMUNITY_SAFE_TESTS:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        assert (
            "from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper"
            in source
        )
        assert "resolve_local_bootstrap_helper(__file__, __package__)" in source
        assert 'with_name("bootstrap.py")' not in source
        assert "ensure_project_root_on_sys_path = import_module(" not in source
        assert '.bootstrap"' not in source
        assert "from bootstrap import ensure_project_root_on_sys_path" not in source
        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
        assert not any(line.lstrip().startswith("sys.path.append(") for line in lines)


def test_immunity_safe_unit_tests_import_cleanly_via_package_paths() -> None:
    package_imports = (
        "tests.unit.organs.D_Immunity.test_audit_ledger",
        "tests.unit.organs.D_Immunity.test_bayesian_updater",
        "tests.unit.organs.D_Immunity.test_behavioral_fingerprint",
        "tests.unit.organs.D_Immunity.test_causality_resonance_coverage",
        "tests.unit.organs.D_Immunity.test_devil_audit_gate",
        "tests.unit.organs.D_Immunity.test_error_paths",
        "tests.unit.organs.D_Immunity.test_immunity_basemembrane",
        "tests.unit.organs.D_Immunity.test_phagocyte_audit",
        "tests.unit.organs.D_Immunity.test_resource_guard",
        "tests.unit.organs.D_Immunity.test_rbac_module",
        "tests.unit.organs.D_Immunity.test_rule_engine",
        "tests.unit.organs.D_Immunity.test_runtime_call_tracker",
        "tests.unit.organs.D_Immunity.test_self_healer",
        "tests.unit.organs.D_Immunity.test_m2_security_reliability",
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
