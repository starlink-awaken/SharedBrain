"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ECONOMY_CONFTEST = PROJECT_ROOT / "tests/unit/organs/D-Economy/conftest.py"
ECONOMY_SAFE_TESTS = {
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_economy_coverage_boost.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_economy_integration.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_economy_leverage.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_economy_basemembrane.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_economic_governor_quality.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_energy_distributor.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_eu_monitor.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_ledger_consume.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_metabolic_model.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_nectar_engine.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_nectar_market.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_token_ledger.py",
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_utility_scorer.py",
}


def test_economy_conftest_uses_shared_bootstrap_for_flat_import_priority() -> None:
    source = ECONOMY_CONFTEST.read_text(encoding="utf-8")
    lines = source.splitlines()

    assert "from bootstrap import ensure_economy_organs_on_sys_path" in source
    assert "ensure_economy_organs_on_sys_path = import_module(" in source
    assert '.bootstrap"' in source
    assert "sys.path.insert(0, _ECONOMY_ORGANS)" not in source
    assert "sys.path.remove(_ECONOMY_ORGANS)" not in source
    assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
    assert not any(line.lstrip().startswith("sys.path.append(") for line in lines)


def test_economy_safe_unit_tests_use_local_bootstrap_without_root_path_injection() -> None:
    for path in ECONOMY_SAFE_TESTS:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        assert "from bootstrap import ensure_project_root_on_sys_path" in source
        assert "ensure_project_root_on_sys_path = import_module(" in source
        assert '.bootstrap"' in source
        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
        assert not any(line.lstrip().startswith("sys.path.append(") for line in lines)


def test_economy_safe_unit_tests_import_cleanly_via_package_paths() -> None:
    package_imports = (
        "tests.unit.organs.D-Economy.test_economy_coverage_boost",
        "tests.unit.organs.D-Economy.test_economy_integration",
        "tests.unit.organs.D-Economy.test_economy_leverage",
        "tests.unit.organs.D-Economy.test_economy_basemembrane",
        "tests.unit.organs.D-Economy.test_economic_governor_quality",
        "tests.unit.organs.D-Economy.test_energy_distributor",
        "tests.unit.organs.D-Economy.test_eu_monitor",
        "tests.unit.organs.D-Economy.test_ledger_consume",
        "tests.unit.organs.D-Economy.test_metabolic_model",
        "tests.unit.organs.D-Economy.test_nectar_engine",
        "tests.unit.organs.D-Economy.test_nectar_market",
        "tests.unit.organs.D-Economy.test_token_ledger",
        "tests.unit.organs.D-Economy.test_utility_scorer",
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
