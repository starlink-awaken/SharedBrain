from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: tests/unit
Summary: >
  Focused governance tests for the additive ecosystem starter-kit baseline.
  Freezes cross-surface starter metadata, registry presence, release README routing,
  and consistency with ecosystem-supported-journeys.json.
Authority: docs/AGENTS.md
---
"""

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

STARTER_BASELINE_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-starter-kit-baseline.json"
)
SURFACE_MANIFEST_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-surface-manifest.json"
)
JOURNEYS_JSON = PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-supported-journeys.json"
MATURITY_REGISTRY_JSON = PROJECT_ROOT / "docs/04-releases/_maturity/registry.json"
RELEASE_README_MD = PROJECT_ROOT / "docs/04-releases/README.md"
ROLE_PACKAGING_MD = (
    PROJECT_ROOT / "docs/01-users/03-guides/role-ecosystem-packaging.md"
)
ECOSYSTEM_LANDING_MD = PROJECT_ROOT / "demos/examples/ecosystem/README.md"


def _starter_baseline() -> dict:
    return json.loads(STARTER_BASELINE_JSON.read_text(encoding="utf-8"))


def _journeys() -> dict:
    return json.loads(JOURNEYS_JSON.read_text(encoding="utf-8"))


def _surface_manifest() -> dict:
    return json.loads(SURFACE_MANIFEST_JSON.read_text(encoding="utf-8"))


def _surface(surface: str) -> dict:
    return _starter_baseline()["surfaces"][surface]


def _manifest_surface(surface: str) -> dict:
    return _surface_manifest()["surfaces"][surface]


def _journey(surface: str) -> dict:
    journeys = _journeys()["journeys"]
    match = next((item for item in journeys if item["surface"] == surface), None)
    assert match is not None, f"Missing journey for surface {surface!r}"
    return match


def _resolve_ref(path_or_anchor: str) -> Path:
    return PROJECT_ROOT / path_or_anchor.split("#", 1)[0]


def test_starter_kit_baseline_has_required_surface_fields() -> None:
    data = _starter_baseline()
    assert data["artifact"] == "ecosystem-starter-kit-baseline"
    assert data["runtime_core_default_path"]
    assert (
        data["surface_manifest_ref"]
        == "docs/04-releases/_truth/ecosystem-surface-manifest.json"
    )
    required_fields = {
        "journey_id",
        "primary_actor",
        "entrypoint",
        "starter_sample_ref",
        "starter_mode",
        "starter_steps",
        "smoke_commands",
        "rollback_ref",
        "readiness_ref",
        "proof_bundle_ref",
        "proof_artifacts",
        "boundary_note",
    }
    assert set(data["required_fields"]) == required_fields

    for surface in ("plugin", "mcp", "federation"):
        payload = _surface(surface)
        assert set(payload) >= required_fields
        assert payload["starter_mode"] in {"directory_sample", "entrypoint_as_starter"}
        assert _resolve_ref(payload["entrypoint"]).is_file()
        starter_path = _resolve_ref(payload["starter_sample_ref"])
        assert starter_path.exists()
        if payload["starter_mode"] == "directory_sample":
            assert starter_path.is_dir()
        assert _resolve_ref(payload["rollback_ref"]).is_file()
        assert _resolve_ref(payload["readiness_ref"]).is_file()
        assert _resolve_ref(payload["proof_bundle_ref"]).is_file()
        assert payload["smoke_commands"], f"{surface} must have smoke_commands"
        assert payload["starter_steps"], f"{surface} must have starter_steps"
        assert payload["proof_artifacts"], f"{surface} must have proof_artifacts"


def test_surface_manifest_is_canonical_and_matches_required_fields() -> None:
    manifest = _surface_manifest()
    assert manifest["artifact"] == "ecosystem-surface-manifest"
    assert manifest["runtime_core_default_path"]
    assert set(manifest["required_fields"]) == {
        "journey_id",
        "primary_actor",
        "entrypoint",
        "starter_sample_ref",
        "starter_mode",
        "starter_steps",
        "smoke_commands",
        "success_condition",
        "fallback_target",
        "rollback_ref",
        "readiness_ref",
        "proof_bundle_ref",
        "proof_artifacts",
        "boundary_note",
        "choose_when",
        "starter_outcome",
        "next_actions",
        "risk_note",
    }
    assert set(manifest["surfaces"]) == {"plugin", "mcp", "federation"}

    for surface in ("plugin", "mcp", "federation"):
        payload = manifest["surfaces"][surface]
        assert payload["choose_when"]
        assert payload["starter_outcome"]
        assert len(payload["next_actions"]) == 3
        assert len(set(payload["next_actions"])) == 3
        assert payload["risk_note"]


def test_starter_mode_semantics_are_explicit() -> None:
    plugin = _surface("plugin")
    assert plugin["starter_mode"] == "directory_sample"
    assert plugin["starter_sample_ref"] != plugin["entrypoint"]

    mcp = _surface("mcp")
    assert mcp["starter_mode"] == "directory_sample"
    assert mcp["starter_sample_ref"] == "demos/examples/ecosystem/mcp_minimal/"
    assert mcp["starter_sample_ref"] != mcp["entrypoint"]
    assert _resolve_ref(mcp["starter_sample_ref"]).is_dir()

    federation = _surface("federation")
    assert federation["starter_mode"] == "directory_sample"
    assert (
        federation["starter_sample_ref"]
        == "demos/examples/ecosystem/federation_single_node/"
    )
    assert federation["starter_sample_ref"] != federation["entrypoint"]
    assert _resolve_ref(federation["starter_sample_ref"]).is_dir()


def test_starter_kit_baseline_matches_supported_journeys_for_shared_fields() -> None:
    journeys = _journeys()
    assert (
        journeys["surface_manifest_ref"]
        == "docs/04-releases/_truth/ecosystem-surface-manifest.json"
    )
    assert (
        journeys["starter_kit_baseline_ref"]
        == "docs/04-releases/_truth/ecosystem-starter-kit-baseline.json"
    )

    for surface in ("plugin", "mcp", "federation"):
        baseline = _surface(surface)
        manifest = _manifest_surface(surface)
        journey = _journey(surface)
        for field_name in (
            "journey_id",
            "primary_actor",
            "entrypoint",
            "starter_sample_ref",
            "starter_mode",
            "starter_steps",
            "smoke_commands",
            "rollback_ref",
            "readiness_ref",
            "proof_bundle_ref",
            "proof_artifacts",
            "boundary_note",
        ):
            assert baseline[field_name] == manifest[field_name]
        assert baseline["journey_id"] == journey["journey_id"]
        assert baseline["primary_actor"] == journey["primary_actor"]
        assert baseline["entrypoint"] == journey["entrypoint"]
        assert baseline["starter_sample_ref"] == journey["starter_sample_ref"]
        assert baseline["starter_steps"] == journey["steps"]
        assert baseline["smoke_commands"] == journey["smoke_commands"]
        assert baseline["proof_bundle_ref"] == journey["proof_bundle_ref"]
        assert baseline["proof_artifacts"] == journey["proof_artifacts"]


def test_surface_proof_artifacts_resolve_to_tracked_docs() -> None:
    for surface in ("plugin", "mcp", "federation"):
        artifacts = _surface(surface)["proof_artifacts"]
        assert artifacts, f"{surface} must declare proof artifacts"
        for artifact in artifacts:
            assert artifact.startswith("docs/"), (
                f"{surface} proof artifact must be a tracked docs artifact, got: {artifact}"
            )
            assert _resolve_ref(artifact).is_file(), (
                f"{surface} proof artifact does not exist: {artifact}"
            )


def test_starter_kit_baseline_is_registered_and_routed() -> None:
    registry = json.loads(MATURITY_REGISTRY_JSON.read_text(encoding="utf-8"))
    manifest_truth_source = "docs/04-releases/_truth/ecosystem-surface-manifest.json"
    truth_source = "docs/04-releases/_truth/ecosystem-starter-kit-baseline.json"
    assert any(
        entry.get("truth_source") == manifest_truth_source for entry in registry["entries"]
    ), "surface manifest must be registered in docs/04-releases/_maturity/registry.json"
    assert any(
        entry.get("truth_source") == truth_source for entry in registry["entries"]
    ), "starter-kit baseline must be registered in docs/04-releases/_maturity/registry.json"

    release_readme = RELEASE_README_MD.read_text(encoding="utf-8")
    assert "ecosystem-surface-manifest.json" in release_readme, (
        "docs/04-releases/README.md must route readers to ecosystem-surface-manifest.json"
    )
    assert "ecosystem-starter-kit-baseline.json" in release_readme, (
        "docs/04-releases/README.md must route readers to ecosystem-starter-kit-baseline.json"
    )

    role_packaging = ROLE_PACKAGING_MD.read_text(encoding="utf-8")
    assert "ecosystem-surface-manifest.json" in role_packaging, (
        "role-ecosystem-packaging.md must reference ecosystem-surface-manifest.json"
    )
    assert "ecosystem-starter-kit-baseline.json" in role_packaging, (
        "role-ecosystem-packaging.md must reference ecosystem-starter-kit-baseline.json"
    )

    ecosystem_landing = ECOSYSTEM_LANDING_MD.read_text(encoding="utf-8")
    assert "ecosystem-surface-manifest.json" in ecosystem_landing, (
        "demos/examples/ecosystem/README.md must reference ecosystem-surface-manifest.json"
    )
