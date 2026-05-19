from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dharvest Demo Import Hygiene ≡ Test
# 内涵 ≝ {Test, Dharvest, Demo, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDharvestDemoImportHygiene)}
# 功能 ⊢ {Test_Dharvest, Dharvest_Demo, Demo_Init}
# =============================================================================


from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGETS = (
    ROOT / "organs/D_Harvest/demo_full_pipeline.py",
    ROOT / "organs/D_Harvest/demo_e2e_pipeline.py",
)


def test_dharvest_demos_use_bootstrap_helper_instead_of_sys_path_insert() -> None:
    for path in TARGETS:
        source = path.read_text(encoding="utf-8")
        assert "ensure_project_root_on_sys_path()" in source, path.as_posix()
        assert "sys.path.insert(" not in source, path.as_posix()
