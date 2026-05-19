from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for root and engine nucleus shell tests.
Tags:
  - tests
  - nucleus
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Misc Import Hygiene ≡ Test
# 内涵 ≝ {Test, Misc, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMiscImportHygiene)}
# 功能 ⊢ {Test_Misc, Misc_Import, Import_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_misc_nucleus_shell_tests_use_canonical_imports() -> None:
    project_paths_source = _source("tests/unit/nucleus/test_project_paths.py")
    link_manager_source = _source("tests/unit/nucleus/Z-Microkernel/engine/test_link_manager.py")

    assert "spec_from_file_location" not in project_paths_source
    assert 'importlib.import_module("nucleus.Z_Microkernel.organs.paths")' in project_paths_source

    assert "sys.path.insert" not in link_manager_source
    assert "except ImportError" not in link_manager_source
    assert "from nucleus.Z_Spore.bootstrap import LinkManager" in link_manager_source


def test_nucleus_conftest_uses_shared_bootstrap_for_shadow_package_priority() -> None:
    conftest_source = _source("tests/unit/nucleus/conftest.py")

    assert "importlib.import_module(" in conftest_source
    assert '"tests.unit.bootstrap"' in conftest_source
    assert "ensure_nucleus_paths_on_sys_path" in conftest_source
    assert "sys.path.insert(0" not in conftest_source
