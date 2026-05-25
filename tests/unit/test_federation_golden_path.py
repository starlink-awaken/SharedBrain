from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: tests/unit
Summary: Focused golden-path tests for the federation track of SharedBrain B-OS.
         Freezes single-node baseline, promotion flow, demotion path, smoke commands,
         proof artifacts, and ecosystem-boundary language.
Authority: docs/AGENTS.md
---
"""

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

_FED_PROFILE_MD = PROJECT_ROOT / "docs/03-operations/federation-productization-profile.md"
_FED_PROFILE_JSON = PROJECT_ROOT / "docs/04-releases/_truth/federation-productization-profile.json"
_JOURNEYS_JSON = PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-supported-journeys.json"
_FAIL_CLOSE_JSON = PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-fail-close-contract.json"
_OPERATOR_READINESS_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-operator-readiness.json"
)
_ROLLBACK_RUNBOOK_MD = PROJECT_ROOT / "docs/03-operations/ecosystem-rollback-runbook.md"
_GOVERNANCE_READINESS_MD = PROJECT_ROOT / "docs/03-operations/ecosystem-governance-readiness.md"
_ECOSYSTEM_PROFILE_MD = PROJECT_ROOT / "docs/03-operations/ecosystem-productization-profile.md"

# ---------------------------------------------------------------------------
# Requirement 1: single-node default path is explicit
# ---------------------------------------------------------------------------


def test_single_node_is_explicit_default_in_doc() -> None:
    """federation-productization-profile.md must name single-node as the only default baseline."""
    content = _FED_PROFILE_MD.read_text(encoding="utf-8")
    assert "single-node" in content, "doc missing 'single-node'"
    assert (
        "only baseline default" in content or "only default" in content.lower()
        or "single-node` tier is the only baseline" in content
    ), "doc must explicitly call single-node the only baseline"


def test_single_node_is_explicit_default_in_json() -> None:
    """federation-productization-profile.json must have default_tier='single-node' and only
    single-node with default_path=true."""
    profile = json.loads(_FED_PROFILE_JSON.read_text(encoding="utf-8"))

    assert profile["default_tier"] == "single-node", "JSON default_tier must be 'single-node'"
    assert profile["tiers"]["single-node"]["default_path"] is True
    assert profile["tiers"]["trusted-cluster"]["default_path"] is False
    assert profile["tiers"]["wan-federation"]["default_path"] is False


# ---------------------------------------------------------------------------
# Requirement 2: promotion path is explicit (single-node → promotion-review →
#                 trusted-cluster-rollout → tier-health-check)
# ---------------------------------------------------------------------------


def test_golden_path_steps_explicit_in_doc() -> None:
    """federation-productization-profile.md must have an explicit Golden Path section
    naming all four promotion steps."""
    content = _FED_PROFILE_MD.read_text(encoding="utf-8")

    assert "Golden Path" in content or "golden path" in content.lower(), (
        "doc missing 'Golden Path' section"
    )
    for step in (
        "single-node-baseline",
        "promotion-review",
        "trusted-cluster-rollout",
        "tier-health-check",
    ):
        assert step in content, f"doc missing golden path step: {step}"


def test_golden_path_frozen_in_json() -> None:
    """federation-productization-profile.json must include a golden_path key with the
    canonical four-step sequence."""
    profile = json.loads(_FED_PROFILE_JSON.read_text(encoding="utf-8"))

    assert "golden_path" in profile, "JSON missing 'golden_path' key"
    gp = profile["golden_path"]
    assert "steps" in gp, "golden_path missing 'steps'"
    assert gp["steps"] == [
        "single-node-baseline",
        "promotion-review",
        "trusted-cluster-rollout",
        "tier-health-check",
    ], f"golden_path steps mismatch: {gp['steps']}"
    assert "journey_id" in gp, "golden_path missing 'journey_id'"
    assert gp["journey_id"] == "federation-min-supported-journey"


def test_promotion_path_consistent_with_journeys_json() -> None:
    """ecosystem-supported-journeys.json federation journey must match the golden path."""
    journeys = json.loads(_JOURNEYS_JSON.read_text(encoding="utf-8"))
    fed = next((j for j in journeys["journeys"] if j["surface"] == "federation"), None)
    assert fed is not None, "no 'federation' journey in ecosystem-supported-journeys.json"
    assert fed["steps"] == [
        "single-node-baseline",
        "promotion-review",
        "trusted-cluster-rollout",
        "tier-health-check",
    ], f"federation journey steps mismatch: {fed['steps']}"
    assert fed["journey_id"] == "federation-min-supported-journey"


# ---------------------------------------------------------------------------
# Requirement 3: demotion / rollback route is explicit
# ---------------------------------------------------------------------------


def test_demotion_path_explicit_in_doc() -> None:
    """federation-productization-profile.md must explicitly describe the demotion path
    ending at single-node."""
    content = _FED_PROFILE_MD.read_text(encoding="utf-8")

    assert (
        "demot" in content.lower()
    ), "doc must mention demotion (demote/demotion)"
    assert "single-node" in content
    # The doc should reference the rollback runbook for federation
    assert "ecosystem-rollback-runbook" in content or "rollback" in content.lower(), (
        "doc should reference rollback runbook"
    )


def test_demotion_path_frozen_in_json() -> None:
    """federation-productization-profile.json must include a demotion_path key."""
    profile = json.loads(_FED_PROFILE_JSON.read_text(encoding="utf-8"))

    assert "demotion_path" in profile, "JSON missing 'demotion_path' key"
    dp = profile["demotion_path"]
    assert "target" in dp, "demotion_path missing 'target'"
    assert dp["target"] == "single-node", "demotion_path target must be 'single-node'"
    assert "steps" in dp, "demotion_path missing 'steps'"
    assert len(dp["steps"]) > 0, "demotion_path steps must not be empty"


def test_rollback_runbook_has_explicit_federation_demotion_section() -> None:
    """ecosystem-rollback-runbook.md must contain an explicit Federation rollback / demotion
    section with commands and a target tier."""
    runbook = _ROLLBACK_RUNBOOK_MD.read_text(encoding="utf-8")

    assert (
        "Federation rollback path" in runbook or "## Federation" in runbook
    ), "runbook missing Federation rollback section"
    # Demotion target must be present
    assert "single-node" in runbook
    # Must include at least one actionable verification command
    assert "bos pulse" in runbook or "bos health" in runbook


def test_fail_close_contract_has_federation_demotion_target() -> None:
    """ecosystem-fail-close-contract.json federation surface must name a rollback_target."""
    contract = json.loads(_FAIL_CLOSE_JSON.read_text(encoding="utf-8"))

    fed = contract["surface_contracts"].get("federation")
    assert fed is not None, "fail-close contract missing 'federation' surface"
    assert "rollback_target" in fed, "federation surface_contract missing 'rollback_target'"
    assert "single-node" in fed["rollback_target"]
    assert "fail_close_triggers" in fed, "federation surface_contract missing fail_close_triggers"
    assert len(fed["fail_close_triggers"]) > 0


# ---------------------------------------------------------------------------
# Requirement 4: smoke / health validation commands are explicit
# ---------------------------------------------------------------------------


def test_acceptance_checks_per_step_in_doc() -> None:
    """federation-productization-profile.md must list at least one acceptance or
    health-check command for the key golden-path steps."""
    content = _FED_PROFILE_MD.read_text(encoding="utf-8")

    # At minimum the doc must reference the health/smoke commands
    assert "bos health" in content or "bos pulse" in content, (
        "doc must include at least one smoke/health command (bos health or bos pulse)"
    )
    # Acceptance/smoke section must exist
    assert (
        "acceptance" in content.lower()
        or "smoke" in content.lower()
        or "validation command" in content.lower()
        or "health check" in content.lower()
    ), "doc must have an acceptance/smoke/health-check section"


def test_acceptance_checks_frozen_in_json() -> None:
    """federation-productization-profile.json must include acceptance_checks with at least
    one command per key step."""
    profile = json.loads(_FED_PROFILE_JSON.read_text(encoding="utf-8"))

    assert "acceptance_checks" in profile, "JSON missing 'acceptance_checks' key"
    ac = profile["acceptance_checks"]
    for step in ("single-node-baseline", "tier-health-check"):
        assert step in ac, f"acceptance_checks missing step: {step}"
        assert isinstance(ac[step], list) and len(ac[step]) > 0, (
            f"acceptance_checks[{step}] must have at least one command"
        )


def test_rollback_runbook_has_explicit_federation_verification_commands() -> None:
    """ecosystem-rollback-runbook.md federation section must contain explicit
    bos pulse/health/kubectl verification commands."""
    runbook = _ROLLBACK_RUNBOOK_MD.read_text(encoding="utf-8")

    assert "bos pulse --follow --metrics --slo" in runbook, (
        "runbook missing 'bos pulse --follow --metrics --slo' command"
    )
    assert "bos health" in runbook, "runbook missing 'bos health' command"


# ---------------------------------------------------------------------------
# Requirement 5: readiness / proof artifacts are explicit
# ---------------------------------------------------------------------------


def test_proof_artifacts_named_in_doc() -> None:
    """federation-productization-profile.md must name at least one proof artifact."""
    content = _FED_PROFILE_MD.read_text(encoding="utf-8")

    assert "federation-productization-profile.json" in content, (
        "doc must reference federation-productization-profile.json as proof artifact"
    )
    assert "proof" in content.lower() or "evidence" in content.lower(), (
        "doc must mention proof/evidence artifacts"
    )


def test_proof_requirements_frozen_in_json() -> None:
    """federation-productization-profile.json must include proof_requirements with at least
    one tracked proof artifact and required readiness fields."""
    profile = json.loads(_FED_PROFILE_JSON.read_text(encoding="utf-8"))

    assert "proof_requirements" in profile, "JSON missing 'proof_requirements' key"
    pr = profile["proof_requirements"]
    assert "artifacts" in pr, "proof_requirements missing 'artifacts'"
    assert any(
        "federation-productization-profile.json" in str(item) for item in pr["artifacts"]
    ), "proof_requirements.artifacts must include federation-productization-profile.json"
    assert "readiness_fields" in pr, "proof_requirements missing 'readiness_fields'"
    assert len(pr["readiness_fields"]) > 0


def test_operator_readiness_json_covers_federation_fields() -> None:
    """ecosystem-operator-readiness.json must list fields that cover federation readiness."""
    readiness = json.loads(_OPERATOR_READINESS_JSON.read_text(encoding="utf-8"))

    required = readiness.get("required_fields", [])
    for field in ("proof_artifacts", "rollback_rehearsed", "governance_approval_record"):
        assert field in required, f"operator_readiness.json missing required field: {field}"

    prod_crit = readiness.get("production_critical_requires", [])
    assert any("rollback_rehearsed" in s for s in prod_crit), (
        "production_critical_requires must mention rollback_rehearsed"
    )

    federation = readiness.get("surfaces", {}).get("federation")
    assert federation is not None, "ecosystem-operator-readiness.json must define surfaces.federation"
    assert federation["journey_id"] == "federation-min-supported-journey"


def test_governance_readiness_doc_lists_federation_proof_requirements() -> None:
    """ecosystem-governance-readiness.md Federation checklist must reference proof artifact."""
    content = _GOVERNANCE_READINESS_MD.read_text(encoding="utf-8")

    assert "federation" in content.lower()
    assert "federation-productization-profile.json" in content, (
        "governance readiness doc must reference federation-productization-profile.json"
    )
    assert "rollback rehearsal" in content.lower(), (
        "governance readiness doc must require rollback rehearsal for federation"
    )


# ---------------------------------------------------------------------------
# Requirement 6: federation is clearly bounded (ecosystem growth surface only,
#                never universal default / runtime core)
# ---------------------------------------------------------------------------


def test_federation_bounded_as_ecosystem_growth_surface_in_profile_doc() -> None:
    """federation-productization-profile.md must state federation is an ecosystem growth
    surface and is never runtime core."""
    content = _FED_PROFILE_MD.read_text(encoding="utf-8")

    assert "ecosystem growth surface" in content, (
        "doc must label federation as 'ecosystem growth surface'"
    )
    # Must not claim federation is runtime core default
    assert "never runtime core" in content or "not runtime core" in content.lower() or (
        "runtime core" in content.lower() and "never" in content.lower()
    ), "doc must state federation is never runtime core"


def test_federation_bounded_in_ecosystem_profile_doc() -> None:
    """ecosystem-productization-profile.md must show federation as non-default in the table."""
    content = _ECOSYSTEM_PROFILE_MD.read_text(encoding="utf-8")

    assert "single-node" in content, "ecosystem profile must mention single-node"
    assert "ecosystem growth" in content.lower(), (
        "ecosystem profile must describe federation as ecosystem growth surface"
    )
    assert "runtime core default path" in content.lower(), (
        "ecosystem profile must state the runtime core default path clearly"
    )


def test_federation_not_runtime_core_in_journeys_json() -> None:
    """ecosystem-supported-journeys.json runtime_core_default_path must not include federation."""
    journeys = json.loads(_JOURNEYS_JSON.read_text(encoding="utf-8"))

    rcdp = journeys.get("runtime_core_default_path", "")
    assert "federation" not in rcdp.lower(), (
        "runtime_core_default_path must not include federation"
    )
    assert "CLI" in rcdp or "daemon" in rcdp, (
        "runtime_core_default_path must describe CLI/daemon core path"
    )


def test_federation_surface_has_explicit_fallback_in_journeys_json() -> None:
    """Federation journey must explicitly end fallback at single-node (not blank or generic)."""
    journeys = json.loads(_JOURNEYS_JSON.read_text(encoding="utf-8"))
    fed = next((j for j in journeys["journeys"] if j["surface"] == "federation"), None)
    assert fed is not None
    assert "single-node" in fed.get("fallback_target", ""), (
        "federation journey fallback_target must end at 'single-node'"
    )


def test_federation_journey_points_to_real_starter_directory() -> None:
    journeys = json.loads(_JOURNEYS_JSON.read_text(encoding="utf-8"))
    fed = next(j for j in journeys["journeys"] if j["surface"] == "federation")
    assert fed["starter_sample_ref"] == "demos/examples/ecosystem/federation_single_node/"
    starter_dir = PROJECT_ROOT / fed["starter_sample_ref"]
    assert starter_dir.is_dir()
    assert (starter_dir / "README.md").is_file()
    assert (starter_dir / "single_node_checklist.yaml").is_file()
