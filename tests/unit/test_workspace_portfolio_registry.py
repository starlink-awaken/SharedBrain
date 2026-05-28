from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Red guards for the first workspace portfolio registry slice.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

from tests.unit.bootstrap import load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROJECT_REGISTRY_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260528-workspace-project-registry.yaml"
)
CAPABILITY_MAP_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260528-workspace-capability-map.yaml"
)
COMPANION_PATH = PROJECT_ROOT / "docs/20-architecture/53-workspace-portfolio-registry.md"
LOADER_MODULE_PATH = (
    PROJECT_ROOT / "nucleus/Z-Microkernel/organs/workspace_portfolio_registry.py"
)


def test_workspace_project_registry_ssot_exists() -> None:
    assert PROJECT_REGISTRY_PATH.exists(), (
        "Missing workspace project registry SSOT: "
        "docs/99-internal/05-wip/active/20260528-workspace-project-registry.yaml"
    )


def test_workspace_capability_map_ssot_exists() -> None:
    assert CAPABILITY_MAP_PATH.exists(), (
        "Missing workspace capability map SSOT: "
        "docs/99-internal/05-wip/active/20260528-workspace-capability-map.yaml"
    )


def test_workspace_portfolio_registry_companion_exists_and_points_back_to_planned_assets() -> None:
    assert COMPANION_PATH.exists(), (
        "Missing workspace portfolio registry companion: "
        "docs/20-architecture/53-workspace-portfolio-registry.md"
    )

    content = COMPANION_PATH.read_text(encoding="utf-8")
    assert "# SharedBrain Workspace Portfolio Registry" in content
    assert "20260528-workspace-project-registry.yaml" in content
    assert "20260528-workspace-capability-map.yaml" in content
    assert "nucleus/Z-Microkernel/organs/workspace_portfolio_registry.py" in content


def test_workspace_portfolio_registry_loader_module_exists_and_exposes_planned_public_objects() -> None:
    assert LOADER_MODULE_PATH.exists(), (
        "Missing workspace portfolio registry loader module: "
        "nucleus/Z-Microkernel/organs/workspace_portfolio_registry.py"
    )

    module = load_module_from_path(
        "workspace_portfolio_registry_under_test",
        LOADER_MODULE_PATH,
    )
    assert hasattr(module, "WorkspacePortfolioRegistry")
    assert hasattr(module, "WorkspaceProjectCard")
    assert hasattr(module, "WorkspaceCapabilityCard")
    assert hasattr(module, "get_workspace_portfolio_registry")
