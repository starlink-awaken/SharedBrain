# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_sharedbrain_entry_docs_distinguish_family_umbrella_and_runtime_control_plane() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    product_architecture = (PROJECT_ROOT / "PRODUCT_ARCHITECTURE.md").read_text(
        encoding="utf-8"
    )

    lowered_readme = readme.lower()
    lowered_architecture = product_architecture.lower()

    assert "digitalbrainos" in lowered_readme
    assert "family umbrella" in lowered_readme
    assert "trusted runtime control plane" in lowered_readme

    assert "digitalbrainos" in lowered_architecture
    assert "family umbrella" in lowered_architecture
    assert "trusted runtime control plane" in lowered_architecture
    assert "one way in" in lowered_architecture
    assert "result-home" in lowered_architecture


def test_workspace_product_line_blueprint_doc_exists_and_routes_from_current_architecture_packet() -> None:
    blueprint_doc = (
        PROJECT_ROOT / "docs/20-architecture/49-workspace-product-line-blueprint.md"
    ).read_text(encoding="utf-8")
    architecture_index = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    lowered_doc = blueprint_doc.lower()
    assert "# sharedbrain workspace product-line blueprint" in lowered_doc
    assert "digitalbrainos" in lowered_doc
    assert "sharedbrain" in lowered_doc
    assert "must own" in lowered_doc
    assert "must integrate" in lowered_doc
    assert "must not build" in lowered_doc
    assert "agentmesh" in lowered_doc
    assert "agora" in lowered_doc
    assert "kos" in lowered_doc
    assert "49-workspace-product-line-blueprint.md" in architecture_index


def test_active_program_defines_the_next_stage_family_blueprint_goals() -> None:
    active_program = (
        PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8")

    lowered_program = active_program.lower()
    assert "49-workspace-product-line-blueprint.md" in active_program
    assert "family hierarchy truth" in lowered_program
    assert "one-way-in narrative handoff" in lowered_program
    assert "result-home and evidence loop" in lowered_program
