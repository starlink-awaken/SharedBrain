from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Focused boundary guard for monitoring staying an observability projection and handing execution and closure away.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read_doc(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_monitoring_keeps_projection_semantics_and_hands_execution_and_closure_without_reference_dump() -> None:
    monitoring = _read_doc("docs/03-operations/monitoring.md")
    monitoring_lower = monitoring.lower()

    assert "projection" in monitoring_lower
    assert "truth" in monitoring_lower
    assert "docs/03-operations/runbook.md" in monitoring
    assert "use the runbook to act" in monitoring_lower
    assert "ops-governance-workflow.md" in monitoring, (
        "monitoring.md should hand closure and evidence filing to ops-governance-workflow.md"
    )
    assert (
        "governance closure" in monitoring_lower
        or "evidence filing" in monitoring_lower
        or "post-incident" in monitoring_lower
    ), "monitoring.md should hand closure semantics to the governance workflow"
    assert "### prefix map" not in monitoring_lower
    assert "grafanaexporter" not in monitoring_lower
    assert "opentelemetry integration" not in monitoring_lower
    assert "targets: ['localhost:9090']" not in monitoring
    assert "export grafana dashboard json" not in monitoring_lower
