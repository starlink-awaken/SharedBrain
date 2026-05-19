from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for wave-22 security smoke tests.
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
# Test Security Smoke Import Hygiene ≡ Test
# 内涵 ≝ {Test, Security, Smoke, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSecuritySmokeImportHygiene)}
# 功能 ⊢ {Test_Security, Security_Smoke, Smoke_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_security_smoke_uses_canonical_imports() -> None:
    source = (PROJECT_ROOT / "tests/unit/nucleus/test_m22_security_smoke.py").read_text(
        encoding="utf-8"
    )

    assert "spec_from_file_location" not in source
    assert "module_from_spec" not in source
    assert '_try_import("nucleus.Z_Microkernel.syscall.security_manager")' in source
