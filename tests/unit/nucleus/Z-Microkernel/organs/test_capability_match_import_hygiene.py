"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for capability match routing tests.
Tags:
  - tests
  - nucleus
  - synapse-router
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_capability_match_uses_canonical_imports() -> None:
    source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_capability_match.py"
    ).read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert re.search(r"^\s*import os$", source, re.MULTILINE) is None
    assert re.search(r"^\s*import sys$", source, re.MULTILINE) is None
    assert "from nucleus.interfaces import AgentCard, MessageEnvelope" in source
    assert "from nucleus.Z_Microkernel.organs.synapse_router import RoutingStrategy, SynapseRouter" in source
