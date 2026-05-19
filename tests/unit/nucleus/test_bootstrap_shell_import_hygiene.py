from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for bootstrap and membrane shell tests.
Tags:
  - tests
  - nucleus
  - z-spore
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Bootstrap Shell Import Hygiene ≡ Test
# 内涵 ≝ {Test, Bootstrap, Shell, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBootstrapShellImportHygiene)}
# 功能 ⊢ {Test_Bootstrap, Bootstrap_Shell, Shell_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_bootstrap_shell_tests_use_canonical_imports() -> None:
    sandbox_source = _source("tests/unit/nucleus/Z-Microkernel/engine/test_sandbox_manager.py")
    membrane_source = _source("tests/unit/nucleus/Z-Spore/test_base_membrane.py")
    bootstrap_source = _source("tests/unit/nucleus/Z-Spore/test_bootstrap.py")

    for source in (sandbox_source, membrane_source, bootstrap_source):
        assert "sys.path.insert" not in source

    assert "from nucleus.Z_Spore.init.base_membrane import _SandboxManager" in sandbox_source
    assert "from nucleus.Z_Spore.init.base_membrane import (" in membrane_source
    assert "from nucleus.Z_Spore.bootstrap import LinkManager, genesis_reboot" in bootstrap_source
