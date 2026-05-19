from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: L3
Summary: Failing seam contract for shared system-status collection ownership.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from importlib import import_module

from bin.bos_cli import status as cli_status


def test_monitoring_system_status_seam_exposes_collect_system_status() -> None:
    seam_module = import_module("organs.D_Monitoring.organs.system_status")

    assert callable(seam_module.collect_system_status)


def test_monitoring_system_status_seam_matches_cli_status_contract_shape() -> None:
    seam_module = import_module("organs.D_Monitoring.organs.system_status")

    seam_data = seam_module.collect_system_status(verbose=False)
    cli_data = cli_status.collect_system_status(verbose=False)

    assert set(seam_data) == set(cli_data)
    assert [
        sorted(domain.keys()) for domain in seam_data["domains"] if isinstance(domain, dict)
    ] == [sorted(domain.keys()) for domain in cli_data["domains"] if isinstance(domain, dict)]
