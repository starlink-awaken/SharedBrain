from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for async utils tests.
Tags:
  - tests
  - nucleus
  - async
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Async Utils Import Hygiene ≡ Test
# 内涵 ≝ {Test, Async, Utils, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAsyncUtilsImportHygiene)}
# 功能 ⊢ {Test_Async, Async_Utils, Utils_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_async_utils_test_uses_canonical_imports() -> None:
    source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_async_utils.py"
    ).read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert re.search(r"^\s*from async_utils import", source, re.MULTILINE) is None
    assert (
        "from nucleus.Z_Microkernel.organs.async_utils import run_async, run_sync, with_timeout"
        in source
    )
