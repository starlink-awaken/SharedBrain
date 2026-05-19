from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for resource lock unit tests.
Tags:
  - tests
  - nucleus
  - immunity
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Resource Lock Import Hygiene ≡ Test
# 内涵 ≝ {Test, Resource, Lock, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestResourceLockImportHygiene)}
# 功能 ⊢ {Test_Resource, Resource_Lock, Lock_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_resource_lock_test_uses_canonical_imports() -> None:
    source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_resource_lock.py"
    ).read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert re.search(r"^\s*from resource_lock import", source, re.MULTILINE) is None
    assert "from organs.D_Immunity.organs.resource_lock import ResourceLockRegistry" in source
