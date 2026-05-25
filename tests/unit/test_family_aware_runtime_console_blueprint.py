# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_entry_docs_define_sharedbrain_as_family_runtime_stage() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8").lower()
    product_architecture = (PROJECT_ROOT / "PRODUCT_ARCHITECTURE.md").read_text(
        encoding="utf-8"
    ).lower()

    assert "family-aware runtime console" in readme
    assert "one-way-in handoff" in product_architecture
    assert "result-home and evidence loop" in product_architecture


def test_family_runtime_console_blueprint_doc_exists_and_routes() -> None:
    blueprint = (
        PROJECT_ROOT / "docs/20-architecture/50-family-aware-runtime-console-blueprint.md"
    ).read_text(encoding="utf-8")
    architecture_index = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    lowered_doc = blueprint.lower()
    lowered_index = architecture_index.lower()
    assert "# sharedbrain family-aware runtime console blueprint" in lowered_doc
    assert "one-way-in" in lowered_doc
    assert "result-home" in lowered_doc
    assert "family-aware operator journey" in lowered_doc
    assert "50-family-aware-runtime-console-blueprint.md" in lowered_index


def test_active_program_promotes_family_journey_truth() -> None:
    active_program = (
        PROJECT_ROOT
        / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8").lower()

    assert "50-family-aware-runtime-console-blueprint.md" in active_program
    assert "family-aware operator journey" in active_program
    assert "one-way-in handoff" in active_program
    assert "result-home and evidence loop" in active_program


def test_family_runtime_console_blueprint_stays_on_runtime_stage_truth() -> None:
    blueprint = (
        PROJECT_ROOT / "docs/20-architecture/50-family-aware-runtime-console-blueprint.md"
    ).read_text(encoding="utf-8").lower()

    assert "one-way-in handoff" in blueprint
    assert "runtime-stage first hop" in blueprint
    assert "result-home object" not in blueprint
    assert "journey backplanes" not in blueprint
