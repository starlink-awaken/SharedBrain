from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for core bootstrap and daemon shell tests.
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
# Test Bootstrap Core Import Hygiene ≡ Test
# 内涵 ≝ {Test, Bootstrap, Core, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBootstrapCoreImportHygiene)}
# 功能 ⊢ {Test_Bootstrap, Bootstrap_Core, Core_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_bootstrap_core_tests_use_canonical_imports() -> None:
    membrane_core = _source("tests/unit/nucleus/Z-Spore/test_base_membrane_core.py")
    bootstrap_core = _source("tests/unit/nucleus/Z-Spore/test_bootstrap_core.py")
    daemon_core = _source("tests/unit/nucleus/Z-Spore/engine/test_agent_daemon_core.py")

    for source in (membrane_core, bootstrap_core, daemon_core):
        assert "sys.path.insert" not in source

    assert (
        "from nucleus.Z_Spore.init.base_membrane import BaseMembrane, _SandboxManager"
        in membrane_core
    )
    assert "from nucleus.Z_Spore.bootstrap import LinkManager, genesis_reboot" in bootstrap_core
    assert "from nucleus.Z_Spore.interfaces.synapse import (" in daemon_core
