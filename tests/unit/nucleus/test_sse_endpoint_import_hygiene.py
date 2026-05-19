from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for SSE endpoint tests.
Tags:
  - tests
  - nucleus
  - bos-daemon
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Sse Endpoint Import Hygiene ≡ Test
# 内涵 ≝ {Test, Sse, Endpoint, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSseEndpointImportHygiene)}
# 功能 ⊢ {Test_Sse, Sse_Endpoint, Endpoint_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_sse_endpoint_test_uses_canonical_bos_daemon_imports() -> None:
    source = (PROJECT_ROOT / "tests/unit/nucleus/bos_daemon/test_sse_endpoint.py").read_text(
        encoding="utf-8"
    )

    assert re.search(r"^\s*from bos_daemon\.api import", source, re.MULTILINE) is None
