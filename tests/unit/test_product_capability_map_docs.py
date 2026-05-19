from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for the product capability map document.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DOC_PATH = PROJECT_ROOT / "docs/01-users/02-core-concepts/product-capability-map.md"


def test_product_capability_map_has_required_template_sections_and_scope_boundary() -> None:
    content = DOC_PATH.read_text(encoding="utf-8")

    assert content.startswith("---\n")
    assert "## 0. 形式化摘要 ≝" in content
    assert "## 🤖 AI Semantic Context" in content
    assert "# Product Capability Map" in content
    assert "This page is a capability map" in content
    assert "comprehensive-product-solution.md" in content
    assert "../../../PRODUCT_ARCHITECTURE.md" in content
    assert "../../../FEATURES_OVERVIEW.md" in content
    assert "../../../README.md" in content


def test_product_capability_map_covers_required_capability_families() -> None:
    content = DOC_PATH.read_text(encoding="utf-8")

    expected_sections = {
        "Task orchestration / execution": (
            "**Maturity**: `core`",
            "`bos task submit`",
            "../03-guides/cli-guide.md",
        ),
        "Memory / knowledge / harvest": (
            "**Maturity**: `mature`",
            "`bos memory query`",
            "../03-guides/canonical-routing-table.md",
        ),
        "Governance / approval / security": (
            "**Maturity**: `usable-but-narrow`",
            "`bos approval pending`",
            "../../03-operations/ops-governance-workflow.md",
        ),
        "Observability / monitoring": (
            "**Maturity**: `usable-but-narrow`",
            "`bos pulse --follow`",
            "../../03-operations/monitoring.md",
        ),
        "Federation / gateway": (
            "**Maturity**: `mature`",
            "`bos swarm nodes`",
            "../../03-operations/federation-productization-profile.md",
        ),
        "Extensions / plugins / MCP": (
            "**Maturity**: `emerging`",
            "`bos ext`",
            "../03-guides/extension-dev.md",
        ),
    }

    for section, required_snippets in expected_sections.items():
        assert f"## {section}" in content
        for snippet in required_snippets:
            assert snippet in content, (section, snippet)


def test_product_capability_map_contains_compact_capability_to_doc_table() -> None:
    content = DOC_PATH.read_text(encoding="utf-8")

    assert "## Capability → canonical doc" in content
    assert "| Capability | Canonical doc | Why this is the next stop |" in content
    assert "| Task submission & task state | [CLI Guide](../03-guides/cli-guide.md) |" in content
    assert "| Memory recall & knowledge lookup | [Canonical Routing Table](../03-guides/canonical-routing-table.md) |" in content
    assert "| Approvals & governed changes | [Ops Governance Workflow](../../03-operations/ops-governance-workflow.md) |" in content
    assert "| Live pulse, metrics, and topology evidence | [Monitoring](../../03-operations/monitoring.md) |" in content
    assert "| Federation rollout boundary | [Federation Productization Profile](../../03-operations/federation-productization-profile.md) |" in content
    assert "| Extensions, plugins, and MCP packaging | [Extension Development Guide](../03-guides/extension-dev.md) |" in content
