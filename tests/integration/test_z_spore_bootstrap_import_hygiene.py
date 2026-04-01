"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrail for the Z-Spore bootstrap integration suite.
Tags:
  - tests
  - integration
  - z-spore
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_z_spore_bootstrap_avoids_path_injection_and_file_loader() -> None:
    source = (PROJECT_ROOT / "tests/integration/test_z_spore_bootstrap.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert "spec_from_file_location" not in source
    assert 'importlib.import_module(f"nucleus.Z_Spore.engine.' in source
