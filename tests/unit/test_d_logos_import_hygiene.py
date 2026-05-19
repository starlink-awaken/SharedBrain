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
# Test D Logos Import Hygiene ≡ Test
# 内涵 ≝ {Test, D, Logos, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDLogosImportHygiene)}
# 功能 ⊢ {Test_D, D_Logos, Logos_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
QUALITY_PROBE_TEST = PROJECT_ROOT / "tests/unit/organs/d_logos/test_quality_probe.py"


def test_d_logos_quality_probe_uses_local_bootstrap_without_root_path_injection() -> None:
    source = QUALITY_PROBE_TEST.read_text(encoding="utf-8")
    lines = source.splitlines()
    assert "ensure_project_root_on_sys_path" not in source
    assert "from bootstrap import ensure_project_root_on_sys_path" not in source
    assert "from tests.unit.organs.d_logos.bootstrap import ensure_project_root_on_sys_path" not in source
    assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
    assert not any(line.lstrip().startswith("sys.path.append(") for line in lines)


def test_d_logos_quality_probe_imports_cleanly_via_package_path() -> None:
    module_name = "tests.unit.organs.d_logos.test_quality_probe"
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
