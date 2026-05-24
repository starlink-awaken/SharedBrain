# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TAXONOMY_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml"
)
COMPANION_PATH = PROJECT_ROOT / "docs/20-architecture/45-control-plane-verbs-taxonomy.md"

ALLOWED_DAEMON_REQUIREMENTS = {"offline", "daemon_required", "mixed", "planned"}
ALLOWED_APPROVAL_POSTURES = {"none", "conditional", "required", "planned"}
ALLOWED_STATUS = {"active", "partial", "planned", "historical"}
REQUIRED_VERBS = {
    "submit",
    "observe",
    "inspect",
    "approve",
    "route",
    "register",
    "sync",
    "govern",
}


def _load_taxonomy() -> list[dict[str, object]]:
    content = yaml.safe_load(TAXONOMY_PATH.read_text(encoding="utf-8"))
    assert isinstance(content, list)
    return content


def test_control_plane_verbs_taxonomy_contains_required_verbs_and_allowed_values() -> None:
    entries = _load_taxonomy()

    seen_verbs: set[str] = set()
    for entry in entries:
        assert {
            "verb_id",
            "display_name",
            "operator_goal",
            "primary_commands",
            "primary_surface",
            "daemon_requirement",
            "approval_posture",
            "status",
            "evidence_anchor",
        } <= entry.keys()
        assert isinstance(entry["primary_commands"], list)
        assert entry["primary_commands"]
        seen_verbs.add(str(entry["verb_id"]))
        assert entry["daemon_requirement"] in ALLOWED_DAEMON_REQUIREMENTS
        assert entry["approval_posture"] in ALLOWED_APPROVAL_POSTURES
        assert entry["status"] in ALLOWED_STATUS

    assert REQUIRED_VERBS <= seen_verbs


def test_control_plane_verbs_companion_routes_to_taxonomy_and_runtime_surfaces() -> None:
    content = COMPANION_PATH.read_text(encoding="utf-8")

    assert "# SharedBrain Control-Plane Verbs Taxonomy" in content
    assert "20260524-ecosystem-control-plane-verbs.yaml" in content
    assert "../01-users/03-guides/cli-guide.md" in content
    assert "../03-operations/ops-governance-workflow.md" in content
    assert "20260524-ecosystem-capability-map.yaml" in content


def test_active_and_architecture_routers_link_control_plane_verbs_assets() -> None:
    active_router = (PROJECT_ROOT / "docs/99-internal/05-wip/active/README.md").read_text(
        encoding="utf-8"
    )
    active_program = (
        PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8")
    architecture_router = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    assert "20260524-ecosystem-control-plane-verbs.yaml" in active_router
    assert "20260524-ecosystem-control-plane-verbs.yaml" in active_program
    assert "45-control-plane-verbs-taxonomy.md" in architecture_router
