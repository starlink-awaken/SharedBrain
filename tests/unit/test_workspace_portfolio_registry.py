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


def test_workspace_portfolio_registry_loader_module_is_planned_but_not_implemented_yet() -> None:
    assert LOADER_MODULE_PATH.exists(), (
        "Missing planned workspace portfolio registry loader module: "
        "nucleus/Z-Microkernel/organs/workspace_portfolio_registry.py"
    )
