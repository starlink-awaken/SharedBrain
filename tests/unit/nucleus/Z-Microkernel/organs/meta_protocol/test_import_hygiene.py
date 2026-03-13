"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for source-tree meta-protocol smoke tests.
Tags:
  - tests
  - nucleus
  - meta-protocol
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[6]


def test_meta_protocol_source_smoke_uses_canonical_imports() -> None:
    source = (
        PROJECT_ROOT / "nucleus/Z-Microkernel/organs/meta_protocol/test_basic.py"
    ).read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert (
        'importlib.import_module("nucleus.Z_Microkernel.organs.meta_protocol.service")'
        in source
    )
    assert (
        'importlib.import_module("nucleus.Z_Microkernel.organs.meta_protocol.worker")'
        in source
    )
