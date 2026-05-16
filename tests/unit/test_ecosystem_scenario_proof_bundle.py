from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: tests/unit
Summary: >
  Track E – Scenario Proof + Observability gate.
  Verifies that a canonical, reusable proof-bundle artifact exists and is
  internally consistent for all three ecosystem surfaces (plugin, MCP,
  federation).  Each surface must supply explicit success-evidence,
  fail-close-evidence, and rollback-evidence references, and the artifact
  must also carry an operator/governance acceptance view.
  The runtime core default path must remain unchanged.
Authority: docs/AGENTS.md
---
"""

# =============================================================================
# Ecosystem Scenario Proof Bundle – docs-quality gate (Track E)
#
# The proof bundle is the single machine-readable source-map that aggregates
# scenario evidence for plugin, MCP, and federation surfaces.  Human-facing
# acceptance view lives in ecosystem-productization-profile.md.
# =============================================================================

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROOF_BUNDLE_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json"
)
PRODUCTIZATION_PROFILE = (
    PROJECT_ROOT / "docs/03-operations/ecosystem-productization-profile.md"
)
GOVERNANCE_READINESS = (
    PROJECT_ROOT / "docs/03-operations/ecosystem-governance-readiness.md"
)
ROLLBACK_RUNBOOK = (
    PROJECT_ROOT / "docs/03-operations/ecosystem-rollback-runbook.md"
)
ROLE_PACKAGING_GUIDE = (
    PROJECT_ROOT / "docs/01-users/03-guides/role-ecosystem-packaging.md"
)
JOURNEYS_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-supported-journeys.json"
)
FAIL_CLOSE_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-fail-close-contract.json"
)
OPERATOR_READINESS_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-operator-readiness.json"
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _bundle() -> dict:
    return json.loads(PROOF_BUNDLE_JSON.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# 1. Artifact structure: top-level fields
# ---------------------------------------------------------------------------


def test_proof_bundle_file_exists() -> None:
    """ecosystem-scenario-proof-bundle.json must exist."""
    assert PROOF_BUNDLE_JSON.is_file(), (
        f"Missing proof-bundle artifact: {PROOF_BUNDLE_JSON}"
    )


def test_proof_bundle_has_required_top_level_keys() -> None:
    """Proof bundle must carry artifact, version, updated, purpose,
    runtime_core_default_path, surfaces, and operator_acceptance_view."""
    bundle = _bundle()
    for key in (
        "artifact",
        "version",
        "updated",
        "purpose",
        "runtime_core_default_path",
        "surfaces",
        "operator_acceptance_view",
    ):
        assert key in bundle, f"Proof bundle missing top-level key: {key!r}"


def test_proof_bundle_artifact_name() -> None:
    """artifact field must equal 'ecosystem-scenario-proof-bundle'."""
    assert _bundle()["artifact"] == "ecosystem-scenario-proof-bundle"


def test_proof_bundle_has_all_three_surfaces() -> None:
    """surfaces must contain plugin, mcp, and federation entries."""
    surfaces = _bundle()["surfaces"]
    for surface in ("plugin", "mcp", "federation"):
        assert surface in surfaces, f"Proof bundle missing surface: {surface!r}"


def test_proof_bundle_runtime_core_default_path_unchanged() -> None:
    """runtime_core_default_path must match the canonical value and must not
    include plugin, mcp, or federation."""
    rcdp = _bundle()["runtime_core_default_path"]
    assert "CLI" in rcdp and "daemon" in rcdp, (
        "runtime_core_default_path must reference 'CLI' and 'daemon'"
    )
    for term in ("plugin", "mcp", "federation"):
        assert term.lower() not in rcdp.lower(), (
            f"runtime_core_default_path must not mention {term!r}"
        )


# ---------------------------------------------------------------------------
# 2. Per-surface structure: success_evidence / fail_close_evidence /
#    rollback_evidence
# ---------------------------------------------------------------------------


def _check_surface_keys(surface_name: str) -> None:
    surface = _bundle()["surfaces"][surface_name]
    for key in ("journey_id", "success_evidence", "fail_close_evidence", "rollback_evidence"):
        assert key in surface, (
            f"Surface {surface_name!r} missing required key: {key!r}"
        )


def test_plugin_surface_has_required_keys() -> None:
    _check_surface_keys("plugin")


def test_mcp_surface_has_required_keys() -> None:
    _check_surface_keys("mcp")


def test_federation_surface_has_required_keys() -> None:
    _check_surface_keys("federation")


# ---------------------------------------------------------------------------
# 3. success_evidence — per surface
# ---------------------------------------------------------------------------


def _check_success_evidence(surface_name: str) -> None:
    se = _bundle()["surfaces"][surface_name]["success_evidence"]
    assert "description" in se and se["description"], (
        f"{surface_name}.success_evidence must have a non-empty description"
    )
    assert "proof_artifacts" in se and len(se["proof_artifacts"]) >= 1, (
        f"{surface_name}.success_evidence must list at least one proof_artifact"
    )
    assert "success_condition" in se and se["success_condition"], (
        f"{surface_name}.success_evidence must have a non-empty success_condition"
    )
    assert "smoke_commands" in se and len(se["smoke_commands"]) >= 1, (
        f"{surface_name}.success_evidence must list at least one smoke_command"
    )


def test_plugin_success_evidence_structure() -> None:
    _check_success_evidence("plugin")


def test_mcp_success_evidence_structure() -> None:
    _check_success_evidence("mcp")


def test_federation_success_evidence_structure() -> None:
    _check_success_evidence("federation")


def test_plugin_success_evidence_proof_artifacts_exist() -> None:
    """All plugin success proof_artifacts must resolve to real files."""
    artifacts = _bundle()["surfaces"]["plugin"]["success_evidence"]["proof_artifacts"]
    for art in artifacts:
        assert (PROJECT_ROOT / art).exists(), (
            f"Plugin success proof_artifact does not exist: {art!r}"
        )


def test_mcp_success_evidence_proof_artifacts_exist() -> None:
    """All MCP success proof_artifacts must resolve to real files."""
    artifacts = _bundle()["surfaces"]["mcp"]["success_evidence"]["proof_artifacts"]
    for art in artifacts:
        assert (PROJECT_ROOT / art).exists(), (
            f"MCP success proof_artifact does not exist: {art!r}"
        )


def test_federation_success_evidence_proof_artifacts_exist() -> None:
    """All federation success proof_artifacts must resolve to real files."""
    artifacts = _bundle()["surfaces"]["federation"]["success_evidence"]["proof_artifacts"]
    for art in artifacts:
        assert (PROJECT_ROOT / art).exists(), (
            f"Federation success proof_artifact does not exist: {art!r}"
        )


# ---------------------------------------------------------------------------
# 4. fail_close_evidence — per surface
# ---------------------------------------------------------------------------


def _check_fail_close_evidence(surface_name: str) -> None:
    fce = _bundle()["surfaces"][surface_name]["fail_close_evidence"]
    assert "contract_ref" in fce and fce["contract_ref"], (
        f"{surface_name}.fail_close_evidence must have a non-empty contract_ref"
    )
    assert (PROJECT_ROOT / fce["contract_ref"]).is_file(), (
        f"{surface_name}.fail_close_evidence.contract_ref {fce['contract_ref']!r} does not exist"
    )
    assert "triggers" in fce and len(fce["triggers"]) >= 1, (
        f"{surface_name}.fail_close_evidence must list at least one trigger"
    )
    assert "rollback_target" in fce and fce["rollback_target"], (
        f"{surface_name}.fail_close_evidence must have a non-empty rollback_target"
    )


def test_plugin_fail_close_evidence_structure() -> None:
    _check_fail_close_evidence("plugin")


def test_mcp_fail_close_evidence_structure() -> None:
    _check_fail_close_evidence("mcp")


def test_federation_fail_close_evidence_structure() -> None:
    _check_fail_close_evidence("federation")


def test_mcp_fail_close_evidence_has_never_sole_production_critical_note() -> None:
    """MCP fail_close_evidence must carry the never-sole-production-critical note."""
    fce = _bundle()["surfaces"]["mcp"]["fail_close_evidence"]
    note = fce.get("never_sole_production_critical_note", "")
    assert note, "MCP fail_close_evidence must include never_sole_production_critical_note"
    assert "fail-close" in note.lower() or "stop" in note.lower(), (
        "never_sole_production_critical_note must describe fail-close/stop action"
    )


# ---------------------------------------------------------------------------
# 5. rollback_evidence — per surface
# ---------------------------------------------------------------------------


def _check_rollback_evidence(surface_name: str) -> None:
    re_ = _bundle()["surfaces"][surface_name]["rollback_evidence"]
    assert "runbook_ref" in re_ and re_["runbook_ref"], (
        f"{surface_name}.rollback_evidence must have a non-empty runbook_ref"
    )
    ref_file = re_["runbook_ref"].split("#")[0]
    assert (PROJECT_ROOT / ref_file).is_file(), (
        f"{surface_name}.rollback_evidence.runbook_ref {ref_file!r} does not exist"
    )
    assert "runbook_section" in re_ and re_["runbook_section"], (
        f"{surface_name}.rollback_evidence must name the runbook_section"
    )
    assert "verification_commands" in re_ and len(re_["verification_commands"]) >= 1, (
        f"{surface_name}.rollback_evidence must list at least one verification_command"
    )
    assert "fallback_target" in re_ and re_["fallback_target"], (
        f"{surface_name}.rollback_evidence must have a non-empty fallback_target"
    )


def test_plugin_rollback_evidence_structure() -> None:
    _check_rollback_evidence("plugin")


def test_mcp_rollback_evidence_structure() -> None:
    _check_rollback_evidence("mcp")


def test_federation_rollback_evidence_structure() -> None:
    _check_rollback_evidence("federation")


def test_federation_rollback_evidence_fallback_ends_at_single_node() -> None:
    """Federation rollback_evidence.fallback_target must end at single-node."""
    ft = _bundle()["surfaces"]["federation"]["rollback_evidence"]["fallback_target"]
    assert "single-node" in ft, (
        "Federation rollback_evidence.fallback_target must reference single-node"
    )


def test_mcp_rollback_evidence_fallback_targets_core_path() -> None:
    """MCP rollback_evidence.fallback_target must reference CLI/API/core."""
    ft = _bundle()["surfaces"]["mcp"]["rollback_evidence"]["fallback_target"]
    assert "CLI" in ft or "core" in ft.lower(), (
        "MCP rollback_evidence.fallback_target must reference CLI/API/core"
    )


# ---------------------------------------------------------------------------
# 6. operator_acceptance_view
# ---------------------------------------------------------------------------


def test_operator_acceptance_view_has_required_keys() -> None:
    """operator_acceptance_view must have description, required_checks, and ssot_refs."""
    oav = _bundle()["operator_acceptance_view"]
    for key in ("description", "required_checks", "ssot_refs"):
        assert key in oav, f"operator_acceptance_view missing key: {key!r}"


def test_operator_acceptance_view_required_checks_non_empty() -> None:
    """operator_acceptance_view.required_checks must have at least 3 entries."""
    checks = _bundle()["operator_acceptance_view"]["required_checks"]
    assert isinstance(checks, list) and len(checks) >= 3, (
        "operator_acceptance_view.required_checks must list at least 3 checks"
    )


def test_operator_acceptance_view_ssot_refs_are_real_files() -> None:
    """All ssot_refs in operator_acceptance_view must resolve to real files."""
    refs = _bundle()["operator_acceptance_view"]["ssot_refs"]
    assert isinstance(refs, list) and len(refs) >= 3, (
        "operator_acceptance_view.ssot_refs must list at least 3 references"
    )
    for ref in refs:
        ref_file = ref.split("#")[0]
        assert (PROJECT_ROOT / ref_file).is_file(), (
            f"operator_acceptance_view ssot_ref does not exist: {ref_file!r}"
        )


def test_operator_acceptance_view_covers_all_three_surfaces() -> None:
    """operator_acceptance_view.required_checks must name all three surfaces."""
    checks_text = " ".join(_bundle()["operator_acceptance_view"]["required_checks"])
    for surface in ("plugin", "mcp", "federation"):
        assert surface.lower() in checks_text.lower(), (
            f"operator_acceptance_view required_checks must mention surface: {surface}"
        )


# ---------------------------------------------------------------------------
# 7. Cross-consistency: bundle journey_ids match ecosystem-supported-journeys.json
# ---------------------------------------------------------------------------


def test_bundle_journey_ids_match_supported_journeys() -> None:
    """journey_id in each surface entry must match ecosystem-supported-journeys.json."""
    bundle_surfaces = _bundle()["surfaces"]
    journeys_data = json.loads(JOURNEYS_JSON.read_text(encoding="utf-8"))
    for jrn in journeys_data["journeys"]:
        surface = jrn["surface"]
        if surface in bundle_surfaces:
            assert bundle_surfaces[surface]["journey_id"] == jrn["journey_id"], (
                f"Proof bundle surface {surface!r} journey_id "
                f"{bundle_surfaces[surface]['journey_id']!r} does not match "
                f"ecosystem-supported-journeys.json value {jrn['journey_id']!r}"
            )


def test_bundle_fail_close_contract_refs_match_canonical_contract() -> None:
    """Every surface's fail_close_evidence.contract_ref must point to the canonical
    ecosystem-fail-close-contract.json."""
    bundle_surfaces = _bundle()["surfaces"]
    canonical = "docs/04-releases/_truth/ecosystem-fail-close-contract.json"
    for surface_name, surface in bundle_surfaces.items():
        ref = surface["fail_close_evidence"]["contract_ref"]
        assert ref == canonical, (
            f"Surface {surface_name!r} contract_ref {ref!r} must equal {canonical!r}"
        )


def test_bundle_rollback_runbook_refs_match_canonical_runbook() -> None:
    """Every surface's rollback_evidence.runbook_ref must point to the canonical
    ecosystem-rollback-runbook.md (possibly with a # anchor)."""
    bundle_surfaces = _bundle()["surfaces"]
    canonical_prefix = "docs/03-operations/ecosystem-rollback-runbook.md"
    for surface_name, surface in bundle_surfaces.items():
        ref = surface["rollback_evidence"]["runbook_ref"]
        assert ref.startswith(canonical_prefix), (
            f"Surface {surface_name!r} runbook_ref {ref!r} must start with "
            f"{canonical_prefix!r}"
        )


# ---------------------------------------------------------------------------
# 8. Human-facing acceptance view: productization profile references bundle
# ---------------------------------------------------------------------------


def test_productization_profile_references_proof_bundle() -> None:
    """ecosystem-productization-profile.md must reference the proof-bundle JSON."""
    content = PRODUCTIZATION_PROFILE.read_text(encoding="utf-8")
    assert "ecosystem-scenario-proof-bundle.json" in content, (
        "ecosystem-productization-profile.md must reference "
        "ecosystem-scenario-proof-bundle.json"
    )


def test_productization_profile_has_operator_acceptance_view_section() -> None:
    """ecosystem-productization-profile.md must have an Operator Acceptance View section."""
    content = PRODUCTIZATION_PROFILE.read_text(encoding="utf-8")
    assert (
        "Operator Acceptance View" in content
        or "operator acceptance view" in content.lower()
    ), (
        "ecosystem-productization-profile.md must contain an "
        "'Operator Acceptance View' section"
    )


def test_productization_profile_acceptance_view_covers_all_surfaces() -> None:
    """The acceptance view in ecosystem-productization-profile.md must mention
    plugin, mcp/MCP, and federation."""
    content = PRODUCTIZATION_PROFILE.read_text(encoding="utf-8")
    # Extract section roughly around "Operator Acceptance View"
    idx = content.lower().find("operator acceptance view")
    assert idx != -1, "No 'Operator Acceptance View' section found"
    section = content[idx: idx + 2000]
    for surface in ("plugin", "mcp", "federation"):
        assert surface.lower() in section.lower(), (
            f"Operator Acceptance View section must mention surface: {surface}"
        )


# ---------------------------------------------------------------------------
# 9. governance_readiness doc references the proof bundle
# ---------------------------------------------------------------------------


def test_governance_readiness_references_proof_bundle() -> None:
    """ecosystem-governance-readiness.md must reference ecosystem-scenario-proof-bundle.json."""
    content = GOVERNANCE_READINESS.read_text(encoding="utf-8")
    assert "ecosystem-scenario-proof-bundle.json" in content, (
        "ecosystem-governance-readiness.md must reference "
        "ecosystem-scenario-proof-bundle.json"
    )
