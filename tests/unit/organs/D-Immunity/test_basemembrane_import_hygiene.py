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
# Test Basemembrane Import Hygiene ≡ Test
# 内涵 ≝ {Test, Basemembrane, Import, Hygiene}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestBasemembraneImportHygiene)}
# 功能 ⊢ {Test_Basemembrane, Basemembrane_Import, Import_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: test
# status: active
# ---

from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]

TARGETS = (
    "tests/unit/organs/D-Immunity/test_m2_security_reliability.py",
    "tests/unit/organs/D-Immunity/test_phagocyte_audit.py",
)

LEGACY_MODULES = (
    "nucleus.Z_Microkernel.gateways.base_membrane",
    "nucleus.Z_Microkernel.membrane.base_membrane",
)

CANONICAL_MODULE = "nucleus.Z_Microkernel.organs.base_membrane"


def test_dimmunity_targeted_tests_use_canonical_basemembrane_imports() -> None:
    for relative_path in TARGETS:
        contents = (ROOT / relative_path).read_text(encoding="utf-8")
        for legacy_module in LEGACY_MODULES:
            assert legacy_module not in contents, (
                f"{relative_path} still uses legacy BaseMembrane path: {legacy_module}"
            )
        assert CANONICAL_MODULE in contents, (
            f"{relative_path} should use canonical BaseMembrane path"
        )
