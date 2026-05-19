from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for discoverability of the product capability map and user journeys docs.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_docs_hub_and_user_index_link_new_product_docs() -> None:
    docs_hub = _read("docs/README.md")
    users_index = _read("docs/01-users/README.md")

    assert (
        "[Product Capability Map](01-users/02-core-concepts/product-capability-map.md)"
        in docs_hub
    )
    assert (
        "[User Journeys and Stories](01-users/03-tutorials/user-journeys-and-stories.md)"
        in docs_hub
    )

    assert "[Product Capability Map](02-core-concepts/product-capability-map.md)" in users_index
    assert "capability map" in users_index.lower()
    assert "not a replacement overview" in users_index.lower()

    assert "[User Journeys and Stories](03-tutorials/user-journeys-and-stories.md)" in users_index
    assert "tutorial router" in users_index.lower()


def test_section_indexes_route_readers_to_new_product_docs() -> None:
    core_concepts_index = _read("docs/01-users/02-core-concepts/README.md")
    tutorials_index = _read("docs/01-users/03-tutorials/README.md")

    assert "[Product Capability Map](product-capability-map.md)" in core_concepts_index
    assert "capability taxonomy" in core_concepts_index.lower()
    assert "not a replacement overview" in core_concepts_index.lower()

    assert "[User Journeys and Stories](user-journeys-and-stories.md)" in tutorials_index
    assert "choose the right path" in tutorials_index.lower()
    assert "goal" in tutorials_index.lower()
