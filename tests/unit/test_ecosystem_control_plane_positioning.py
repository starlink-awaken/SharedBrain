# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_sharedbrain_entry_docs_adopt_ecosystem_control_plane_positioning() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    product_architecture = (PROJECT_ROOT / "PRODUCT_ARCHITECTURE.md").read_text(
        encoding="utf-8"
    )

    assert "workspace ecosystem control plane" in readme.lower()
    assert "agent os runtime console" in readme.lower()

    lowered_architecture = product_architecture.lower()
    for project_name in (
        "digitalbrainos",
        "kos",
        "agora",
        "agentmesh",
        "metaos",
        "ecos",
        "forge",
        "bos-skill-cli",
    ):
        assert project_name in lowered_architecture


def test_ecosystem_control_plane_architecture_doc_exists_and_routes_correctly() -> None:
    architecture_doc = (
        PROJECT_ROOT / "docs/20-architecture/43-ecosystem-control-plane-model.md"
    ).read_text(encoding="utf-8")
    architecture_index = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    lowered_doc = architecture_doc.lower()
    assert "sharedbrain ecosystem control plane model" in lowered_doc
    assert "external capability substrates" in lowered_doc
    assert "sharedbrain runtime kernel" in lowered_doc
    assert "agent os runtime console" in lowered_doc
    assert "43-ecosystem-control-plane-model.md" in architecture_index


def test_runtime_console_productization_program_is_the_active_next_phase() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    active_program = (
        PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8")

    assert "20260524-ecosystem-control-plane-program.md" in readme

    lowered_program = active_program.lower()
    assert "runtime console productization for ecosystem control plane" in lowered_program
    assert "unified capability map" in lowered_program
    assert "unified control-plane verbs" in lowered_program
    assert "unified operator journey" in lowered_program


def test_architecture_governance_artifacts_reference_ecosystem_control_plane_program() -> None:
    pr_template = (PROJECT_ROOT / ".github/PULL_REQUEST_TEMPLATE.md").read_text(
        encoding="utf-8"
    )
    workflow = (
        PROJECT_ROOT / ".github/workflows/architecture-governance.yml"
    ).read_text(encoding="utf-8")

    assert "ecosystem control plane" in pr_template.lower()
    assert "agent os runtime console" in pr_template.lower()
    assert "20260524-ecosystem-control-plane-program.md" in workflow


def test_current_state_routers_point_to_the_new_ecosystem_control_plane_program() -> None:
    current_program_path = "20260524-ecosystem-control-plane-program.md"
    router_files = (
        "docs/99-internal/05-wip/active/README.md",
        "docs/20-architecture/40-vnext-layer-model.md",
        "docs/20-architecture/41-hive-continuum-contract-map.md",
        "docs/99-internal/05-wip/active/release-readiness-checklist.md",
        "docs/99-internal/05-wip/active/glossary.md",
    )

    for relative_path in router_files:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert current_program_path in content, f"{relative_path} must route to the current active program"
