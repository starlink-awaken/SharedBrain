from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
Summary: Truthfulness tests for bos status test inventory reporting.
---
"""

from pathlib import Path


def test_collect_system_status_reports_unverified_test_inventory() -> None:
    from bin.bos_cli.status import PROJECT_ROOT, collect_system_status

    data = collect_system_status()

    expected_files = sum(1 for _ in (PROJECT_ROOT / "tests").rglob("test_*.py"))

    assert data["tests_status"] == "unverified"
    assert data["tests_discovered"] == expected_files
    assert data["tests_discovered"] < 2000


def test_status_text_does_not_claim_passing_tests_when_not_executed(capsys) -> None:
    from bin.bos_cli.status import _render_status_text

    _render_status_text(
        {
            "health": "DEGRADED",
            "domains_active": 1,
            "domains_total": 10,
            "uptime": "running",
            "tests_status": "unverified",
            "tests_discovered": 448,
            "domains": [],
            "alerts": {"active": 0, "subsystem_available": False},
            "workers": {"count": 0, "subsystem_available": False},
            "evolution": {"available": False},
        }
    )

    out = capsys.readouterr().out

    assert "passing" not in out
    assert "unverified" in out
    assert "448" in out


def test_collect_system_status_avoids_db_backed_probe_initialization(monkeypatch) -> None:
    import organs.D_Governance.organs.evolution_metrics as evolution_module
    import organs.D_Monitoring.organs.alert_router as alert_module
    import organs.D_Monitoring.organs.metrics_collector as metrics_module

    from bin.bos_cli.status import collect_system_status

    counts = {"metrics": 0, "alerts": 0, "evolution": 0}

    class GuardMetricsCollector:
        def __init__(self) -> None:
            counts["metrics"] += 1

    class GuardAlertRouter:
        def __init__(self) -> None:
            counts["alerts"] += 1

    class GuardEvolutionMetrics:
        def __init__(self) -> None:
            counts["evolution"] += 1

    monkeypatch.setattr(metrics_module, "MetricsCollector", GuardMetricsCollector)
    monkeypatch.setattr(alert_module, "AlertRouter", GuardAlertRouter)
    monkeypatch.setattr(evolution_module, "EvolutionMetrics", GuardEvolutionMetrics)

    collect_system_status()

    assert counts == {"metrics": 0, "alerts": 0, "evolution": 0}
