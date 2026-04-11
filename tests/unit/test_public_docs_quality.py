"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for public user-guide and operations documentation quality.
Authority: docs/AGENTS.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PUBLIC_DOCS = [
    "docs/30-user-guides/33-cli-guide.md",
    "docs/40-operations/40-prerequisites.md",
    "docs/40-operations/42-deployment-guide.md",
    "docs/40-operations/43-slo-baseline.md",
    "docs/40-operations/46-health-check-guide.md",
    "docs/40-operations/46-runbook.md",
    "docs/40-operations/60-troubleshooting-guide.md",
]


def test_public_docs_do_not_ship_template_placeholders() -> None:
    for relative_path in PUBLIC_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path


def test_public_docs_indexes_point_to_live_entrypoints() -> None:
    user_guides_index = (PROJECT_ROOT / "docs/30-user-guides/README.md").read_text(encoding="utf-8")
    operations_index = (PROJECT_ROOT / "docs/40-operations/README.md").read_text(encoding="utf-8")

    assert "[33-cli-guide.md](33-cli-guide.md)" in user_guides_index
    assert "coming — Track 1" not in user_guides_index

    assert "[42-deployment-guide.md](42-deployment-guide.md)" in operations_index
    assert "[46-runbook.md](46-runbook.md)" in operations_index
    assert "[43-slo-baseline.md](43-slo-baseline.md)" in operations_index
    assert "45-detailed-deployment.md" not in operations_index
    assert "50-deployment-guide.md" not in operations_index


def test_cli_docs_explain_primary_and_compatibility_surfaces() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    cli_guide = (PROJECT_ROOT / "docs/01-users/03-guides/cli-guide.md").read_text(encoding="utf-8")
    runbook = (PROJECT_ROOT / "docs/03-operations/runbook.md").read_text(encoding="utf-8")

    assert "./bin/bos pulse --follow" in readme

    assert "Primary live observability stream" in cli_guide
    assert "Compatibility alias for `bos pulse --follow`" in cli_guide
    assert "Extension lifecycle across market, Git, and federation" in cli_guide
    assert "Local SynapsePlugin packaging and installation" in cli_guide

    assert "Use `bos pulse --follow` for canonical live monitoring." in runbook
    assert "`bos monitor` remains available as a compatibility alias." in runbook
