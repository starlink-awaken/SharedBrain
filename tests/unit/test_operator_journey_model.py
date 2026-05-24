# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
JOURNEY_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml"
)
COMPANION_PATH = PROJECT_ROOT / "docs/20-architecture/46-operator-journey-model.md"

ALLOWED_STATUS = {"active", "partial", "planned", "historical"}
REQUIRED_STAGES = {
    "discover_capability",
    "route_task",
    "observe_execution",
    "govern_and_approve",
    "inspect_evidence",
}


def _load_journey() -> list[dict[str, object]]:
    content = yaml.safe_load(JOURNEY_PATH.read_text(encoding="utf-8"))
    assert isinstance(content, list)
    return content


def test_operator_journey_ssot_contains_required_stages_and_fields() -> None:
    entries = _load_journey()

    seen_stages: set[str] = set()
    for entry in entries:
        assert {
            "stage_id",
            "display_name",
            "goal",
            "primary_verbs",
            "primary_docs",
            "handoff_to",
            "success_outcome",
            "status",
        } <= entry.keys()
        assert isinstance(entry["primary_verbs"], list)
        assert entry["primary_verbs"]
        assert isinstance(entry["primary_docs"], list)
        assert entry["primary_docs"]
        seen_stages.add(str(entry["stage_id"]))
        assert entry["status"] in ALLOWED_STATUS

    assert REQUIRED_STAGES <= seen_stages


def test_operator_journey_companion_routes_to_ssot_and_public_journey_docs() -> None:
    content = COMPANION_PATH.read_text(encoding="utf-8")

    assert "# SharedBrain Operator Journey Model" in content
    assert "20260524-ecosystem-operator-journey.yaml" in content
    assert "../01-users/03-tutorials/user-journeys-and-stories.md" in content
    assert "20260524-ecosystem-control-plane-verbs.yaml" in content
    assert "20260524-ecosystem-capability-map.yaml" in content


def test_active_and_architecture_routers_link_operator_journey_assets() -> None:
    active_router = (PROJECT_ROOT / "docs/99-internal/05-wip/active/README.md").read_text(
        encoding="utf-8"
    )
    active_program = (
        PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8")
    architecture_router = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    assert "20260524-ecosystem-operator-journey.yaml" in active_router
    assert "20260524-ecosystem-operator-journey.yaml" in active_program
    assert "46-operator-journey-model.md" in architecture_router
