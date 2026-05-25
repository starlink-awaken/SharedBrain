# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_entry_docs_define_sharedbrain_as_flagship_research_host() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8").lower()
    product_architecture = (PROJECT_ROOT / "PRODUCT_ARCHITECTURE.md").read_text(
        encoding="utf-8"
    ).lower()

    assert "default research/result-home path" in readme
    assert "first meaningful task" in product_architecture
    assert "journey backplanes" in product_architecture


def test_flagship_journey_blueprint_doc_exists_and_routes() -> None:
    blueprint = (
        PROJECT_ROOT / "docs/20-architecture/52-flagship-research-result-home-journey.md"
    ).read_text(encoding="utf-8")
    architecture_index = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    lowered_doc = blueprint.lower()
    lowered_index = architecture_index.lower()
    assert "# sharedbrain flagship research result-home journey" in lowered_doc
    assert "research/result-home journey" in lowered_doc
    assert "pallas" in lowered_doc
    assert "minerva" in lowered_doc
    assert "journey backplanes" in lowered_doc
    assert "52-flagship-research-result-home-journey.md" in lowered_index


def test_active_program_promotes_flagship_journey_truth() -> None:
    active_program = (
        PROJECT_ROOT
        / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8").lower()

    assert "52-flagship-research-result-home-journey.md" in active_program
    assert "flagship family journey" in active_program
    assert "research/result-home journey" in active_program
    assert "journey backplanes" in active_program


def test_flagship_journey_blueprint_stays_on_path_and_backplanes() -> None:
    blueprint = (
        PROJECT_ROOT / "docs/20-architecture/52-flagship-research-result-home-journey.md"
    ).read_text(encoding="utf-8").lower()

    assert "first meaningful family task" in blueprint
    assert "journey backplanes" in blueprint
    assert "one-way-in handoff" not in blueprint
    assert "result-home object" not in blueprint
