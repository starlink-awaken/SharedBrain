from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for bos_daemon package and archetype proxy tests.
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
# Test Package Shell Import Hygiene ≡ Test
# 内涵 ≝ {Test, Package, Shell, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPackageShellImportHygiene)}
# 功能 ⊢ {Test_Package, Package_Shell, Shell_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_package_shell_tests_use_canonical_imports() -> None:
    package_source = _source("tests/unit/nucleus/bos_daemon/test_package_imports.py")
    archetype_source = _source("tests/unit/nucleus/Z-Spore/archetypes/test_archetype_proxies.py")

    assert "sys.path.insert" not in package_source
    assert "spec_from_file_location" not in package_source
    assert (
        'importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon")'
        in package_source
    )

    assert "sys.path.insert" not in archetype_source
    assert "from nucleus.Z_Spore.archetypes.organs.tool_dispatcher import (" in archetype_source
    assert "from nucleus.Z_Spore.archetypes.organs.agent_orchestrator import (" in archetype_source
