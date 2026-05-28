from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Red guards for the first workspace portfolio registry slice boundary.
Authority: docs/AGENTS.md
---
"""

# ---
# domain: shared-brain-bos
# layer: tests
# status: active
# ---

from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROJECT_REGISTRY_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260528-workspace-portfolio-registry.yaml"
)
CAPABILITY_MAP_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml"
)
COMPANION_PATH = PROJECT_ROOT / "docs/20-architecture/53-workspace-portfolio-registry.md"
LOADER_MODULE_PATH = (
    PROJECT_ROOT / "nucleus/Z-Microkernel/organs/workspace_portfolio_registry.py"
)

ALLOWED_PORTFOLIO_LAYERS = {
    "family_program",
    "control_plane",
    "substrate_engine",
    "knowledge_reasoning",
    "tooling_protocol",
}
ALLOWED_INTEGRATION_POSTURES = {
    "owned",
    "governed_external",
    "external_visible_only",
}
ALLOWED_MATURITY_STAGES = {
    "blueprint",
    "host",
    "integrated",
    "managed",
    "first_class",
}
REQUIRED_PROJECTS = {
    "DigitalBrainOS",
    "SharedBrain",
    "agentmesh",
    "MetaOS",
    "eCOS",
    "minerva",
    "sophia",
    "kronos",
    "SSOT",
    "agora",
    "gateway",
    "bos-skill-cli",
}


def _load_yaml_list(path: Path) -> list[dict[str, object]]:
    content = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(content, list)
    return content


def test_workspace_portfolio_registry_reuses_existing_capability_map_ssot() -> None:
    assert CAPABILITY_MAP_PATH.exists(), (
        "Expected existing capability map SSOT for workspace portfolio registry slice: "
        "docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml"
    )


def test_workspace_portfolio_registry_ssot_is_planned_but_not_implemented_yet() -> None:
    assert PROJECT_REGISTRY_PATH.exists(), (
        "Missing planned workspace portfolio registry SSOT: "
        "docs/99-internal/05-wip/active/20260528-workspace-portfolio-registry.yaml"
    )


def test_workspace_portfolio_registry_companion_doc_is_planned_but_not_implemented_yet() -> None:
    assert COMPANION_PATH.exists(), (
        "Missing planned workspace portfolio registry companion doc: "
        "docs/20-architecture/53-workspace-portfolio-registry.md"
    )


def test_project_registry_contains_required_fields_and_project_ids() -> None:
    entries = _load_yaml_list(PROJECT_REGISTRY_PATH)

    seen_projects: set[str] = set()
    for entry in entries:
        assert {
            "project_id",
            "display_name",
            "portfolio_layer",
            "integration_posture",
            "maturity_stage",
            "default_surface",
            "default_entrypoint",
            "capability_refs",
            "primary_journey",
            "notes",
        } <= entry.keys()
        seen_projects.add(str(entry["project_id"]))
        assert entry["portfolio_layer"] in ALLOWED_PORTFOLIO_LAYERS
        assert entry["integration_posture"] in ALLOWED_INTEGRATION_POSTURES
        assert entry["maturity_stage"] in ALLOWED_MATURITY_STAGES

    assert REQUIRED_PROJECTS <= seen_projects


def test_project_registry_capability_refs_resolve_against_existing_capability_map() -> None:
    entries = _load_yaml_list(PROJECT_REGISTRY_PATH)
    capability_entries = _load_yaml_list(CAPABILITY_MAP_PATH)
    capability_ids = {str(entry["capability_id"]) for entry in capability_entries}

    for entry in entries:
        capability_refs = entry["capability_refs"]
        assert isinstance(capability_refs, list)
        assert {str(item) for item in capability_refs} <= capability_ids


def test_project_registry_companion_and_routers_expose_new_assets() -> None:
    companion = COMPANION_PATH.read_text(encoding="utf-8")
    active_router = (PROJECT_ROOT / "docs/99-internal/05-wip/active/README.md").read_text(
        encoding="utf-8"
    )
    architecture_router = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )
    active_program = (
        PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8")

    assert "# Workspace Portfolio Registry" in companion
    assert "20260528-workspace-portfolio-registry.yaml" in companion
    assert "20260524-ecosystem-capability-map.yaml" in companion
    assert "20260528-workspace-portfolio-registry.yaml" in active_router
    assert "53-workspace-portfolio-registry.md" in architecture_router
    assert "20260528-workspace-portfolio-registry.yaml" in active_program


def test_workspace_portfolio_registry_loader_module_is_planned_but_not_implemented_yet() -> None:
    assert LOADER_MODULE_PATH.exists(), (
        "Missing planned workspace portfolio registry loader module: "
        "nucleus/Z-Microkernel/organs/workspace_portfolio_registry.py"
    )
