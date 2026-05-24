# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
INTEGRATION_MODEL_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml"
)
COMPANION_PATH = PROJECT_ROOT / "docs/20-architecture/47-ecosystem-integration-model.md"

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
ALLOWED_FALLBACK_POSTURES = {"fail_closed", "bounded_degrade", "read_only", "planned"}
ALLOWED_APPROVAL_REQUIREMENTS = {"none", "conditional", "required", "planned"}
ALLOWED_EVIDENCE_REQUIREMENTS = {
    "none",
    "health_check",
    "approval_receipt",
    "audit_log",
    "planned",
}
ALLOWED_STATUS = {"active", "partial", "planned", "historical"}
REQUIRED_CAPABILITIES = {
    "sharedbrain.runtime_kernel",
    "kos.semantic_retrieval",
    "gateway.ingress_routing",
    "bos-skill-cli.skill_packaging",
}


def _load_integration_model() -> list[dict[str, object]]:
    content = yaml.safe_load(INTEGRATION_MODEL_PATH.read_text(encoding="utf-8"))
    assert isinstance(content, list)
    return content


def test_integration_model_ssot_contains_required_entries_and_allowed_values() -> None:
    entries = _load_integration_model()

    seen_capabilities: set[str] = set()
    for entry in entries:
        assert {
            "capability_id",
            "integration_mode",
            "trust_boundary",
            "read_path",
            "write_path",
            "fallback_posture",
            "approval_requirement",
            "evidence_requirement",
            "status",
        } <= entry.keys()
        seen_capabilities.add(str(entry["capability_id"]))
        assert entry["integration_mode"] in ALLOWED_INTEGRATION_MODES
        assert entry["trust_boundary"] in ALLOWED_TRUST_BOUNDARIES
        assert entry["fallback_posture"] in ALLOWED_FALLBACK_POSTURES
        assert entry["approval_requirement"] in ALLOWED_APPROVAL_REQUIREMENTS
        assert entry["evidence_requirement"] in ALLOWED_EVIDENCE_REQUIREMENTS
        assert entry["status"] in ALLOWED_STATUS

    assert REQUIRED_CAPABILITIES <= seen_capabilities


def test_integration_model_companion_exposes_ssot_relationships() -> None:
    content = COMPANION_PATH.read_text(encoding="utf-8")

    assert "# SharedBrain Ecosystem Integration Model" in content
    assert "20260524-ecosystem-integration-model.yaml" in content
    assert "20260524-ecosystem-capability-map.yaml" in content
    assert "20260524-ecosystem-control-plane-verbs.yaml" in content
    assert "20260524-ecosystem-operator-journey.yaml" in content


def test_active_and_architecture_routers_link_integration_model_assets() -> None:
    active_router = (PROJECT_ROOT / "docs/99-internal/05-wip/active/README.md").read_text(
        encoding="utf-8"
    )
    active_program = (
        PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8")
    architecture_router = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    assert "20260524-ecosystem-integration-model.yaml" in active_router
    assert "20260524-ecosystem-integration-model.yaml" in active_program
    assert "47-ecosystem-integration-model.md" in architecture_router
