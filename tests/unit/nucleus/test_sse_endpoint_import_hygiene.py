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

from __future__ import annotations

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_sse_endpoint_test_uses_canonical_bos_daemon_imports() -> None:
    source = (PROJECT_ROOT / "tests/unit/nucleus/test_sse_endpoint.py").read_text(
        encoding="utf-8"
    )

    assert re.search(r"^\s*from bos_daemon\.api import", source, re.MULTILINE) is None
    assert "from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app" in source
    assert (
        "from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import sse_events_endpoint"
        in source
    )
