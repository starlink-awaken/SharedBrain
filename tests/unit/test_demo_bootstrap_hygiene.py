from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for shared bootstrap usage in demo entrypoints.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Demo Bootstrap Hygiene ≡ Test
# 内涵 ≝ {Test, Demo, Bootstrap, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDemoBootstrapHygiene)}
# 功能 ⊢ {Test_Demo, Demo_Bootstrap, Bootstrap_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEMO_BOOTSTRAP_CASES = {
    PROJECT_ROOT / "demos" / "tools" / "bos_demo.py": "from bootstrap import configure_demo_imports",
    PROJECT_ROOT / "demos" / "01-quickstart" / "demo_01_system_boot.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "01-quickstart" / "demo_02_basic_cli.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "01-quickstart" / "demo_03_first_task.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "02-core-scenarios" / "demo_10_agent_lifecycle.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "02-core-scenarios" / "demo_11_14_core_scenarios.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "03-advanced" / "demo_20_23_advanced.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "04-integration" / "demo_30_31_integration.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "05-benchmark" / "demo_40_41_benchmark.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "07-industry-solutions" / "demo_60_64_industry.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "08-troubleshooting" / "demo_70_74_troubleshooting.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "09-integrations" / "demo_80_84_integrations.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "10-enterprise-solutions" / "demo_90_94_enterprise.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "11-startup-solutions" / "demo_100_104_startup.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "12-research-solutions" / "demo_110_114_research.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "13-government-solutions" / "demo_120_124_government.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "14-education-solutions" / "demo_130_134_education.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "06-business-scenarios" / "demo_50_54_business.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "06-business-scenarios" / "demo_real_execution.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "06-business-scenarios" / "demo_swarm_evolution.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "uri_router" / "demo_enhanced_uri_router.py": (
        'with_name("bootstrap.py")'
    ),
    PROJECT_ROOT / "demos" / "04-integration" / "demo_p2p_swarm.py": ('with_name("bootstrap.py")'),
    PROJECT_ROOT / "demos" / "examples" / "harness_v2" / "demo_basic.py": (
        'with_name("bootstrap.py")'
    ),
}
QUICKSTART_DEMOS = [
    PROJECT_ROOT / "demos" / "01-quickstart" / "demo_01_system_boot.py",
    PROJECT_ROOT / "demos" / "01-quickstart" / "demo_02_basic_cli.py",
    PROJECT_ROOT / "demos" / "01-quickstart" / "demo_03_first_task.py",
]
CORE_SCENARIO_DEMOS = [
    PROJECT_ROOT / "demos" / "02-core-scenarios" / "demo_10_agent_lifecycle.py",
    PROJECT_ROOT / "demos" / "02-core-scenarios" / "demo_11_14_core_scenarios.py",
]
NEXT_BATCH_DEMOS = [
    PROJECT_ROOT / "demos" / "03-advanced" / "demo_20_23_advanced.py",
    PROJECT_ROOT / "demos" / "04-integration" / "demo_30_31_integration.py",
    PROJECT_ROOT / "demos" / "05-benchmark" / "demo_40_41_benchmark.py",
]
SOLUTION_DEMOS = [
    PROJECT_ROOT / "demos" / "07-industry-solutions" / "demo_60_64_industry.py",
    PROJECT_ROOT / "demos" / "08-troubleshooting" / "demo_70_74_troubleshooting.py",
    PROJECT_ROOT / "demos" / "09-integrations" / "demo_80_84_integrations.py",
]
FINAL_BATCH_DEMOS = [
    PROJECT_ROOT / "demos" / "10-enterprise-solutions" / "demo_90_94_enterprise.py",
    PROJECT_ROOT / "demos" / "11-startup-solutions" / "demo_100_104_startup.py",
    PROJECT_ROOT / "demos" / "12-research-solutions" / "demo_110_114_research.py",
    PROJECT_ROOT / "demos" / "13-government-solutions" / "demo_120_124_government.py",
    PROJECT_ROOT / "demos" / "14-education-solutions" / "demo_130_134_education.py",
]
BUSINESS_DEMOS = [
    PROJECT_ROOT / "demos" / "06-business-scenarios" / "demo_50_54_business.py",
]
URI_ROUTER_DEMOS = [
    PROJECT_ROOT / "demos" / "uri_router" / "demo_enhanced_uri_router.py",
]
HARNESS_DEMOS = [
    PROJECT_ROOT / "demos" / "examples" / "harness_v2" / "demo_basic.py",
]


def test_demo_entrypoints_use_shared_bootstrap_helpers() -> None:
    for demo_script, expected_import in DEMO_BOOTSTRAP_CASES.items():
        content = demo_script.read_text(encoding="utf-8")
        assert expected_import in content, demo_script.as_posix()
        if demo_script.name != "bos_demo.py":
            assert "spec_from_file_location(" in content, demo_script.as_posix()
            assert "from bootstrap import ensure_project_root_on_sys_path" not in content, (
                demo_script.as_posix()
            )
        assert "sys.path.insert(" not in content, demo_script.as_posix()
        assert "tests.factories" not in content, demo_script.as_posix()
        assert "tests.benchmark.test_regression" not in content, demo_script.as_posix()


def test_quickstart_demos_still_run_as_standalone_scripts() -> None:
    for demo_script in QUICKSTART_DEMOS:
        result = subprocess.run(
            [sys.executable, str(demo_script)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, (
            f"{demo_script.name} failed with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )


def test_core_scenario_demos_still_run_as_standalone_scripts() -> None:
    for demo_script in CORE_SCENARIO_DEMOS:
        result = subprocess.run(
            [sys.executable, str(demo_script)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, (
            f"{demo_script.name} failed with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )


def test_next_batch_demos_still_run_as_standalone_scripts() -> None:
    for demo_script in NEXT_BATCH_DEMOS:
        result = subprocess.run(
            [sys.executable, str(demo_script)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, (
            f"{demo_script.name} failed with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )


def test_solution_demos_still_run_as_standalone_scripts() -> None:
    for demo_script in SOLUTION_DEMOS:
        result = subprocess.run(
            [sys.executable, str(demo_script)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, (
            f"{demo_script.name} failed with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )


def test_final_batch_demos_still_run_as_standalone_scripts() -> None:
    for demo_script in FINAL_BATCH_DEMOS:
        result = subprocess.run(
            [sys.executable, str(demo_script)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, (
            f"{demo_script.name} failed with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )


def test_business_summary_demos_still_run_as_standalone_scripts() -> None:
    for demo_script in BUSINESS_DEMOS:
        result = subprocess.run(
            [sys.executable, str(demo_script)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, (
            f"{demo_script.name} failed with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )


def test_uri_router_demos_still_run_as_standalone_scripts() -> None:
    for demo_script in URI_ROUTER_DEMOS:
        result = subprocess.run(
            [sys.executable, str(demo_script)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, (
            f"{demo_script.name} failed with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )
        assert result.stderr.strip() == "", (
            f"{demo_script.name} emitted stderr output\nSTDERR:\n{result.stderr}"
        )


def test_harness_demos_still_run_as_standalone_scripts() -> None:
    for demo_script in HARNESS_DEMOS:
        result = subprocess.run(
            [sys.executable, str(demo_script)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, (
            f"{demo_script.name} failed with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )
