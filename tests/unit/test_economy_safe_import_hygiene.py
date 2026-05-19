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
# Test Economy Safe Import Hygiene ≡ Test
# 内涵 ≝ {Test, Economy, Safe, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestEconomySafeImportHygiene)}
# 功能 ⊢ {Test_Economy, Economy_Safe, Safe_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ECONOMY_SAFE_TESTS = {
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_economy_coverage_boost.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_economy_integration.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_economy_leverage.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_economy_basemembrane.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_economic_governor_quality.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_energy_distributor.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_m22_economy_smoke.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_eu_monitor.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_ledger_consume.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_metabolic_model.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_nectar_engine.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_nectar_market.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_token_ledger.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_utility_scorer.py",
}


def test_economy_safe_unit_tests_use_local_bootstrap_without_root_path_injection() -> None:
    for path in ECONOMY_SAFE_TESTS:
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


def test_economy_safe_unit_tests_import_cleanly_via_package_paths() -> None:
    package_imports = (
        "tests.unit.organs.D_Economy.test_economy_coverage_boost",
        "tests.unit.organs.D_Economy.test_economy_integration",
        "tests.unit.organs.D_Economy.test_economy_leverage",
        "tests.unit.organs.D_Economy.test_economy_basemembrane",
        "tests.unit.organs.D_Economy.test_economic_governor_quality",
        "tests.unit.organs.D_Economy.test_energy_distributor",
        "tests.unit.organs.D_Economy.test_m22_economy_smoke",
        "tests.unit.organs.D_Economy.test_eu_monitor",
        "tests.unit.organs.D_Economy.test_ledger_consume",
        "tests.unit.organs.D_Economy.test_metabolic_model",
        "tests.unit.organs.D_Economy.test_nectar_engine",
        "tests.unit.organs.D_Economy.test_nectar_market",
        "tests.unit.organs.D_Economy.test_token_ledger",
        "tests.unit.organs.D_Economy.test_utility_scorer",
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
