from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Package import hygiene coverage for sovereign_shield.
Tags:
  - tests
  - nucleus
  - security
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Sovereign Shield Package ≡ Test
# 内涵 ≝ {Test, Sovereign, Shield, Package}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSovereignShieldPackage)}
# 功能 ⊢ {Test_Sovereign, Sovereign_Shield, Shield_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_sovereign_shield_package_exports_rule_interceptor_symbols() -> None:
    from nucleus.Z_Microkernel.organs.sovereign_shield import (  # noqa: PLC0415
        RuleInterceptor,
        interceptor_instance,
        sovereign_audit,
    )

    assert RuleInterceptor is not None
    assert interceptor_instance is not None
    assert callable(sovereign_audit)


def test_sovereign_shield_package_source_has_no_dead_access_controller_import() -> None:
    source = (PROJECT_ROOT / "nucleus/Z-Microkernel/organs/sovereign_shield/__init__.py").read_text(
        encoding="utf-8"
    )

    assert "access_controller" not in source
    assert (
        "from .rule_interceptor import RuleInterceptor, interceptor_instance, sovereign_audit"
        in source
    )
