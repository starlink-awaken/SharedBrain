from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: tests/unit
Summary: >
  Freezes a consistent starter-pack view across the plugin, MCP, and federation
  entrypoint docs so each surface exposes starter mode, starter asset, minimal
  modification points, smoke validation, rollback, and readiness/proof cues.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PLUGIN_DOC = PROJECT_ROOT / "docs/02-developers/04-plugin-dev/plugin-migration.md"
MCP_DOC = PROJECT_ROOT / "docs/02-developers/03-api/66-mcp-resources-and-prompts.md"
FEDERATION_DOC = PROJECT_ROOT / "docs/03-operations/federation-productization-profile.md"


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_plugin_doc_has_starter_pack_section() -> None:
    content = _text(PLUGIN_DOC)
    assert "Starter Pack at a Glance" in content
    assert "Minimal modification points" in content
    assert "config/plugins/examples/file_reader/" in content


def test_mcp_doc_has_starter_pack_section() -> None:
    content = _text(MCP_DOC)
    assert "Starter Pack at a Glance" in content
    assert "demos/examples/ecosystem/mcp_minimal/" in content
    assert "Minimal modification points" in content
    assert "directory_sample" in content


def test_federation_doc_has_starter_pack_section() -> None:
    content = _text(FEDERATION_DOC)
    assert "Starter Pack at a Glance" in content
    assert "demos/examples/ecosystem/federation_single_node/" in content
    assert "Minimal modification points" in content
    assert "directory_sample" in content
    assert "single-node-baseline" in content
