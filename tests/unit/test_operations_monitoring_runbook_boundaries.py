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


def test_runbook_keeps_executable_procedure_ownership_and_hands_observability_context_to_monitoring() -> None:
    runbook = _read_doc("docs/03-operations/runbook.md")
    runbook_lower = runbook.lower()
    intro = runbook_lower.split("# b-os operations runbook", 1)[1].split("## 🗺️ 位置与职责", 1)[0]
    observability = runbook_lower.split("## observability acceptance (cli-first)", 1)[1].split(
        "## governance closure handoff", 1
    )[0]

    assert "canonical executable path" in runbook_lower
    assert "continuity chain" in runbook_lower
    assert (
        "docs/03-operations/monitoring.md" in intro or "docs/03-operations/monitoring.md" in observability
    ), "runbook should explicitly hand observability context to monitoring.md from its intro or observability acceptance section"
    assert (
        ("switch to `docs/03-operations/monitoring.md`" in intro)
        or ("route to `docs/03-operations/monitoring.md`" in intro)
        or ("switch to `docs/03-operations/monitoring.md`" in observability)
        or ("route to `docs/03-operations/monitoring.md`" in observability)
    ), "runbook should use explicit handoff language when observability context belongs in monitoring.md"
