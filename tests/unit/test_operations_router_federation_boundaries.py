from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Focused boundary guards for the operations router and federation profile docs.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_ops_readme_stays_router_and_hands_off_ecosystem_packet() -> None:
    content = _read("docs/03-operations/README.md")

    assert "federation-productization-profile.md" in content
    assert "ecosystem-productization-profile.md" in content
    assert "## Ecosystem productization docs" not in content
    assert "Runtime core default path" not in content


def test_federation_profile_stays_federation_specific_and_links_packet_docs() -> None:
    content = _read("docs/03-operations/federation-productization-profile.md")

    assert "## Tier summary" in content
    assert "## Federation Golden Path" in content
    assert "ecosystem-productization-profile.md" in content
    assert "ecosystem-governance-readiness.md" in content
    assert "ecosystem-rollback-runbook.md" in content
    assert "## Ecosystem boundary notice" not in content
    assert "## Fail-close and rollback" not in content
