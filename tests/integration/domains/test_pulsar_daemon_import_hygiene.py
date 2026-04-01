"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration/domains
Summary: Import hygiene guardrail for daemon health integration tests.
Tags:
  - tests
  - integration
  - daemon
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_pulsar_daemon_health_avoids_path_injection_and_file_loader() -> None:
    source = (PROJECT_ROOT / "tests/integration/domains/test_pulsar_daemon_health.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.append" not in source
    assert "spec_from_file_location" not in source
    assert "from nucleus.Z_Microkernel.infrastructure.bos_daemon import api" in source
