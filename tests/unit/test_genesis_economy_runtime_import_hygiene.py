"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrail for canonical runtime imports in Genesis and Economy organs.
Tags:
  - tests
  - unit
  - genesis
  - economy
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TARGETS = [
    "organs/D-Genesis/organs/performance_scorer.py",
    "organs/D-Genesis/organs/archetype_writer.py",
    "organs/D-Genesis/organs/crystallization_gate.py",
    "organs/D-Economy/organs/quality_judge.py",
    "organs/D-Economy/organs/nectar_engine.py",
    "organs/D-Economy/organs/economic_governor.py",
    "organs/D-Economy/organs/energy_optimizer.py",
]


def test_genesis_and_economy_runtime_modules_avoid_path_injection() -> None:
    for relative_path in TARGETS:
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "sys.path.insert" not in source, relative_path
        assert "from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane" in source
