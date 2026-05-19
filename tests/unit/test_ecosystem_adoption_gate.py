from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: tests/unit
Summary: >
  Track F – ecosystem adoption gate truth and routing checks.
  Freezes the release-readiness scorecard, rollout classes, promotion criteria,
  maturity-registry hook-up, and governance/release entrypoint references for
  plugin, MCP, and federation ecosystem surfaces.
Authority: docs/AGENTS.md
---
"""

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ADOPTION_GATE_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-adoption-gate.json"
)
SURFACE_MANIFEST_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-surface-manifest.json"
)
SCENARIO_PROOF_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json"
)
JOURNEYS_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-supported-journeys.json"
)
REGISTRY_JSON = PROJECT_ROOT / "docs/04-releases/_maturity/registry.json"
RELEASES_README = PROJECT_ROOT / "docs/04-releases/README.md"
GOVERNANCE_READINESS = (
    PROJECT_ROOT / "docs/03-operations/ecosystem-governance-readiness.md"
)


def _gate() -> dict:
    return json.loads(ADOPTION_GATE_JSON.read_text(encoding="utf-8"))


def test_adoption_gate_truth_artifact_exists() -> None:
    assert ADOPTION_GATE_JSON.is_file(), ADOPTION_GATE_JSON


def test_adoption_gate_truth_artifact_has_expected_top_level_shape() -> None:
    payload = _gate()

    for key in (
        "artifact",
        "version",
        "updated",
        "surface_manifest_ref",
        "runtime_core_default_path",
        "rollout_classes",
        "surfaces",
        "release_readiness_checklist",
        "next_rollout_backlog",
    ):
        assert key in payload, key

    assert payload["artifact"] == "ecosystem-adoption-gate"
    assert payload["version"] == 1
    assert (
        payload["surface_manifest_ref"]
        == "docs/04-releases/_truth/ecosystem-surface-manifest.json"
    )


def test_adoption_gate_rollout_classes_are_frozen() -> None:
    rollout_classes = _gate()["rollout_classes"]
    assert set(rollout_classes.keys()) == {
        "recommended-default-trial",
        "limited-trial",
        "experimental-only",
    }
    for class_name, description in rollout_classes.items():
        assert description, class_name


def test_adoption_gate_surfaces_cover_plugin_mcp_and_federation() -> None:
    surfaces = _gate()["surfaces"]
    assert set(surfaces.keys()) == {"plugin", "mcp", "federation"}


def test_surface_adoption_gate_entries_have_scorecard_and_promotion_criteria() -> None:
    rollout_classes = _gate()["rollout_classes"]
    for surface_name, surface in _gate()["surfaces"].items():
        assert surface["adoption_class"] in rollout_classes, surface_name
        assert surface["journey_id"], surface_name
        assert surface["promotion_criteria"], surface_name
        assert surface["required_truth_refs"], surface_name
        scorecard = surface["scorecard"]
        assert set(scorecard.keys()) == {"builder", "operator", "governance"}
        for role_name, score in scorecard.items():
            assert isinstance(score, int), (surface_name, role_name, score)
            assert 1 <= score <= 5, (surface_name, role_name, score)


def test_surface_rollout_classes_match_track_f_decisions() -> None:
    surfaces = _gate()["surfaces"]
    assert surfaces["plugin"]["adoption_class"] == "recommended-default-trial"
    assert surfaces["mcp"]["adoption_class"] == "limited-trial"
    assert surfaces["federation"]["adoption_class"] == "experimental-only"


def test_adoption_gate_references_scenario_proof_bundle_and_journeys_bind_back() -> None:
    gate = _gate()
    assert SURFACE_MANIFEST_JSON.is_file(), SURFACE_MANIFEST_JSON
    assert SCENARIO_PROOF_JSON.is_file(), SCENARIO_PROOF_JSON

    journeys = json.loads(JOURNEYS_JSON.read_text(encoding="utf-8"))
    by_surface = {entry["surface"]: entry for entry in journeys["journeys"]}
    scenario_proof = json.loads(SCENARIO_PROOF_JSON.read_text(encoding="utf-8"))
    ssot_refs = scenario_proof["operator_acceptance_view"]["ssot_refs"]
    assert "docs/04-releases/_truth/ecosystem-surface-manifest.json" in ssot_refs

    for surface_name, surface in gate["surfaces"].items():
        assert (
            "docs/04-releases/_truth/ecosystem-surface-manifest.json"
            in surface["required_truth_refs"]
        ), surface_name
        assert (
            "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json"
            in surface["required_truth_refs"]
        ), surface_name
        assert by_surface[surface_name]["proof_bundle_ref"] == (
            "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json"
        )


def test_adoption_gate_and_scenario_bundle_are_registered_in_maturity_registry() -> None:
    registry = json.loads(REGISTRY_JSON.read_text(encoding="utf-8"))
    entries = registry["entries"]

    assert any(
        entry["surface"] == "ecosystem-scenario-proof-bundle"
        and entry["truth_source"] == "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json"
        and entry["maturity"] == "core"
        for entry in entries
    )
    assert any(
        entry["surface"] == "ecosystem-adoption-gate"
        and entry["truth_source"] == "docs/04-releases/_truth/ecosystem-adoption-gate.json"
        and entry["maturity"] == "core"
        for entry in entries
    )


def test_releases_readme_exposes_new_truth_artifacts() -> None:
    content = RELEASES_README.read_text(encoding="utf-8")
    assert "_truth/ecosystem-surface-manifest.json" in content
    assert "_truth/ecosystem-scenario-proof-bundle.json" in content
    assert "_truth/ecosystem-adoption-gate.json" in content


def test_governance_readiness_references_adoption_gate_and_rollout_classes() -> None:
    content = GOVERNANCE_READINESS.read_text(encoding="utf-8")
    assert "ecosystem-surface-manifest.json" in content
    assert "ecosystem-adoption-gate.json" in content
    assert "recommended-default-trial" in content
    assert "limited-trial" in content
    assert "experimental-only" in content
    assert "promotion criteria" in content.lower()


def test_release_readiness_checklist_and_backlog_are_non_empty() -> None:
    payload = _gate()
    assert payload["release_readiness_checklist"]
    assert payload["next_rollout_backlog"]
