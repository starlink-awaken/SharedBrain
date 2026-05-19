from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: >
  Frozen golden-path guardrails for the MCP bridge bounded integration track.
  Validates that a builder can identify the canonical entrypoint, bounded sample
  flow, smoke validation commands, fallback to core, fail-close posture, and
  proof artifacts — and that MCP is never the sole production-critical path.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test MCP Golden Path ≡ Test
# 内涵 ≝ {Test, MCP, GoldenPath, BoundedBridge}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMCPGoldenPath)}
# 功能 ⊢ {Entrypoint, SampleFlow, SmokeValidation, Fallback, FailClose}
# =============================================================================

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MCP_DOC = PROJECT_ROOT / "docs/02-developers/03-api/66-mcp-resources-and-prompts.md"
JOURNEYS_JSON = PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-supported-journeys.json"
FAIL_CLOSE_JSON = PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-fail-close-contract.json"
OPERATOR_READINESS_JSON = PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-operator-readiness.json"
PRODUCTIZATION_PROFILE = PROJECT_ROOT / "docs/03-operations/ecosystem-productization-profile.md"
ROLLBACK_RUNBOOK = PROJECT_ROOT / "docs/03-operations/ecosystem-rollback-runbook.md"
GOVERNANCE_READINESS = PROJECT_ROOT / "docs/03-operations/ecosystem-governance-readiness.md"
API_README = PROJECT_ROOT / "docs/02-developers/03-api/README.md"


# ---------------------------------------------------------------------------
# 1. Canonical entrypoint
# ---------------------------------------------------------------------------

def test_mcp_doc_canonical_entrypoint_is_bos_mcp_start() -> None:
    """Builder can identify `bos mcp start` as the primary CLI entrypoint."""
    content = MCP_DOC.read_text(encoding="utf-8")
    assert "bos mcp start" in content, "MCP doc must document `bos mcp start` as the primary CLI entrypoint"
    # CLI-first; direct python invocation should be labelled for debugging only, not default
    assert "Via CLI (recommended)" in content or "# Via CLI" in content, (
        "MCP doc must mark the `bos mcp start` path as recommended/primary"
    )


def test_mcp_doc_is_listed_as_entrypoint_in_supported_journeys() -> None:
    """ecosystem-supported-journeys.json must name the MCP doc as the journey entrypoint."""
    data = json.loads(JOURNEYS_JSON.read_text(encoding="utf-8"))
    mcp_journey = next((j for j in data["journeys"] if j["surface"] == "mcp"), None)
    assert mcp_journey is not None, "Journeys JSON missing MCP surface entry"
    assert mcp_journey["entrypoint"] == "docs/02-developers/03-api/66-mcp-resources-and-prompts.md", (
        "MCP journey entrypoint must point to 66-mcp-resources-and-prompts.md"
    )


# ---------------------------------------------------------------------------
# 2. Bounded sample flow / minimum supported journey
# ---------------------------------------------------------------------------

def test_mcp_doc_has_journey_id_and_all_steps() -> None:
    """MCP doc must state the journey ID and all four bounded steps."""
    content = MCP_DOC.read_text(encoding="utf-8")
    assert "mcp-min-supported-journey" in content, (
        "MCP doc must reference journey ID `mcp-min-supported-journey`"
    )
    for step in ("start", "health-check", "list-resources", "invoke-bounded-request"):
        assert step in content, f"MCP doc must include journey step: {step}"


def test_mcp_supported_journeys_json_has_required_fields() -> None:
    """ecosystem-supported-journeys.json MCP entry must have all required golden-path fields."""
    data = json.loads(JOURNEYS_JSON.read_text(encoding="utf-8"))
    mcp = next((j for j in data["journeys"] if j["surface"] == "mcp"), None)
    assert mcp is not None, "Missing MCP journey entry"

    required_fields = (
        "journey_id", "primary_actor", "entrypoint", "steps",
        "success_condition", "fallback_target", "proof_artifacts", "smoke_commands",
    )
    for field in required_fields:
        assert field in mcp, f"MCP journey entry missing field: {field}"

    assert mcp["journey_id"] == "mcp-min-supported-journey"
    assert mcp["steps"] == ["start", "health-check", "list-resources", "invoke-bounded-request"]
    assert len(mcp["smoke_commands"]) >= 3, (
        "smoke_commands must contain at least 3 entries (health, list-resources, invoke)"
    )


# ---------------------------------------------------------------------------
# 3. Smoke validation commands
# ---------------------------------------------------------------------------

def test_mcp_doc_has_smoke_validation_section() -> None:
    """MCP doc must contain a dedicated Smoke validation section with curl commands."""
    content = MCP_DOC.read_text(encoding="utf-8")
    assert "## Smoke validation" in content or "# Smoke validation" in content, (
        "MCP doc must have a '## Smoke validation' section"
    )


def test_mcp_doc_smoke_section_covers_health_resources_and_invoke() -> None:
    """Smoke section must include health-check, list-resources, and invoke-bounded-request commands."""
    content = MCP_DOC.read_text(encoding="utf-8")
    # Smoke section must cover all three smoke steps
    assert "curl" in content and "/health" in content, (
        "Smoke section must include a curl call to /health"
    )
    assert 'resources/list' in content, (
        "Smoke section must include a resources/list JSON-RPC call"
    )
    # The bounded invoke must use a real bounded method (prompts/get or tools/call)
    assert 'bos_query' in content or 'prompts/get' in content, (
        "Smoke section must include a bounded prompts/get invoke example"
    )


def test_mcp_supported_journeys_smoke_commands_cover_all_steps() -> None:
    """smoke_commands in the JSON must cover health, list-resources, and invoke."""
    data = json.loads(JOURNEYS_JSON.read_text(encoding="utf-8"))
    mcp = next((j for j in data["journeys"] if j["surface"] == "mcp"), None)
    assert mcp is not None

    cmds = " ".join(mcp.get("smoke_commands", []))
    assert "/health" in cmds, "smoke_commands must include health check"
    assert "resources/list" in cmds, "smoke_commands must include resources/list"
    assert "prompts/get" in cmds or "bos_query" in cmds, (
        "smoke_commands must include a bounded invoke (prompts/get / bos_query)"
    )


# ---------------------------------------------------------------------------
# 4. Fallback to CLI/API/core route
# ---------------------------------------------------------------------------

def test_mcp_doc_has_explicit_fallback_to_core() -> None:
    """MCP doc must explicitly state the fallback route to CLI/API/core."""
    content = MCP_DOC.read_text(encoding="utf-8")
    assert "CLI/API/core" in content or "CLI/API/core call path" in content, (
        "MCP doc must document the fallback to CLI/API/core call path"
    )
    assert "Fallback to core" in content or "fallback" in content.lower(), (
        "MCP doc must explicitly mention fallback"
    )


def test_mcp_supported_journeys_fallback_target_points_to_core() -> None:
    """MCP journey fallback_target must reference the CLI/API/core call path."""
    data = json.loads(JOURNEYS_JSON.read_text(encoding="utf-8"))
    mcp = next((j for j in data["journeys"] if j["surface"] == "mcp"), None)
    assert mcp is not None
    assert "CLI" in mcp["fallback_target"] or "core" in mcp["fallback_target"].lower(), (
        "MCP journey fallback_target must reference the CLI/API/core call path"
    )


def test_mcp_rollback_runbook_has_mcp_fallback_route_section() -> None:
    """Ecosystem rollback runbook must document the MCP rollback path and fallback route."""
    content = ROLLBACK_RUNBOOK.read_text(encoding="utf-8")
    assert "MCP rollback path" in content or "## MCP rollback" in content, (
        "Rollback runbook must contain an MCP rollback path section"
    )
    assert "bos mcp stop" in content, "MCP rollback runbook must include `bos mcp stop` command"
    assert "CLI/API/core" in content or "core call path" in content, (
        "MCP rollback runbook must document the core call path fallback"
    )


# ---------------------------------------------------------------------------
# 5. Fail-close posture and readiness/proof references
# ---------------------------------------------------------------------------

def test_mcp_doc_references_fail_close_contract_json() -> None:
    """MCP doc must reference the machine-readable fail-close contract."""
    content = MCP_DOC.read_text(encoding="utf-8")
    assert "ecosystem-fail-close-contract.json" in content, (
        "MCP doc must reference `ecosystem-fail-close-contract.json`"
    )


def test_mcp_doc_references_productization_profile_and_rollback_runbook() -> None:
    """MCP doc must reference the productization profile and rollback runbook."""
    content = MCP_DOC.read_text(encoding="utf-8")
    assert "ecosystem-productization-profile.md" in content, (
        "MCP doc must reference `ecosystem-productization-profile.md`"
    )
    assert "ecosystem-rollback-runbook.md" in content, (
        "MCP doc must reference `ecosystem-rollback-runbook.md`"
    )


def test_mcp_fail_close_contract_json_has_mcp_surface_with_required_triggers() -> None:
    """ecosystem-fail-close-contract.json must have an MCP surface with all four fail-close triggers."""
    data = json.loads(FAIL_CLOSE_JSON.read_text(encoding="utf-8"))
    assert "surface_contracts" in data, "Fail-close contract missing surface_contracts"
    mcp = data["surface_contracts"].get("mcp")
    assert mcp is not None, "Fail-close contract missing MCP surface"
    assert "rollback_target" in mcp, "MCP fail-close surface missing rollback_target"
    assert "fail_close_triggers" in mcp, "MCP fail-close surface missing fail_close_triggers"

    triggers = mcp["fail_close_triggers"]
    assert any("health" in t.lower() for t in triggers), (
        "MCP fail-close triggers must include health check failure"
    )
    assert any("approval" in t.lower() for t in triggers), (
        "MCP fail-close triggers must include high-risk request without approval"
    )


def test_mcp_fail_close_contract_has_never_sole_production_critical_policy() -> None:
    """Fail-close contract must explicitly state the never-sole-production-critical policy for MCP."""
    data = json.loads(FAIL_CLOSE_JSON.read_text(encoding="utf-8"))
    mcp = data.get("surface_contracts", {}).get("mcp", {})
    assert "never_sole_production_critical_policy" in mcp, (
        "MCP fail-close surface must include `never_sole_production_critical_policy` field"
    )
    policy = mcp["never_sole_production_critical_policy"]
    assert "fail-close" in policy.lower() or "stop" in policy.lower(), (
        "never_sole_production_critical_policy must describe the fail-close/stop action"
    )


def test_mcp_operator_readiness_json_requires_proof_artifacts() -> None:
    """ecosystem-operator-readiness.json must require proof_artifacts for production-critical use."""
    data = json.loads(OPERATOR_READINESS_JSON.read_text(encoding="utf-8"))
    assert "proof_artifacts" in data.get("required_fields", []), (
        "Operator readiness required_fields must include proof_artifacts"
    )
    production_reqs = " ".join(data.get("production_critical_requires", []))
    assert "proof_artifacts" in production_reqs, (
        "production_critical_requires must mention proof_artifacts"
    )


def test_mcp_operator_readiness_json_has_surface_record() -> None:
    data = json.loads(OPERATOR_READINESS_JSON.read_text(encoding="utf-8"))
    mcp = data.get("surfaces", {}).get("mcp")

    assert mcp is not None, "ecosystem-operator-readiness.json must define surfaces.mcp"
    assert mcp["journey_id"] == "mcp-min-supported-journey"
    assert mcp["proof_artifacts"]


def test_mcp_supported_journeys_has_proof_artifacts() -> None:
    """MCP journey must list proof artifacts for the bounded integration."""
    data = json.loads(JOURNEYS_JSON.read_text(encoding="utf-8"))
    mcp = next((j for j in data["journeys"] if j["surface"] == "mcp"), None)
    assert mcp is not None
    assert len(mcp.get("proof_artifacts", [])) >= 1, (
        "MCP journey must list at least one proof artifact"
    )


# ---------------------------------------------------------------------------
# 6. MCP must never become the sole production-critical path
# ---------------------------------------------------------------------------

def test_mcp_doc_states_never_sole_production_critical() -> None:
    """MCP doc must explicitly state that MCP must never become the sole production-critical route."""
    content = MCP_DOC.read_text(encoding="utf-8")
    assert (
        "never" in content.lower()
        and ("sole production-critical" in content or "sole production" in content.lower())
    ), (
        "MCP doc must contain wording that MCP must never become the sole production-critical route"
    )


def test_mcp_boundary_notice_states_ecosystem_growth_surface() -> None:
    """MCP doc must clearly mark MCP as an ecosystem growth surface, not runtime core."""
    content = MCP_DOC.read_text(encoding="utf-8")
    assert "ecosystem growth surface" in content or "ecosystem growth" in content, (
        "MCP doc must mark MCP as an ecosystem growth surface"
    )
    assert "runtime core" in content.lower(), (
        "MCP doc must contrast MCP with the runtime core default path"
    )


def test_mcp_success_condition_excludes_sole_production_critical() -> None:
    """Journey success condition must state MCP must not become the sole production-critical route."""
    data = json.loads(JOURNEYS_JSON.read_text(encoding="utf-8"))
    mcp = next((j for j in data["journeys"] if j["surface"] == "mcp"), None)
    assert mcp is not None
    condition = mcp.get("success_condition", "")
    assert "sole production-critical" in condition or "not becoming" in condition, (
        "MCP journey success_condition must state MCP is not the sole production-critical route"
    )


# ---------------------------------------------------------------------------
# 7. Cross-document consistency
# ---------------------------------------------------------------------------

def test_mcp_productization_profile_has_mcp_journey_reference() -> None:
    """Productization profile must document the MCP minimum supported journey."""
    content = PRODUCTIZATION_PROFILE.read_text(encoding="utf-8")
    assert "mcp-min-supported-journey" in content, (
        "Productization profile must reference journey ID `mcp-min-supported-journey`"
    )
    assert "66-mcp-resources-and-prompts.md" in content, (
        "Productization profile must reference the MCP entrypoint doc"
    )


def test_mcp_governance_readiness_has_mcp_checklist() -> None:
    """Governance readiness doc must include an MCP checklist with the journey ID."""
    content = GOVERNANCE_READINESS.read_text(encoding="utf-8")
    assert "mcp-min-supported-journey" in content, (
        "Governance readiness must reference `mcp-min-supported-journey`"
    )
    assert "sole production-critical" in content or "not the sole production" in content, (
        "Governance readiness MCP checklist must state MCP is not the sole production-critical route"
    )


def test_api_readme_links_mcp_doc_and_ecosystem_docs() -> None:
    """API README must link to the MCP doc and ecosystem productization docs."""
    content = API_README.read_text(encoding="utf-8")
    assert "66-mcp-resources-and-prompts.md" in content, (
        "API README must link to the MCP resources doc"
    )
    assert "ecosystem-productization-profile.md" in content, (
        "API README must link to the ecosystem productization profile"
    )
    assert "ecosystem-rollback-runbook.md" in content, (
        "API README must link to the ecosystem rollback runbook"
    )


def test_mcp_journey_points_to_real_starter_directory() -> None:
    data = json.loads(JOURNEYS_JSON.read_text(encoding="utf-8"))
    mcp = next(j for j in data["journeys"] if j["surface"] == "mcp")
    assert mcp["starter_sample_ref"] == "demos/examples/ecosystem/mcp_minimal/"
    starter_dir = PROJECT_ROOT / mcp["starter_sample_ref"]
    assert starter_dir.is_dir()
    assert (starter_dir / "README.md").is_file()
    assert (starter_dir / "resources_list_request.json").is_file()
    assert (starter_dir / "prompts_get_request.json").is_file()
