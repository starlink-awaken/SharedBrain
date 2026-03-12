"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for daemon contract tests.
Tags:
  - tests
  - nucleus
  - bos-daemon
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_daemon_contract_tests_require_canonical_imports() -> None:
    source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/test_daemon_startup_contract.py"
    ).read_text(encoding="utf-8")

    assert "except ImportError" not in source
    assert "pytest.skip" not in source
    assert (
        "from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app"
        in source
    )
