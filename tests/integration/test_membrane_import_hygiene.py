"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrail for membrane integration tests.
Tags:
  - tests
  - integration
  - membrane
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_membrane_integration_avoids_root_path_injection() -> None:
    source = (PROJECT_ROOT / "tests/integration/test_membrane_integration.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert "from nucleus.Z_Spore.init.base_membrane import BaseMembrane" in source
