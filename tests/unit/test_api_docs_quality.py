"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for public API documentation metadata quality.
Authority: docs/AGENTS.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

API_DOCS = [
    "docs/60-api/60-bos-capabilities-catalog.md",
    "docs/60-api/64-tool-registry-and-tool-calling.md",
    "docs/60-api/65-monitoring-and-observability.md",
    "docs/60-api/66-mcp-resources-and-prompts.md",
    "docs/60-api/67-memory-api-reference.md",
]


def test_api_docs_do_not_ship_template_placeholders() -> None:
    for relative_path in API_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
