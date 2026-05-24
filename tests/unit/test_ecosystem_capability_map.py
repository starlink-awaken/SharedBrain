# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml"
)
COMPANION_PATH = PROJECT_ROOT / "docs/20-architecture/44-ecosystem-capability-map.md"

ALLOWED_CLASSIFICATIONS = {
    "runtime_kernel",
    "substrate",
    "service",
    "registry",
    "operator_tool",
    "method_engine",
}
ALLOWED_INTEGRATION_SHAPES = {
    "native",
    "bos_uri",
    "mcp",
    "cli",
    "service_adapter",
    "planned",
}
ALLOWED_OPERATOR_VISIBILITY = {"hidden", "inspectable", "actionable"}
ALLOWED_STATUS = {"active", "partial", "planned", "historical"}
REQUIRED_CAPABILITIES = {
    "sharedbrain.runtime_kernel",
    "kos.semantic_retrieval",
    "agora.service_convergence",
    "gateway.ingress_routing",
    "agentmesh.scheduling",
    "metaos.cognitive_protocols",
    "ecos.execution_methods",
    "forge.tool_forge",
    "bos-skill-cli.skill_packaging",
}


def _load_registry() -> list[dict[str, str]]:
    content = yaml.safe_load(REGISTRY_PATH.read_text(encoding="utf-8"))
    assert isinstance(content, list)
    return content


def test_ecosystem_capability_registry_contains_required_entries_and_allowed_values() -> None:
    entries = _load_registry()

    seen_capabilities: set[str] = set()
    for entry in entries:
        assert {
            "capability_id",
            "display_name",
            "project",
            "classification",
            "owner_view",
            "integration_shape",
            "operator_visibility",
            "status",
            "primary_surface",
            "governance_notes",
        } <= entry.keys()
        seen_capabilities.add(entry["capability_id"])
        assert entry["classification"] in ALLOWED_CLASSIFICATIONS
        assert entry["integration_shape"] in ALLOWED_INTEGRATION_SHAPES
        assert entry["operator_visibility"] in ALLOWED_OPERATOR_VISIBILITY
        assert entry["status"] in ALLOWED_STATUS

    assert REQUIRED_CAPABILITIES <= seen_capabilities


def test_ecosystem_capability_map_companion_routes_to_registry_and_existing_maps() -> None:
    content = COMPANION_PATH.read_text(encoding="utf-8")

    assert "# SharedBrain Ecosystem Capability Map" in content
    assert "20260524-ecosystem-capability-map.yaml" in content
    assert "../01-users/02-core-concepts/product-capability-map.md" in content
    assert "20260524-ecosystem-control-plane-program.md" in content
    assert "capability entry" in content.lower()


def test_active_and_architecture_routers_link_capability_map_assets() -> None:
    active_router = (PROJECT_ROOT / "docs/99-internal/05-wip/active/README.md").read_text(
        encoding="utf-8"
    )
    active_program = (
        PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8")
    architecture_router = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    assert "20260524-ecosystem-capability-map.yaml" in active_router
    assert "20260524-ecosystem-capability-map.yaml" in active_program
    assert "44-ecosystem-capability-map.md" in architecture_router
