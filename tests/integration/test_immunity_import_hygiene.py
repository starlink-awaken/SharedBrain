from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrail for D-Immunity integration tests.
Tags:
  - tests
  - integration
  - immunity
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Immunity Import Hygiene ≡ Test
# 内涵 ≝ {Test, Immunity, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestImmunityImportHygiene)}
# 功能 ⊢ {Test_Immunity, Immunity_Import, Import_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_syntax_auditor_uses_canonical_immunity_imports() -> None:
    source = (PROJECT_ROOT / "tests/integration/test_syntax_auditor.py").read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert "spec_from_file_location" not in source
    assert "from organs.D_Immunity.organs.audit_result import AuditResult" in source
    assert "from organs.D_Immunity.organs.syntax_auditor import SyntaxAuditor" in source
