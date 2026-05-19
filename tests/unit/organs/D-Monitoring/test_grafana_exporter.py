from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: L3
Summary: Failing seam contract for Grafana exporter status collection ownership.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
SOURCE_PATH = PROJECT_ROOT / "organs" / "D_Monitoring" / "organs" / "grafana_exporter.py"


def test_grafana_exporter_uses_monitoring_system_status_seam() -> None:
    source = SOURCE_PATH.read_text(encoding="utf-8")

    assert "from organs.D_Monitoring.organs.system_status import collect_system_status" in source
    assert "from bin.bos_cli.status import collect_system_status" not in source
    assert "collect_system_status(verbose=False)" in source
