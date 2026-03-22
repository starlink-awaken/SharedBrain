"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrail for strategy documentation metadata quality.
Authority: docs/AGENTS.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_strategy_roadmap_doc_has_real_metadata() -> None:
    content = (PROJECT_ROOT / "docs/10-strategy/10-evolution-roadmap-2026.md").read_text(
        encoding="utf-8"
    )

    assert "[待补充" not in content
    assert "Type: Unknown" not in content
    assert "Owner: '@Unassigned'" not in content
