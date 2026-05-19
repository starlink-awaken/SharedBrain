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
# Test Monitoring Import Hygiene ≡ Test
# 内涵 ≝ {Test, Monitoring, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMonitoringImportHygiene)}
# 功能 ⊢ {Test_Monitoring, Monitoring_Import, Import_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MONITORING_TESTS = {
    PROJECT_ROOT / "tests/unit/organs/D-Monitoring/test_alerting_core.py",
    PROJECT_ROOT / "tests/unit/organs/D-Monitoring/test_prometheus_bridge.py",
}


def test_monitoring_unit_tests_use_local_bootstrap_without_root_path_injection() -> None:
    for path in MONITORING_TESTS:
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


def test_monitoring_unit_tests_import_cleanly_via_package_paths() -> None:
    package_imports = (
        "tests.unit.organs.D_Monitoring.test_alerting_core",
        "tests.unit.organs.D_Monitoring.test_prometheus_bridge",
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
