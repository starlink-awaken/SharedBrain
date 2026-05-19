from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guard D-Logos demo scripts against dynamic module loading and cwd mutation.
Authority: organs/D-Logos/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Script Import Hygiene ≡ Test
# 内涵 ≝ {Test, Script, Import, Hygiene}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestScriptImportHygiene)}
# 功能 ⊢ {Test_Script, Script_Import, Import_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
LOGOS_DEMO = PROJECT_ROOT / "organs" / "D-Logos" / "demo.py"
LOGOS_RUN_TESTS = PROJECT_ROOT / "organs" / "D-Logos" / "run_tests.py"
LOGOS_VERIFY_MATURITY = PROJECT_ROOT / "organs" / "D-Logos" / "verify_maturity.py"
LOGOS_INTERNAL_MODULES = [
    PROJECT_ROOT / "organs" / "D-Logos" / "organs" / "frontmatter_merger.py",
    PROJECT_ROOT / "organs" / "D-Logos" / "organs" / "authority_graph.py",
    PROJECT_ROOT / "organs" / "D-Logos" / "organs" / "meta_validate.py",
    PROJECT_ROOT / "organs" / "D-Logos" / "organs" / "cli.py",
]
LOGOS_CORE_UNIT_TESTS = [
    PROJECT_ROOT / "tests" / "unit" / "organs" / "D-Logos" / "test_req_manager.py",
    PROJECT_ROOT / "tests" / "unit" / "organs" / "D-Logos" / "test_meta_validate.py",
    PROJECT_ROOT / "tests" / "unit" / "organs" / "D-Logos" / "test_meta_evolve.py",
    PROJECT_ROOT / "tests" / "unit" / "organs" / "D-Logos" / "test_context_compiler.py",
    PROJECT_ROOT / "tests" / "unit" / "organs" / "D-Logos" / "test_plugin_system.py",
    PROJECT_ROOT / "tests" / "unit" / "organs" / "D-Logos" / "test_logos_observability.py",
    PROJECT_ROOT / "tests" / "unit" / "organs" / "D-Logos" / "test_alignment_engine.py",
    PROJECT_ROOT / "tests" / "unit" / "organs" / "D-Logos" / "test_doc_governance.py",
]


def test_logos_demo_uses_canonical_imports() -> None:
    source = LOGOS_DEMO.read_text(encoding="utf-8")

    assert "spec_from_file_location" not in source
    assert "os.chdir(" not in source
    assert "ensure_project_root_on_sys_path" in source
    assert "from organs.D_Logos.organs.req_manager import (" in source
    assert "from organs.D_Logos.organs.meta_validate import MetaValidateEngine" in source
    assert "from organs.D_Logos.organs.meta_evolve import MetaEvolveEngine" in source


def test_logos_run_tests_uses_canonical_imports() -> None:
    source = LOGOS_RUN_TESTS.read_text(encoding="utf-8")

    assert "spec_from_file_location" not in source
    assert "os.chdir(" not in source
    assert "ensure_project_root_on_sys_path" in source
    assert "from organs.D_Logos.organs.req_manager import (" in source
    assert (
        "from organs.D_Logos.organs.meta_validate import MetaValidateEngine, ValidationStatus"
        in source
    )
    assert "from organs.D_Logos.organs.meta_evolve import (" in source
    assert "import organs.D_Logos.organs.cli as logos_cli" in source


def test_logos_verify_maturity_uses_canonical_imports() -> None:
    source = LOGOS_VERIFY_MATURITY.read_text(encoding="utf-8")
    lines = source.splitlines()

    assert "spec_from_file_location" not in source
    assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
    assert "ensure_project_root_on_sys_path" in source
    assert "from organs.D_Logos.organs import (" in source


def test_logos_verify_maturity_runs_as_standalone_script() -> None:
    result = subprocess.run(
        [sys.executable, str(LOGOS_VERIFY_MATURITY)],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert result.returncode == 0, (
        f"verify_maturity.py failed with code {result.returncode}\n"
        f"STDOUT:\n{result.stdout}\n"
        f"STDERR:\n{result.stderr}"
    )
    assert "Traceback" not in result.stderr, result.stderr


def test_logos_internal_modules_do_not_carry_path_hack_residue() -> None:
    for module_path in LOGOS_INTERNAL_MODULES:
        source = module_path.read_text(encoding="utf-8")
        assert "sys.path.insert(" not in source, module_path.as_posix()


def test_logos_core_unit_tests_do_not_mutate_sys_path() -> None:
    for test_path in LOGOS_CORE_UNIT_TESTS:
        source = test_path.read_text(encoding="utf-8")
        assert "sys.path.insert(" not in source, test_path.as_posix()
