# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_entry_docs_define_sharedbrain_as_operator_home() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8").lower()
    product_architecture = (PROJECT_ROOT / "PRODUCT_ARCHITECTURE.md").read_text(
        encoding="utf-8"
    ).lower()

    assert "operator home" in readme
    assert "result-home object" in product_architecture
    assert "continue / recall / review loop" in product_architecture


def test_operator_home_blueprint_doc_exists_and_routes() -> None:
    blueprint = (
        PROJECT_ROOT / "docs/20-architecture/51-operator-home-blueprint.md"
    ).read_text(encoding="utf-8")
    architecture_index = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    lowered_doc = blueprint.lower()
    lowered_index = architecture_index.lower()
    assert "# sharedbrain operator home blueprint" in lowered_doc
    assert "result-home object" in lowered_doc
    assert "continue / recall / review loop" in lowered_doc
    assert "research/result-home journey" in lowered_doc
    assert "51-operator-home-blueprint.md" in lowered_index


def test_active_program_promotes_operator_home_truth() -> None:
    active_program = (
        PROJECT_ROOT
        / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8").lower()

    assert "51-operator-home-blueprint.md" in active_program
    assert "operator home" in active_program
    assert "result-home object truth" in active_program
    assert "continue / recall / review loop" in active_program


def test_operator_home_blueprint_stays_on_home_object_truth() -> None:
    blueprint = (
        PROJECT_ROOT / "docs/20-architecture/51-operator-home-blueprint.md"
    ).read_text(encoding="utf-8").lower()

    assert "result-home object" in blueprint
    assert "continue / recall / review loop" in blueprint
    assert "journey backplanes" not in blueprint
