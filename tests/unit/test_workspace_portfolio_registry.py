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

from importlib import import_module
from pathlib import Path

import pytest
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
    "KOS",
    "Forge",
    "agentmesh",
    "MetaOS",
    "eCOS",
    "minerva",
    "sophia",
    "kronos",
    "SSOT",
    "Agora",
    "gateway",
    "bos-skill-cli",
}


def _load_yaml_list(path: Path) -> list[dict[str, object]]:
    content = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(content, list)
    return content


def _workspace_root_for_tests() -> Path:
    if PROJECT_ROOT.parent.name in {".worktrees", "worktrees"}:
        return PROJECT_ROOT.parents[2]
    return PROJECT_ROOT.parent


def _write_yaml(path: Path, content: object) -> None:
    path.write_text(yaml.safe_dump(content, sort_keys=False), encoding="utf-8")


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


def test_capability_map_projects_resolve_to_exactly_one_project_card() -> None:
    project_entries = _load_yaml_list(PROJECT_REGISTRY_PATH)
    capability_entries = _load_yaml_list(CAPABILITY_MAP_PATH)

    project_ids = [str(entry["project_id"]) for entry in project_entries]
    capability_projects = {str(entry["project"]) for entry in capability_entries}

    assert len(project_ids) == len(set(project_ids))
    assert capability_projects <= set(project_ids)


def test_project_registry_default_entrypoints_resolve_from_workspace_root() -> None:
    entries = _load_yaml_list(PROJECT_REGISTRY_PATH)
    workspace_root = _workspace_root_for_tests()

    for entry in entries:
        resolved = workspace_root / str(entry["default_entrypoint"])
        assert resolved.exists(), (
            "Project default_entrypoint must resolve from workspace root: "
            f"{entry['project_id']} -> {entry['default_entrypoint']}"
        )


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


def _load_registry_module():
    return import_module("nucleus.Z_Microkernel.organs.workspace_portfolio_registry")


def test_workspace_portfolio_registry_loader_loads_project_cards_from_ssot() -> None:
    module = _load_registry_module()

    registry = module.WorkspacePortfolioRegistry()
    projects = registry.list_projects()
    expected_entries = _load_yaml_list(PROJECT_REGISTRY_PATH)

    assert LOADER_MODULE_PATH.exists()
    assert {project.project_id for project in projects} == {
        str(entry["project_id"]) for entry in expected_entries
    }


def test_workspace_portfolio_registry_loader_returns_typed_sharedbrain_card() -> None:
    module = _load_registry_module()

    registry = module.WorkspacePortfolioRegistry()
    project = registry.get_project("SharedBrain")

    assert isinstance(project, module.WorkspaceProjectCard)
    assert project.default_surface == "runtime_console"


def test_workspace_portfolio_registry_loader_preserves_sharedbrain_capability_refs() -> None:
    module = _load_registry_module()

    registry = module.WorkspacePortfolioRegistry()
    project = registry.get_project("SharedBrain")

    assert "sharedbrain.runtime_kernel" in project.capability_refs


def test_workspace_portfolio_registry_loader_rejects_unknown_project_ids() -> None:
    module = _load_registry_module()

    registry = module.WorkspacePortfolioRegistry()

    with pytest.raises(KeyError, match="Unknown workspace project"):
        registry.get_project("unknown-project")


def test_workspace_portfolio_registry_loader_resolves_entrypoints_against_workspace_root() -> None:
    module = _load_registry_module()

    registry = module.WorkspacePortfolioRegistry()
    resolved = registry.resolve_entrypoint("DigitalBrainOS")

    assert resolved.exists()
    assert resolved.name == "README.md"


def test_workspace_portfolio_registry_loader_exposes_immutable_capability_refs() -> None:
    module = _load_registry_module()

    registry = module.WorkspacePortfolioRegistry()
    project = registry.get_project("SharedBrain")

    assert isinstance(project.capability_refs, tuple)
    with pytest.raises(AttributeError):
        project.capability_refs.append("bogus.capability")
    assert registry.get_project("SharedBrain").capability_refs == ("sharedbrain.runtime_kernel",)


@pytest.mark.parametrize("bad_entrypoint", ["/etc/passwd", "../DigitalBrainOS/README.md"])
def test_workspace_portfolio_registry_loader_rejects_entrypoints_outside_workspace_root(
    tmp_path: Path, bad_entrypoint: str
) -> None:
    module = _load_registry_module()
    entries = _load_yaml_list(PROJECT_REGISTRY_PATH)
    bad_registry = tmp_path / "bad-project-registry.yaml"

    bad_entry = dict(entries[0])
    bad_entry["project_id"] = f"bad-{entries[0]['project_id']}"
    bad_entry["default_entrypoint"] = bad_entrypoint
    _write_yaml(bad_registry, [bad_entry])

    with pytest.raises(ValueError, match="workspace root"):
        module.WorkspacePortfolioRegistry(
            project_registry_path=bad_registry,
            capability_map_path=CAPABILITY_MAP_PATH,
            workspace_root=_workspace_root_for_tests(),
        )


def test_workspace_portfolio_registry_loader_rejects_duplicate_project_ids(tmp_path: Path) -> None:
    module = _load_registry_module()
    entries = _load_yaml_list(PROJECT_REGISTRY_PATH)
    duplicate_registry = tmp_path / "duplicate-project-registry.yaml"

    duplicate_entry = dict(entries[1])
    duplicate_entry["notes"] = "duplicate entry must fail fast"
    _write_yaml(duplicate_registry, [entries[1], duplicate_entry])

    with pytest.raises(ValueError, match="Duplicate workspace project_id"):
        module.WorkspacePortfolioRegistry(
            project_registry_path=duplicate_registry,
            capability_map_path=CAPABILITY_MAP_PATH,
            workspace_root=_workspace_root_for_tests(),
        )
