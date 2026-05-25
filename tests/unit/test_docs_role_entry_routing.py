from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for role-entry routing, canonical source maps, and truth/process/history boundary labels.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_docs_hub_exposes_role_entry_and_canonical_source_map() -> None:
    docs_hub = _read("docs/README.md")

    assert "## Choose your path" in docs_hub
    assert "New user" in docs_hub
    assert "Developer" in docs_hub
    assert "Operator" in docs_hub
    assert "Governance owner" in docs_hub
    assert "## Canonical Source Map" in docs_hub
    assert "| Product |" in docs_hub
    assert "| Architecture |" in docs_hub
    assert "| Operations |" in docs_hub
    assert "| FAQ |" in docs_hub
    assert "| Governance / truth |" in docs_hub
    assert "## Boundary labels" in docs_hub
    assert "**Truth / Canonical**" in docs_hub
    assert "**Process / In Flight**" in docs_hub
    assert "**History / Compatibility**" in docs_hub


def test_role_entry_docs_keep_consistent_source_map_and_evidence_routes() -> None:
    users = _read("docs/01-users/README.md")
    developers = _read("docs/02-developers/README.md")
    operations = _read("docs/03-operations/README.md")
    releases = _read("docs/04-releases/README.md")
    whitepaper = _read("docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md")

    for content in (users, developers, operations, releases):
        assert "## Canonical Source Map" in content
        assert "| Product |" in content
        assert "| Architecture |" in content
        assert "| Operations |" in content
        assert "| FAQ |" in content
        assert "| Governance / truth |" in content
        assert "## Route class" in content
        assert "**Truth / Canonical**" in content
        assert "**Process / In Flight**" in content
        assert "**History / Compatibility**" in content

    assert "## Role entry" in users
    assert "analysis/wave5_evidence/S01_cli_init.log" in users

    assert "## Role entry" in developers
    assert "analysis/wave5_evidence/S03_bos_uri_cross_domain.log" in developers

    assert "## Role entry" in operations
    assert "analysis/wave5_evidence/S16_governance_observability_bridge.log" in operations

    assert "## Role entry" in releases
    assert "analysis/wave5_evidence/S04_governance_flow.log" in releases
    assert "analysis/wave5_evidence/S18_e2e_fullchain.log" in releases

    assert "### 13.1 Canonical Source Map" in whitepaper
    assert "### 13.2 Role entry mirror" in whitepaper
    assert "### 13.3 Truth / Process / History boundary" in whitepaper


def test_role_entry_routes_expose_scenario_proof_status() -> None:
    docs_hub = _read("docs/README.md")
    users = _read("docs/01-users/README.md")
    developers = _read("docs/02-developers/README.md")
    operations = _read("docs/03-operations/README.md")
    releases = _read("docs/04-releases/README.md")
    whitepaper = _read("docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md")

    assert "## Scenario proof status" in docs_hub
    assert "| New user |" in docs_hub
    assert "| Developer |" in docs_hub
    assert "| Operator |" in docs_hub
    assert "| Governance owner |" in docs_hub
    assert "available" in docs_hub.lower()

    assert "Proof status: available" in users
    assert "Proof status: available" in developers
    assert "Proof status: available" in operations
    assert "Proof status: available" in releases

    assert "### 13.2 Role entry mirror" in whitepaper
    assert "Proof status: available" in whitepaper


def test_docs_hub_stays_on_human_docs_routing_not_repo_positioning() -> None:
    docs_hub = _read("docs/README.md").lower()

    assert "## choose your path" in docs_hub
    assert "## canonical source map" in docs_hub
    assert "digital lifeform" not in docs_hub
    assert "bin/bos task submit" not in docs_hub


def test_user_index_stays_on_user_route_not_global_role_hub() -> None:
    users = _read("docs/01-users/README.md").lower()

    assert "## recommended reading order" in users
    assert "## i want to..." in users
    assert "developer" not in users
    assert "operator" not in users
