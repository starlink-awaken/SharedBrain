from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for the user journeys and stories tutorial router document.
Authority: docs/AGENTS.md
---
"""

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DOC_PATH = PROJECT_ROOT / "docs/01-users/03-tutorials/user-journeys-and-stories.md"


def test_user_journeys_and_stories_doc_routes_goals_without_command_duplication() -> None:
    assert DOC_PATH.exists(), f"Missing document: {DOC_PATH.relative_to(PROJECT_ROOT)}"

    content = DOC_PATH.read_text(encoding="utf-8")

    for required_frontmatter_line in (
        "Type:",
        "Status:",
        "Owner:",
        "Updated:",
        "Authority:",
        "Layer:",
        "Summary:",
        "Tags:",
    ):
        assert required_frontmatter_line in content

    for required_section in (
        "# User Journeys and Stories",
        "## Who this guide is for",
        "## How to use this router",
        "## Journey stages",
        "## User types and representative stories",
        "## Goal-based routes",
        "## Success outcomes and next steps",
    ):
        assert required_section in content

    for stage in (
        "Discover",
        "Install",
        "First Success",
        "Daily Use",
        "Governance/Scale",
        "Ecosystem Expansion",
    ):
        assert stage in content

    for audience in (
        "new user",
        "developer/builder",
        "platform/operator",
        "governance owner",
        "ecosystem extender",
    ):
        assert audience in content

    stories = re.findall(r"As an? [^\n]+, I want [^\n]+, so that [^\n]+", content)
    assert len(stories) >= 5

    for canonical_path in (
        "../../../QUICKSTART.md",
        "../01-getting-started/01-installation.md",
        "../01-getting-started/03-first-task.md",
        "../03-guides/comprehensive-user-guide.md",
        "../03-guides/cli-guide.md",
        "../03-guides/role-ecosystem-packaging.md",
        "../03-guides/canonical-routing-table.md",
        "../02-user-manual/user-manual.md",
        "../../03-operations/runbook.md",
        "../../04-releases/README.md",
    ):
        assert canonical_path in content

    assert "Use this page to choose the right path for your goal" in content
    assert "This page intentionally avoids step-by-step command walkthroughs" in content
    assert "```" not in content
    assert 'bos task submit --intent "echo Hello, SharedBrain!" --yes' not in content
    assert "bin/bos init" not in content
