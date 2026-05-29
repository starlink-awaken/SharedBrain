# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_entry_docs_separate_activation_chain_from_flagship_scenario() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8").lower()
    product_architecture = (PROJECT_ROOT / "PRODUCT_ARCHITECTURE.md").read_text(
        encoding="utf-8"
    ).lower()

    assert "runtime-home activation chain" in readme
    assert "flagship research journey" in readme
    assert "family-complete scenario" in product_architecture
    assert "minerva + sophia + kronos + ssot" in product_architecture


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
    assert "minerva" in lowered_doc
    assert "54-flagship-research-journey-contract.md" not in lowered_doc
    assert "52-flagship-research-result-home-journey.md" in lowered_index
    assert "runtime-home activation chain" in lowered_doc
    assert "52-flagship-research-result-home-journey.md" in lowered_index


def test_active_program_promotes_the_approved_flagship_chain() -> None:
    active_program = (
        PROJECT_ROOT
        / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8").lower()

    assert "52-flagship-research-result-home-journey.md" in active_program
    assert "flagship research journey" in active_program
    assert "runtime-home activation chain" in active_program
    assert "minerva + sophia + kronos + ssot" in active_program
    assert "pallas / minerva / ontoderive / agora / kos" not in active_program


def test_flagship_journey_blueprint_tracks_primary_chain_and_supported_surfaces() -> None:
    blueprint = (
        PROJECT_ROOT / "docs/20-architecture/52-flagship-research-result-home-journey.md"
    ).read_text(encoding="utf-8").lower()

    assert "runtime-home activation chain" in blueprint
    assert "minerva" in blueprint
    assert "sophia" in blueprint
    assert "kronos" in blueprint
    assert "ssot" in blueprint
    assert "agora" in blueprint
    assert "gateway" in blueprint
    assert "pallas" not in blueprint
    assert "first meaningful family task" not in blueprint
