from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for Z-Spore bootloader and grand cycle source files.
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
# Test Spore Life Import Hygiene ≡ Test
# 内涵 ≝ {Test, Spore, Life, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSporeLifeImportHygiene)}
# 功能 ⊢ {Test_Spore, Spore_Life, Life_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_spore_life_sources_use_canonical_imports() -> None:
    bootloader_source = _source("nucleus/Z-Spore/init/bootloader.py")
    grand_cycle_source = _source("nucleus/Z-Spore/archetypes/life/grand_cycle.py")

    assert "from env_resolver import Config" not in bootloader_source

    assert "sys.path.append(" not in grand_cycle_source
    assert "from bootloader import ignition" not in grand_cycle_source
    assert "from env_resolver import Config" not in grand_cycle_source
    assert "from life_compiler import get_compiler" not in grand_cycle_source
    assert "from primordial_toolkit import Toolkit" not in grand_cycle_source
    assert "from refinement_daemon import Daemon as RefinementDaemon" not in grand_cycle_source
    assert "from nucleus.Z_Spore.init.bootloader import ignition" in grand_cycle_source
    assert "from nucleus.Z_Spore.engine.env_resolver import Config" in grand_cycle_source
    assert "def run_grand_cycle() -> None:" in grand_cycle_source
    assert 'if __name__ == "__main__":' in grand_cycle_source
    assert '"organs.D_Genesis.organs.life_compiler"' in grand_cycle_source
    assert '"organs.D_Genesis.organs.primordial_toolkit"' in grand_cycle_source
    assert '"organs.D_Execution.organs.engine.refinement_daemon"' in grand_cycle_source
