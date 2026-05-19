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
# Test Top Level Unit Bootstrap Hygiene ≡ Test
# 内涵 ≝ {Test, Top, Level, Unit, Bootstrap, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTopLevelUnitBootstrapHygiene)}
# 功能 ⊢ {Test_Top, Top_Level, Level_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_top_level_unit_scripts_use_shared_bootstrap_and_package_imports() -> None:
    targets = {
        PROJECT_ROOT / "tests/unit/test_conductor_strategy.py",
        PROJECT_ROOT / "tests/unit/test_dashboard.py",
        PROJECT_ROOT / "tests/unit/test_llm_registry.py",
        PROJECT_ROOT / "tests/unit/test_logging_config.py",
        PROJECT_ROOT / "tests/unit/test_m10c_evolution_metrics.py",
        PROJECT_ROOT / "tests/unit/test_m10c_gate_reviewer.py",
        PROJECT_ROOT / "tests/unit/test_m10c_symphony_bridge.py",
        PROJECT_ROOT / "tests/unit/test_m6_synapse_mcp.py",
        PROJECT_ROOT / "tests/unit/test_m8_observability.py",
        PROJECT_ROOT / "tests/unit/test_p7_collab.py",
        PROJECT_ROOT / "tests/unit/test_role_registry.py",
        PROJECT_ROOT / "tests/unit/test_synapse_link.py",
        PROJECT_ROOT / "tests/unit/test_wave0_epoch_delta.py",
        PROJECT_ROOT / "tests/unit/test_wave1_doctor_expanded.py",
        PROJECT_ROOT / "tests/unit/test_wave1_memory_cli.py",
        PROJECT_ROOT / "tests/unit/test_wave2_harness.py",
        PROJECT_ROOT / "tests/unit/test_m10b_conductor_cli.py",
        PROJECT_ROOT / "tests/unit/test_m10b_status_cli.py",
    }
    for path in targets:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        assert "from tests.unit.bootstrap import ensure_project_root_on_sys_path" in source
        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
        assert not any(line.lstrip().startswith("sys.path.append(") for line in lines)


def test_top_level_unit_scripts_import_cleanly_via_package_paths() -> None:
    package_imports = (
        "tests.unit.test_conductor_strategy",
        "tests.unit.test_dashboard",
        "tests.unit.test_llm_registry",
        "tests.unit.test_logging_config",
        "tests.unit.test_m10c_evolution_metrics",
        "tests.unit.test_m10c_gate_reviewer",
        "tests.unit.test_m10c_symphony_bridge",
        "tests.unit.test_m6_synapse_mcp",
        "tests.unit.test_m8_observability",
        "tests.unit.test_p7_collab",
        "tests.unit.test_role_registry",
        "tests.unit.test_synapse_link",
        "tests.unit.test_wave0_epoch_delta",
        "tests.unit.test_wave1_doctor_expanded",
        "tests.unit.test_wave1_memory_cli",
        "tests.unit.test_wave2_harness",
        "tests.unit.test_m10b_conductor_cli",
        "tests.unit.test_m10b_status_cli",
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
