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
# Test Excretion Import Hygiene ≡ Test
# 内涵 ≝ {Test, Excretion, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExcretionImportHygiene)}
# 功能 ⊢ {Test_Excretion, Excretion_Import, Import_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXCRETION_FILES = {
    PROJECT_ROOT / "tests/unit/organs/D-Excretion/conftest.py",
    PROJECT_ROOT / "tests/unit/organs/D-Excretion/test_excretion.py",
}


def test_excretion_tests_avoid_unneeded_path_injection() -> None:
    for path in EXCRETION_FILES:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
        assert not any(line.lstrip().startswith("sys.path.append(") for line in lines)


def test_excretion_test_module_imports_cleanly_via_package_path() -> None:
    module_name = "tests.unit.organs.D_Excretion.test_excretion"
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
