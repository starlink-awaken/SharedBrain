"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene coverage for syscall sovereign_shield.
Tags:
  - tests
  - nucleus
  - security
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]


def test_syscall_sovereign_shield_source_uses_canonical_rule_interceptor() -> None:
    source = (PROJECT_ROOT / "nucleus/Z-Microkernel/syscall/sovereign_shield.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert "importlib.util" not in source
    assert "from nucleus.Z_Microkernel.organs.sovereign_shield.rule_interceptor import (" in source
