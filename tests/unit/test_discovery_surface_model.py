# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DISCOVERY_MODEL_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml"
)
COMPANION_PATH = PROJECT_ROOT / "docs/20-architecture/48-discovery-surface-model.md"

ALLOWED_PRIMARY_SURFACES = {"runtime_console", "cli_help", "mcp_help", "docs"}
ALLOWED_FIRST_VERBS = {"inspect", "route", "observe", "approve", "register", "govern"}
ALLOWED_JOURNEY_STAGES = {
    "discover_capability",
    "route_task",
    "observe_execution",
    "govern_and_approve",
    "inspect_evidence",
}
ALLOWED_INTEGRATION_MODES = {
    "native",
    "service_adapter",
    "mcp_surface",
    "cli_tool",
    "manual_handoff",
    "planned",
}
ALLOWED_TRUST_BOUNDARIES = {
    "sharedbrain_owned",
    "governed_external",
    "external_visible_only",
}
ALLOWED_STATUS = {"active", "partial", "planned", "historical"}
REQUIRED_CAPABILITIES = {
    "sharedbrain.runtime_kernel",
    "kos.semantic_retrieval",
    "gateway.ingress_routing",
    "bos-skill-cli.skill_packaging",
}


def _load_discovery_model() -> list[dict[str, object]]:
    content = yaml.safe_load(DISCOVERY_MODEL_PATH.read_text(encoding="utf-8"))
    assert isinstance(content, list)
    return content


def test_discovery_surface_model_contains_required_entries_and_allowed_values() -> None:
    entries = _load_discovery_model()

    seen_capabilities: set[str] = set()
    for entry in entries:
        assert {
            "capability_id",
            "discovery_label",
            "summary",
            "primary_surface",
            "primary_docs",
            "primary_commands",
            "recommended_first_verb",
            "journey_stage",
            "integration_mode",
            "trust_boundary",
            "status",
        } <= entry.keys()
        assert isinstance(entry["primary_docs"], list)
        assert entry["primary_docs"]
        assert isinstance(entry["primary_commands"], list)
        assert entry["primary_commands"]
        seen_capabilities.add(str(entry["capability_id"]))
        assert entry["primary_surface"] in ALLOWED_PRIMARY_SURFACES
        assert entry["recommended_first_verb"] in ALLOWED_FIRST_VERBS
        assert entry["journey_stage"] in ALLOWED_JOURNEY_STAGES
        assert entry["integration_mode"] in ALLOWED_INTEGRATION_MODES
        assert entry["trust_boundary"] in ALLOWED_TRUST_BOUNDARIES
        assert entry["status"] in ALLOWED_STATUS

    assert REQUIRED_CAPABILITIES <= seen_capabilities


def test_discovery_surface_companion_and_journey_route_to_the_new_model() -> None:
    content = COMPANION_PATH.read_text(encoding="utf-8")
    journey = (
        PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml"
    ).read_text(encoding="utf-8")

    assert "# SharedBrain Discovery Surface Model" in content
    assert "20260524-ecosystem-discovery-surface.yaml" in content
    assert "20260524-ecosystem-capability-map.yaml" in content
    assert "20260524-ecosystem-integration-model.yaml" in content
    assert "20260524-ecosystem-control-plane-verbs.yaml" in content
    assert "20260524-ecosystem-operator-journey.yaml" in content
    assert "docs/01-users/03-guides/cli-guide.md" in content
    assert "docs/02-developers/03-api/66-mcp-resources-and-prompts.md" in content
    assert "20260524-ecosystem-discovery-surface.yaml" in journey


def test_discovery_surface_first_verbs_match_the_operator_journey_stage() -> None:
    entries = _load_discovery_model()
    journey_entries = yaml.safe_load(
        (
            PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml"
        ).read_text(encoding="utf-8")
    )
    assert isinstance(journey_entries, list)

    stage_verbs = {
        str(entry["stage_id"]): {str(verb) for verb in entry["primary_verbs"]}
        for entry in journey_entries
    }

    for entry in entries:
        assert entry["recommended_first_verb"] in stage_verbs[str(entry["journey_stage"])]


def test_active_and_architecture_routers_link_discovery_surface_assets() -> None:
    active_router = (PROJECT_ROOT / "docs/99-internal/05-wip/active/README.md").read_text(
        encoding="utf-8"
    )
    active_program = (
        PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8")
    architecture_router = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    assert "20260524-ecosystem-discovery-surface.yaml" in active_router
    assert "20260524-ecosystem-discovery-surface.yaml" in active_program
    assert "48-discovery-surface-model.md" in architecture_router


def test_cli_and_mcp_help_surfaces_share_discovery_language() -> None:
    cli_guide = (PROJECT_ROOT / "docs/01-users/03-guides/cli-guide.md").read_text(
        encoding="utf-8"
    )
    mcp_reference = (
        PROJECT_ROOT / "docs/02-developers/03-api/66-mcp-resources-and-prompts.md"
    ).read_text(encoding="utf-8")
    help_cmd = (PROJECT_ROOT / "bin/bos_cli/help_cmd.py").read_text(encoding="utf-8")
    mcp_cmd = (PROJECT_ROOT / "bin/bos_cli/mcp_cmd.py").read_text(encoding="utf-8")

    assert "discover capability" in cli_guide.lower()
    assert "20260524-ecosystem-discovery-surface.yaml" in cli_guide
    assert "bos help" in cli_guide
    assert "bos mcp status" in cli_guide

    assert "discover capability" in mcp_reference.lower()
    assert "20260524-ecosystem-discovery-surface.yaml" in mcp_reference
    assert "bos mcp start" in mcp_reference
    assert "CLI/API/core call path" in mcp_reference

    assert "discover capability" in help_cmd.lower()
    assert "bos mcp status" in help_cmd
    assert "ecosystem growth surface" in mcp_cmd
