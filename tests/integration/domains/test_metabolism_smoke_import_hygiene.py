from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration/domains
Summary: Import hygiene guardrail for metabolism domain integration tests.
Tags:
  - tests
  - integration
  - metabolism
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Metabolism Smoke Import Hygiene ≡ Test
# 内涵 ≝ {Test, Metabolism, Smoke, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetabolismSmokeImportHygiene)}
# 功能 ⊢ {Test_Metabolism, Metabolism_Smoke, Smoke_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_metabolism_smoke_avoids_path_append() -> None:
    source = (PROJECT_ROOT / "tests/integration/domains/test_metabolism_smoke.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.append" not in source
    assert "from organs.D_Execution.organs.intent_digestor import Digestor" in source
