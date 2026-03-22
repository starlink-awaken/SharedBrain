"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrail for monitoring integration tests.
Tags:
  - tests
  - integration
  - monitoring
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_monitoring_integration_tests_avoid_path_bootstrap() -> None:
    source = (PROJECT_ROOT / "tests/integration/test_p15_sla_integration.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert "from organs.D_Monitoring.organs.sla_calculator import SLACalculator" in source
    assert "from organs.D_Monitoring.organs.slo_recorder import SLORecorder" in source
