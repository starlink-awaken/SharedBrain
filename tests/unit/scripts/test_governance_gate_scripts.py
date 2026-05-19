from __future__ import annotations

"""
# ---
# Type: Module
# Status: ACTIVE
# Version: 1.0.0
# Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
# Layer: L3
# ---
"""

# ---
# domain: tests
# layer: unit
# status: active
# ---

import json
from pathlib import Path

from tests.unit.bootstrap import load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENFORCE_MODULE_PATH = PROJECT_ROOT / "scripts" / "governance" / "enforce_wave_b_gate.py"
CONFLICT_MODULE_PATH = PROJECT_ROOT / "scripts" / "governance" / "check_ssot_conflicts.py"
BASELINE_MODULE_PATH = PROJECT_ROOT / "scripts" / "governance" / "validate_capability_baseline.py"
FRAGMENT_MODULE_PATH = PROJECT_ROOT / "scripts" / "governance" / "validate_release_fragments.py"
MATURITY_MODULE_PATH = PROJECT_ROOT / "scripts" / "governance" / "validate_maturity_registry.py"
SCORECARD_MODULE_PATH = PROJECT_ROOT / "scripts" / "governance" / "product_governance_scorecard.py"
CHANGE_SLICE_MODULE_PATH = PROJECT_ROOT / "scripts" / "governance" / "validate_change_slice_baseline.py"
GROWTH_BASELINE_MODULE_PATH = (
    PROJECT_ROOT / "scripts" / "governance" / "validate_growth_consistency_baseline.py"
)
GROWTH_LANE_TRUTHS_MODULE_PATH = (
    PROJECT_ROOT / "scripts" / "governance" / "validate_growth_lane_truths.py"
)
ECOSYSTEM_TRUTHS_MODULE_PATH = (
    PROJECT_ROOT / "scripts" / "governance" / "validate_ecosystem_truths.py"
)


def _load_enforce_module():
    return load_module_from_path("enforce_wave_b_gate_under_test", ENFORCE_MODULE_PATH)


def _load_conflict_module():
    return load_module_from_path("check_ssot_conflicts_under_test", CONFLICT_MODULE_PATH)


def _load_baseline_module():
    return load_module_from_path("validate_capability_baseline_under_test", BASELINE_MODULE_PATH)


def _load_fragment_module():
    return load_module_from_path("validate_release_fragments_under_test", FRAGMENT_MODULE_PATH)


def _load_maturity_module():
    return load_module_from_path("validate_maturity_registry_under_test", MATURITY_MODULE_PATH)


def _load_scorecard_module():
    return load_module_from_path("product_governance_scorecard_under_test", SCORECARD_MODULE_PATH)


def _load_change_slice_module():
    return load_module_from_path(
        "validate_change_slice_baseline_under_test",
        CHANGE_SLICE_MODULE_PATH,
    )


def _load_growth_baseline_module():
    return load_module_from_path(
        "validate_growth_consistency_baseline_under_test",
        GROWTH_BASELINE_MODULE_PATH,
    )


def _load_growth_lane_truths_module():
    return load_module_from_path(
        "validate_growth_lane_truths_under_test",
        GROWTH_LANE_TRUTHS_MODULE_PATH,
    )


def _load_ecosystem_module():
    return load_module_from_path(
        "validate_ecosystem_truths_under_test",
        ECOSYSTEM_TRUTHS_MODULE_PATH,
    )


def _write_valid_baseline(path: Path) -> None:
    baseline_module = _load_baseline_module()
    path.write_text(
        json.dumps(
            {
                "command_contract": {
                    "top_level_commands": sorted(baseline_module.collect_cli_commands())
                },
                "capability_records": [
                    {
                        "surface": "core-cli",
                        "maturity": "core",
                        "owner_domain": "D-Execution",
                        "truth_source": "bin/bos_cli/command_registry.py",
                        "evidence": "tests/unit/bin/test_main_command_contract.py",
                        "last_reviewed": "2026-05-15",
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_registry(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "version": 1,
                "entries": [
                    {
                        "surface": "release-governance-fragments",
                        "maturity": "core",
                        "owner_domain": "D-Governance",
                        "truth_source": "docs/04-releases/_fragments/feature-a.json",
                        "evidence": "tests/unit/scripts/test_governance_gate_scripts.py",
                        "last_reviewed": "2026-05-15",
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_fragment(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "fragment_id": "feature-a",
                "category": "feature",
                "change_type": "added",
                "summary": "Adds feature A",
                "evidence": "tests/unit/test_feature_a.py",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_change_slice_baseline(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "version": 1,
                "slice_budget": {
                    "max_changed_files": 20,
                    "max_runtime_changed_files": 10,
                    "runtime_roots": ["bin/", "nucleus/", "organs/", "scripts/", "workflows/"],
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_growth_baseline(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "version": 1,
                "records": [
                    {
                        "surface": "continuity-observability-cli",
                        "maturity": "mature",
                        "owner_domain": "D-Execution",
                        "truth_source": "docs/01-users/03-guides/cli-guide.md",
                        "evidence": "tests/unit/test_public_docs_quality.py",
                        "last_reviewed": "2026-05-15",
                    },
                    {
                        "surface": "ecosystem-plugin-lifecycle",
                        "maturity": "usable-but-narrow",
                        "owner_domain": "D-Gateway",
                        "truth_source": "docs/01-users/03-guides/extension-dev.md",
                        "evidence": "tests/unit/scripts/test_governance_gate_scripts.py",
                        "last_reviewed": "2026-05-15",
                    },
                ],
                "growth_governance_tracks": [
                    {
                        "track_id": "track-b-observability-continuity",
                        "owner_scope": "D-Monitoring operators and runbook maintainers own the operator-ready continuity slice.",
                        "canonical_docs": [
                            "docs/03-operations/monitoring.md",
                            "docs/03-operations/runbook.md",
                        ],
                        "truth_objects": [
                            "docs/04-releases/_truth/continuity-observability-contract.json"
                        ],
                        "success_kpis": [
                            "operator can record CLI-first continuity acceptance for store, sync, restore, and recover"
                        ],
                        "dod": [
                            "canonical operator entrypoints are documented",
                            "continuity failure modes and recovery links are frozen"
                        ],
                        "evidence_commands": [
                            "bos pulse --follow",
                            "bos daemon status"
                        ],
                        "proof_artifacts": [
                            "tests/unit/test_public_docs_quality.py"
                        ],
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_growth_lane_truths(truth_dir: Path) -> None:
    truth_dir.mkdir(parents=True, exist_ok=True)
    (truth_dir / "continuity-observability-contract.json").write_text(
        json.dumps(
            {
                "artifact": "continuity-observability-contract",
                "version": 1,
                "steps": ["store", "sync"],
                "observability": {
                    "primary_cli_stream": "bos pulse --follow",
                    "required_evidence_fields": ["step", "status", "proof", "timestamp"],
                },
                "acceptance": {
                    "store": {"status": "pass", "proof": "ok"},
                    "sync": {"status": "pass", "proof": "ok"},
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (truth_dir / "ecosystem-readiness-policy.json").write_text(
        json.dumps(
            {
                "artifact": "ecosystem-readiness-policy",
                "version": 1,
                "scope": ["plugin", "mcp"],
                "readiness_levels": {"r3-production": {"intent": "prod"}},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (truth_dir / "federation-productization-profile.json").write_text(
        json.dumps(
            {
                "artifact": "federation-productization-profile",
                "version": 1,
                "default_tier": "single-node",
                "tiers": {"single-node": {}, "trusted-cluster": {}},
                "promotion_path": ["single-node", "trusted-cluster"],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (truth_dir / "plugin-lifecycle-productization.json").write_text(
        json.dumps(
            {
                "artifact": "plugin-lifecycle-productization",
                "version": 1,
                "lifecycle_phases": [
                    {"phase": "discover", "governance_hooks": ["plugin inventory registration"]},
                    {"phase": "verify", "governance_hooks": ["governance scorecard strict pass"]},
                ],
                "risk_levels": {"low": "ok", "high": "ok"},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (truth_dir / "role-federation-plugin-mapping.json").write_text(
        json.dumps(
            {
                "artifact": "role-federation-plugin-mapping",
                "version": 1,
                "role_mappings": {
                    "operator": {
                        "role_package_ref": "roles.operator",
                        "federation_productization": {
                            "preferred_tiers": ["single-node"],
                            "conditional_tiers": ["trusted-cluster"],
                        },
                        "plugin_productization": {
                            "lifecycle_sequence": ["discover", "verify"],
                            "max_risk_level": "high",
                            "required_hooks": [
                                "plugin inventory registration",
                                "governance scorecard strict pass",
                            ],
                        },
                    }
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (truth_dir / "role-ecosystem-packaging.json").write_text(
        json.dumps(
            {
                "artifact": "role-ecosystem-packaging",
                "version": 1,
                "roles": {"operator": {}},
                "ecosystem_surfaces": {
                    "plugin": {
                        "maturity": "emerging",
                        "rollout_policy": "core fallback remains available",
                        "command_surfaces": ["ext", "plugin"],
                    },
                    "mcp": {
                        "maturity": "emerging",
                        "rollout_policy": "bounded bridge only",
                        "command_surfaces": ["mcp", "call"],
                    },
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_ecosystem_surface_manifest(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "artifact": "ecosystem-surface-manifest",
                "version": 1,
                "runtime_core_default_path": "CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers",
                "required_fields": [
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
                ],
                "surfaces": {
                    "plugin": {
                        "journey_id": "plugin-min-supported-journey",
                        "primary_actor": "builder",
                        "entrypoint": "docs/README.md",
                        "starter_sample_ref": "config/plugins/examples/",
                        "starter_mode": "directory_sample",
                        "starter_steps": ["discover", "install", "verify", "activate"],
                        "smoke_commands": ["bos ext validate", "bos ext activate"],
                        "success_condition": "starter works",
                        "fallback_target": "core",
                        "rollback_ref": "docs/03-operations/ecosystem-rollback-runbook.md",
                        "readiness_ref": "docs/03-operations/ecosystem-governance-readiness.md",
                        "proof_bundle_ref": "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json",
                        "proof_artifacts": ["analysis/plugin.log"],
                        "boundary_note": "ecosystem growth surface",
                        "choose_when": "Choose plugin for the fastest local extension packaging path.",
                        "starter_outcome": "A validated local extension directory is ready for activation.",
                        "next_actions": [
                            "Copy the plugin starter into your workspace.",
                            "Edit the starter metadata and implementation.",
                            "Run validation before activation.",
                        ],
                        "risk_note": "Do not present plugin packaging as runtime core.",
                    },
                    "mcp": {
                        "journey_id": "mcp-min-supported-journey",
                        "primary_actor": "builder",
                        "entrypoint": "docs/api.md",
                        "starter_sample_ref": "demos/examples/ecosystem/mcp_minimal/",
                        "starter_mode": "directory_sample",
                        "starter_steps": ["start", "health-check", "list-resources", "invoke-bounded-request"],
                        "smoke_commands": ["curl /health", "resources/list", "prompts/get"],
                        "success_condition": "bounded bridge works",
                        "fallback_target": "core",
                        "rollback_ref": "docs/03-operations/ecosystem-rollback-runbook.md",
                        "readiness_ref": "docs/03-operations/ecosystem-governance-readiness.md",
                        "proof_bundle_ref": "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json",
                        "proof_artifacts": ["analysis/mcp.log"],
                        "boundary_note": "bounded bridge",
                        "choose_when": "Choose mcp for a bounded external tool bridge.",
                        "starter_outcome": "A healthy MCP endpoint responds for the starter route.",
                        "next_actions": [
                            "Start the bounded MCP starter service.",
                            "Run the health check before listing resources.",
                            "Verify the prompt or resource flow before wider rollout.",
                        ],
                        "risk_note": "Keep the CLI or API fallback reachable; MCP is not the only path.",
                    },
                    "federation": {
                        "journey_id": "federation-min-supported-journey",
                        "primary_actor": "operator",
                        "entrypoint": "docs/federation.md",
                        "starter_sample_ref": "demos/examples/ecosystem/federation_single_node/",
                        "starter_mode": "directory_sample",
                        "starter_steps": ["single-node-baseline", "promotion-review"],
                        "smoke_commands": ["bos health", "bos pulse --follow --metrics --slo"],
                        "success_condition": "single-node starter works",
                        "fallback_target": "single-node",
                        "rollback_ref": "docs/03-operations/ecosystem-rollback-runbook.md",
                        "readiness_ref": "docs/03-operations/ecosystem-governance-readiness.md",
                        "proof_bundle_ref": "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json",
                        "proof_artifacts": ["analysis/federation.log"],
                        "boundary_note": "single-node-first",
                        "choose_when": "Choose federation when promotion and rollback governance matter more than local speed.",
                        "starter_outcome": "A single-node baseline is ready for promotion review with evidence.",
                        "next_actions": [
                            "Start from the single-node baseline.",
                            "Review promotion and rollback evidence before tier rollout.",
                            "Check health and governance state before escalating trust.",
                        ],
                        "risk_note": "Do not bypass promotion controls or describe federation as runtime core.",
                    },
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_ecosystem_supported_journeys(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "artifact": "ecosystem-supported-journeys",
                "version": 1,
                "runtime_core_default_path": "CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers",
                "surface_manifest_ref": "docs/04-releases/_truth/ecosystem-surface-manifest.json",
                "starter_kit_baseline_ref": "docs/04-releases/_truth/ecosystem-starter-kit-baseline.json",
                "journeys": [
                    {
                        "surface": "plugin",
                        "journey_id": "plugin-min-supported-journey",
                        "primary_actor": "builder",
                        "entrypoint": "docs/README.md",
                        "starter_sample_ref": "config/plugins/examples/",
                        "proof_bundle_ref": "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json",
                        "steps": ["discover", "install", "verify", "activate"],
                        "smoke_commands": ["bos ext validate", "bos ext activate"],
                        "success_condition": "starter works",
                        "fallback_target": "core",
                        "proof_artifacts": ["analysis/plugin.log"],
                    },
                    {
                        "surface": "mcp",
                        "journey_id": "mcp-min-supported-journey",
                        "primary_actor": "builder",
                        "entrypoint": "docs/api.md",
                        "starter_sample_ref": "demos/examples/ecosystem/mcp_minimal/",
                        "proof_bundle_ref": "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json",
                        "steps": ["start", "health-check", "list-resources", "invoke-bounded-request"],
                        "smoke_commands": ["curl /health", "resources/list", "prompts/get"],
                        "success_condition": "bounded bridge works",
                        "fallback_target": "core",
                        "proof_artifacts": ["analysis/mcp.log"],
                    },
                    {
                        "surface": "federation",
                        "journey_id": "federation-min-supported-journey",
                        "primary_actor": "operator",
                        "entrypoint": "docs/federation.md",
                        "starter_sample_ref": "demos/examples/ecosystem/federation_single_node/",
                        "proof_bundle_ref": "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json",
                        "steps": ["single-node-baseline", "promotion-review"],
                        "smoke_commands": ["bos health", "bos pulse --follow --metrics --slo"],
                        "success_condition": "single-node starter works",
                        "fallback_target": "single-node",
                        "proof_artifacts": ["analysis/federation.log"],
                    },
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_ecosystem_adoption_gate(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "artifact": "ecosystem-adoption-gate",
                "version": 1,
                "surface_manifest_ref": "docs/04-releases/_truth/ecosystem-surface-manifest.json",
                "rollout_classes": {
                    "recommended-default-trial": {"intent": "recommended"},
                    "limited-trial": {"intent": "limited"},
                    "experimental-only": {"intent": "experimental"},
                },
                "surfaces": {
                    "plugin": {
                        "adoption_class": "recommended-default-trial",
                        "journey_id": "plugin-min-supported-journey",
                        "scorecard": {"builder": 5, "operator": 4, "governance": 4},
                        "promotion_criteria": ["starter/sample route available"],
                        "required_truth_refs": [
                            "docs/04-releases/_truth/ecosystem-surface-manifest.json",
                            "docs/04-releases/_truth/ecosystem-starter-kit-baseline.json",
                        ],
                    },
                    "mcp": {
                        "adoption_class": "limited-trial",
                        "journey_id": "mcp-min-supported-journey",
                        "scorecard": {"builder": 4, "operator": 3, "governance": 4},
                        "promotion_criteria": ["bounded starter route available"],
                        "required_truth_refs": [
                            "docs/04-releases/_truth/ecosystem-surface-manifest.json",
                            "docs/04-releases/_truth/ecosystem-starter-kit-baseline.json",
                        ],
                    },
                    "federation": {
                        "adoption_class": "experimental-only",
                        "journey_id": "federation-min-supported-journey",
                        "scorecard": {"builder": 2, "operator": 4, "governance": 5},
                        "promotion_criteria": ["single-node starter and governance approval path exist"],
                        "required_truth_refs": [
                            "docs/04-releases/_truth/ecosystem-surface-manifest.json",
                            "docs/04-releases/_truth/ecosystem-starter-kit-baseline.json",
                        ],
                    },
                },
                "release_readiness_checklist": ["runtime_core_default_path unchanged"],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_ecosystem_starter_kit_baseline(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "artifact": "ecosystem-starter-kit-baseline",
                "version": 1,
                "surface_manifest_ref": "docs/04-releases/_truth/ecosystem-surface-manifest.json",
                "required_fields": [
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
                ],
                "starter_modes": {
                    "directory_sample": "Directory starter",
                    "entrypoint_as_starter": "Doc starter",
                },
                "surfaces": {
                    "plugin": {
                        "journey_id": "plugin-min-supported-journey",
                        "primary_actor": "builder",
                        "entrypoint": "docs/README.md",
                        "starter_sample_ref": "config/plugins/examples/",
                        "starter_mode": "directory_sample",
                        "starter_steps": ["discover", "install", "verify", "activate"],
                        "smoke_commands": ["bos ext validate", "bos ext activate"],
                        "rollback_ref": "docs/03-operations/ecosystem-rollback-runbook.md",
                        "readiness_ref": "docs/03-operations/ecosystem-governance-readiness.md",
                        "proof_bundle_ref": "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json",
                        "proof_artifacts": ["analysis/plugin.log"],
                        "boundary_note": "ecosystem growth surface",
                    },
                    "mcp": {
                        "journey_id": "mcp-min-supported-journey",
                        "primary_actor": "builder",
                        "entrypoint": "docs/api.md",
                        "starter_sample_ref": "demos/examples/ecosystem/mcp_minimal/",
                        "starter_mode": "directory_sample",
                        "starter_steps": ["start", "health-check", "list-resources", "invoke-bounded-request"],
                        "smoke_commands": ["curl /health", "resources/list", "prompts/get"],
                        "rollback_ref": "docs/03-operations/ecosystem-rollback-runbook.md",
                        "readiness_ref": "docs/03-operations/ecosystem-governance-readiness.md",
                        "proof_bundle_ref": "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json",
                        "proof_artifacts": ["analysis/mcp.log"],
                        "boundary_note": "bounded bridge",
                    },
                    "federation": {
                        "journey_id": "federation-min-supported-journey",
                        "primary_actor": "operator",
                        "entrypoint": "docs/federation.md",
                        "starter_sample_ref": "demos/examples/ecosystem/federation_single_node/",
                        "starter_mode": "directory_sample",
                        "starter_steps": ["single-node-baseline", "promotion-review"],
                        "smoke_commands": ["bos health", "bos pulse --follow --metrics --slo"],
                        "rollback_ref": "docs/03-operations/ecosystem-rollback-runbook.md",
                        "readiness_ref": "docs/03-operations/ecosystem-governance-readiness.md",
                        "proof_bundle_ref": "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json",
                        "proof_artifacts": ["analysis/federation.log"],
                        "boundary_note": "single-node-first",
                    },
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_ecosystem_scenario_proof_bundle(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "artifact": "ecosystem-scenario-proof-bundle",
                "version": 1,
                "purpose": "Proof bundle for ecosystem scenarios",
                "surfaces": {
                    "plugin": {
                        "journey_id": "plugin-min-supported-journey",
                        "success_evidence": {
                            "description": "ok",
                            "success_condition": "ok",
                            "smoke_commands": ["bos ext validate"],
                            "proof_artifacts": ["analysis/plugin.log"],
                        },
                        "fail_close_evidence": {
                            "contract_ref": "docs/contract.json",
                            "triggers": ["validation failure"],
                            "rollback_target": "core",
                        },
                        "rollback_evidence": {
                            "runbook_ref": "docs/runbook.md",
                            "runbook_section": "## Plugin",
                            "verification_commands": ["bos ext deactivate"],
                            "fallback_target": "core",
                        },
                    },
                    "mcp": {
                        "journey_id": "mcp-min-supported-journey",
                        "success_evidence": {
                            "description": "ok",
                            "success_condition": "ok",
                            "smoke_commands": ["curl /health"],
                            "proof_artifacts": ["analysis/mcp.log"],
                        },
                        "fail_close_evidence": {
                            "contract_ref": "docs/contract.json",
                            "triggers": ["health check failure"],
                            "rollback_target": "core",
                        },
                        "rollback_evidence": {
                            "runbook_ref": "docs/runbook.md",
                            "runbook_section": "## MCP",
                            "verification_commands": ["bos mcp stop"],
                            "fallback_target": "core",
                        },
                    },
                    "federation": {
                        "journey_id": "federation-min-supported-journey",
                        "success_evidence": {
                            "description": "ok",
                            "success_condition": "ok",
                            "smoke_commands": ["bos health"],
                            "proof_artifacts": ["analysis/federation.log"],
                        },
                        "fail_close_evidence": {
                            "contract_ref": "docs/contract.json",
                            "triggers": ["slo burn"],
                            "rollback_target": "single-node",
                        },
                        "rollback_evidence": {
                            "runbook_ref": "docs/runbook.md",
                            "runbook_section": "## Federation",
                            "verification_commands": ["bos pulse --follow --metrics --slo"],
                            "fallback_target": "single-node",
                        },
                    },
                },
                "operator_acceptance_view": {
                    "description": "Readiness checklist",
                    "required_checks": ["smoke green"],
                    "ssot_refs": ["docs/04-releases/_truth/ecosystem-surface-manifest.json"],
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_ecosystem_operator_readiness(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "artifact": "ecosystem-operator-readiness",
                "version": 1,
                "surface_manifest_ref": "docs/04-releases/_truth/ecosystem-surface-manifest.json",
                "required_fields": [
                    "surface",
                    "journey_id",
                    "readiness_level",
                    "owner",
                    "on_call",
                    "default_path",
                    "fallback_path",
                    "fail_close_mode",
                    "proof_artifacts",
                    "rollback_rehearsed",
                    "operator_runbook",
                    "governance_approval_record",
                ],
                "production_critical_requires": [
                    "readiness_level = r3-production",
                    "rollback_rehearsed = true",
                    "operator_runbook present",
                    "governance_approval_record present",
                    "proof_artifacts present",
                ],
                "surfaces": {
                    "plugin": {
                        "journey_id": "plugin-min-supported-journey",
                        "readiness_level": "r1-pilot",
                        "owner": "D-Gateway",
                        "on_call": "gateway-oncall",
                        "default_path": "bos ext discover -> activate",
                        "fallback_path": "bos task <task>",
                        "fail_close_mode": "conditional",
                        "proof_artifacts": ["docs/04-releases/_truth/plugin-lifecycle-productization.json"],
                        "rollback_rehearsed": True,
                        "operator_runbook": "docs/03-operations/ecosystem-rollback-runbook.md#plugin-rollback-path",
                        "governance_approval_record": "Approval: plugin r1-pilot",
                    },
                    "mcp": {
                        "journey_id": "mcp-min-supported-journey",
                        "readiness_level": "r1-pilot",
                        "owner": "D-Gateway",
                        "on_call": "gateway-oncall",
                        "default_path": "bos mcp start -> curl /health",
                        "fallback_path": "bos call <uri>",
                        "fail_close_mode": "conditional",
                        "proof_artifacts": ["analysis/wave5_evidence/S14_mcp_synapse_hello.log"],
                        "rollback_rehearsed": True,
                        "operator_runbook": "docs/03-operations/ecosystem-rollback-runbook.md#mcp-rollback-path",
                        "governance_approval_record": "Approval: mcp r1-pilot",
                    },
                    "federation": {
                        "journey_id": "federation-min-supported-journey",
                        "readiness_level": "r0-experimental",
                        "owner": "D-Execution",
                        "on_call": "execution-oncall",
                        "default_path": "single-node -> bos health",
                        "fallback_path": "demote to single-node",
                        "fail_close_mode": "conditional",
                        "proof_artifacts": ["analysis/wave5_evidence/S11_federation_multinode.log"],
                        "rollback_rehearsed": True,
                        "operator_runbook": "docs/03-operations/ecosystem-rollback-runbook.md#federation-rollback-path",
                        "governance_approval_record": "Approval: federation r0-experimental",
                    },
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_ecosystem_decision_rubric(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "artifact": "ecosystem-decision-rubric",
                "version": 1,
                "runtime_core_default_path": "CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers",
                "use_cases": {
                    "local_extension": {
                        "recommended_target": "plugin",
                        "rationale": "Use plugin for local package-style extension flows with explicit lifecycle control.",
                        "why_not": [
                            "mcp is a bridge, not the fastest local packaging path",
                            "federation is about topology rollout, not local extension packaging",
                        ],
                        "rollout_posture": "Start with a bounded pilot and keep fallback to the core task/call route.",
                        "next_suggested_command": "bos ecosystem show plugin",
                    },
                    "external_bridge": {
                        "recommended_target": "mcp",
                        "rationale": "Use mcp for a bounded external tool or prompt bridge.",
                        "why_not": [
                            "plugin assumes local package lifecycle rather than external bridge semantics",
                            "federation is about topology trust expansion, not request bridging",
                        ],
                        "rollout_posture": "Keep CLI or API fallback reachable while the bridge is piloted.",
                        "next_suggested_command": "bos ecosystem show mcp",
                    },
                    "topology_rollout": {
                        "recommended_target": "federation",
                        "rationale": "Use federation when the decision is about operator-controlled topology promotion.",
                        "why_not": [
                            "plugin does not solve multi-tier rollout governance",
                            "mcp is a bridge surface, not a topology promotion surface",
                        ],
                        "rollout_posture": "Start from single-node and promote only with approval and rollback evidence.",
                        "next_suggested_command": "bos ecosystem show federation",
                    },
                    "stay_core": {
                        "recommended_target": "runtime_core",
                        "rationale": "Stay on the runtime core path when the workflow does not need packaging, bridge, or topology-specific semantics.",
                        "why_not": [
                            "plugin adds lifecycle packaging you do not need",
                            "mcp and federation add bounded surfaces you do not need for a core workflow",
                        ],
                        "rollout_posture": "Use the default runtime path as the primary route.",
                        "next_suggested_command": "bos task <task>",
                    },
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _write_valid_ecosystem_truth_bundle(truth_dir: Path) -> None:
    truth_dir.mkdir(parents=True, exist_ok=True)
    _write_valid_ecosystem_surface_manifest(truth_dir / "ecosystem-surface-manifest.json")
    _write_valid_ecosystem_supported_journeys(truth_dir / "ecosystem-supported-journeys.json")
    _write_valid_ecosystem_adoption_gate(truth_dir / "ecosystem-adoption-gate.json")
    _write_valid_ecosystem_starter_kit_baseline(truth_dir / "ecosystem-starter-kit-baseline.json")
    _write_valid_ecosystem_scenario_proof_bundle(truth_dir / "ecosystem-scenario-proof-bundle.json")
    _write_valid_ecosystem_operator_readiness(truth_dir / "ecosystem-operator-readiness.json")
    _write_valid_ecosystem_decision_rubric(truth_dir / "ecosystem-decision-rubric.json")


def test_enforce_wave_b_gate_hard_mode_fails_on_missing_metric() -> None:
    module = _load_enforce_module()
    metrics = {"ci_pass_rate_7d": None, "false_positive_rate_14d": 0.02}
    thresholds = {"ci_pass_rate_7d_gte": 0.99, "false_positive_rate_14d_lte": 0.10}

    result = module.evaluate_gate(metrics=metrics, thresholds=thresholds, mode="hard")

    assert result["status"] == "fail"
    assert result["exit_code"] == 5
    assert any(v["metric"] == "ci_pass_rate_7d" for v in result["violations"])


def test_enforce_wave_b_gate_soft_mode_warns_without_blocking() -> None:
    module = _load_enforce_module()
    metrics = {"ci_pass_rate_7d": 0.91, "false_positive_rate_14d": 0.08}
    thresholds = {"ci_pass_rate_7d_gte": 0.99, "false_positive_rate_14d_lte": 0.10}

    result = module.evaluate_gate(metrics=metrics, thresholds=thresholds, mode="soft")

    assert result["status"] == "warn"
    assert result["exit_code"] == 2


def test_check_ssot_conflicts_detects_normative_mismatch(tmp_path: Path) -> None:
    module = _load_conflict_module()
    ssot = tmp_path / "ARCHITECTURE.md"
    surface = tmp_path / "PRODUCT_ARCHITECTURE.md"
    ssot.write_text("Decision: canonical-router-v2\n", encoding="utf-8")
    surface.write_text("Decision: legacy-router-v1\n", encoding="utf-8")

    result = module.scan_conflicts(
        ssot_files=[ssot],
        surface_files=[surface],
        allowlist=set(),
        strict=True,
    )

    assert result["status"] == "fail"
    assert result["exit_code"] == 1
    assert result["conflict_count"] == 1
    assert result["conflicts"][0]["severity"] == "hard"


def test_check_ssot_conflicts_allowlist_downgrades_to_warn(tmp_path: Path) -> None:
    module = _load_conflict_module()
    ssot = tmp_path / "ARCHITECTURE.md"
    surface = tmp_path / "FEATURES_OVERVIEW.md"
    ssot.write_text("Decision: mesh-owner-gateway\n", encoding="utf-8")
    surface.write_text("Decision: mesh-owner-execution\n", encoding="utf-8")

    raw = module.scan_conflicts(
        ssot_files=[ssot],
        surface_files=[surface],
        allowlist=set(),
        strict=True,
    )
    conflict_id = raw["conflicts"][0]["id"]

    result = module.scan_conflicts(
        ssot_files=[ssot],
        surface_files=[surface],
        allowlist={conflict_id},
        strict=True,
    )

    assert result["status"] == "warn"
    assert result["exit_code"] == 2
    assert result["conflicts"][0]["allowlisted"] is True


def test_check_ssot_conflicts_json_output_is_machine_readable(tmp_path: Path) -> None:
    module = _load_conflict_module()
    ssot = tmp_path / "ARCHITECTURE.md"
    surface = tmp_path / "README.md"
    ssot.write_text("Decision: contract-map-v1\n", encoding="utf-8")
    surface.write_text("Decision: contract-map-v1\n", encoding="utf-8")

    payload = module.scan_conflicts(
        ssot_files=[ssot],
        surface_files=[surface],
        allowlist=set(),
        strict=True,
    )

    text = json.dumps(payload, ensure_ascii=False)
    assert "\"conflict_count\": 0" in text
    assert payload["status"] == "pass"
    assert payload["exit_code"] == 0


def test_check_ssot_conflicts_strict_fails_without_comparable_decisions(tmp_path: Path) -> None:
    module = _load_conflict_module()
    ssot = tmp_path / "ARCHITECTURE.md"
    surface = tmp_path / "README.md"
    ssot.write_text("# no decision marker\n", encoding="utf-8")
    surface.write_text("# no decision marker\n", encoding="utf-8")

    payload = module.scan_conflicts(
        ssot_files=[ssot],
        surface_files=[surface],
        allowlist=set(),
        strict=True,
    )

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 4
    assert payload["conflict_count"] == 0


def test_check_ssot_conflicts_parses_frontmatter_decisions(tmp_path: Path) -> None:
    module = _load_conflict_module()
    ssot = tmp_path / "ARCHITECTURE.md"
    surface = tmp_path / "PRODUCT_ARCHITECTURE.md"
    ssot.write_text("---\nType: Document\nDecision: arch-layer-model-v1\n---\n", encoding="utf-8")
    surface.write_text("---\nType: Document\nDecision: legacy-model-v0\n---\n", encoding="utf-8")

    payload = module.scan_conflicts(
        ssot_files=[ssot],
        surface_files=[surface],
        allowlist=set(),
        strict=True,
    )

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 1
    assert payload["conflict_count"] == 1


def test_check_ssot_conflicts_strict_requires_explicit_ssot_and_surfaces() -> None:
    module = _load_conflict_module()
    exit_code = module.main(["--strict", "--format", "text"])
    assert exit_code == 4


def test_validate_capability_baseline_fails_when_commands_missing(tmp_path: Path) -> None:
    module = _load_baseline_module()
    baseline = tmp_path / "baseline.json"
    baseline.write_text(
        json.dumps(
            {
                "command_contract": {"top_level_commands": ["status", "health"]},
                "capability_records": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = module.validate_baseline(baseline_path=baseline, strict=True)

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 1
    assert payload["missing_commands"]


def test_validate_capability_baseline_passes_for_current_cli_contract(tmp_path: Path) -> None:
    module = _load_baseline_module()
    baseline = tmp_path / "baseline.json"
    commands = sorted(module.collect_cli_commands())
    baseline.write_text(
        json.dumps(
            {
                "command_contract": {"top_level_commands": commands},
                "capability_records": [
                    {
                        "surface": "core-cli",
                        "maturity": "core",
                        "owner_domain": "D-Execution",
                        "truth_source": "bin/bos_cli/command_registry.py",
                        "evidence": "tests/unit/bin/test_main_command_contract.py",
                        "last_reviewed": "2026-05-15",
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = module.validate_baseline(baseline_path=baseline, strict=True)

    assert payload["status"] == "pass"
    assert payload["exit_code"] == 0


def test_validate_release_fragments_fails_when_directory_has_no_json_files(tmp_path: Path) -> None:
    module = _load_fragment_module()
    fragments_dir = tmp_path / "_fragments"
    fragments_dir.mkdir()

    payload = module.validate_release_fragments(fragments_dir=fragments_dir, strict=True)

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 4
    assert payload["fragment_count"] == 0


def test_validate_release_fragments_fails_on_missing_required_fields(tmp_path: Path) -> None:
    module = _load_fragment_module()
    fragments_dir = tmp_path / "_fragments"
    fragments_dir.mkdir()
    (fragments_dir / "feature-a.json").write_text(
        json.dumps(
            {
                "fragment_id": "feature-a",
                "category": "feature",
                "summary": "Adds feature A",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = module.validate_release_fragments(fragments_dir=fragments_dir, strict=True)

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 3
    assert payload["invalid_fragments"]
    assert "change_type" in payload["invalid_fragments"][0]["reason"]


def test_validate_release_fragments_passes_for_valid_json_fragments(tmp_path: Path) -> None:
    module = _load_fragment_module()
    fragments_dir = tmp_path / "_fragments"
    fragments_dir.mkdir()
    (fragments_dir / "feature-a.json").write_text(
        json.dumps(
            {
                "fragment_id": "feature-a",
                "category": "feature",
                "change_type": "added",
                "summary": "Adds feature A",
                "evidence": "tests/unit/test_feature_a.py",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = module.validate_release_fragments(fragments_dir=fragments_dir, strict=True)

    assert payload["status"] == "pass"
    assert payload["exit_code"] == 0
    assert payload["fragment_count"] == 1


def test_validate_maturity_registry_fails_on_disallowed_maturity(tmp_path: Path) -> None:
    module = _load_maturity_module()
    registry = tmp_path / "registry.json"
    registry.write_text(
        json.dumps(
            {
                "version": 1,
                "entries": [
                    {
                        "surface": "governance-release-fragments",
                        "maturity": "beta",
                        "owner_domain": "D-Governance",
                        "truth_source": "docs/04-releases/_fragments/feature-a.json",
                        "evidence": "tests/unit/scripts/test_governance_gate_scripts.py",
                        "last_reviewed": "2026-05-15",
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = module.validate_maturity_registry(registry_path=registry, strict=True)

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 3
    assert payload["invalid_entries"]
    assert "invalid maturity" in payload["invalid_entries"][0]["reason"]


def test_validate_maturity_registry_fails_when_entry_missing_required_fields(tmp_path: Path) -> None:
    module = _load_maturity_module()
    registry = tmp_path / "registry.json"
    registry.write_text(
        json.dumps(
            {
                "version": 1,
                "entries": [
                    {
                        "surface": "governance-release-fragments",
                        "maturity": "core",
                        "owner_domain": "D-Governance",
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = module.validate_maturity_registry(registry_path=registry, strict=True)

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 3
    assert payload["invalid_entries"]
    assert "truth_source" in payload["invalid_entries"][0]["reason"]


def test_validate_maturity_registry_passes_for_valid_registry(tmp_path: Path) -> None:
    module = _load_maturity_module()
    registry = tmp_path / "registry.json"
    registry.write_text(
        json.dumps(
            {
                "version": 1,
                "entries": [
                    {
                        "surface": "governance-release-fragments",
                        "maturity": "core",
                        "owner_domain": "D-Governance",
                        "truth_source": "docs/04-releases/_fragments/feature-a.json",
                        "evidence": "tests/unit/scripts/test_governance_gate_scripts.py",
                        "last_reviewed": "2026-05-15",
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = module.validate_maturity_registry(registry_path=registry, strict=True)

    assert payload["status"] == "pass"
    assert payload["exit_code"] == 0
    assert payload["entry_count"] == 1


def test_validate_change_slice_baseline_fails_when_changed_files_exceed_budget(tmp_path: Path) -> None:
    module = _load_change_slice_module()
    baseline = tmp_path / "change-slice-baseline.json"
    _write_valid_change_slice_baseline(baseline)

    payload = module.validate_change_slice_baseline(
        baseline_path=baseline,
        strict=True,
        changed_files=[
            "bin/bos_cli/main.py",
            "bin/bos_cli/daemon_cmd.py",
            "nucleus/Z-Microkernel/organs/uri_router.py",
            "organs/D_Execution/organs/engine/event_bus.py",
            "scripts/governance/validate_capability_baseline.py",
            "workflows/planner_state.py",
            "docs/README.md",
            "docs/04-releases/README.md",
            "tests/unit/test_public_docs_quality.py",
            "tests/unit/scripts/test_governance_gate_scripts.py",
            "config/roles/operator.yaml",
            "config/plugins/examples/sample.yaml",
            "data/tmp/state.json",
            "frontend/src/App.tsx",
            "ui/dashboard.ts",
            "monitoring/alerts.yml",
            "deployment/docker-compose.override.yml",
            "README.md",
            "CHANGELOG.md",
            "FEATURES_OVERVIEW.md",
            "PRODUCT_ARCHITECTURE.md",
        ],
    )

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 1
    assert payload["counts"]["changed_files"] == 21
    assert payload["violations"]


def test_validate_change_slice_baseline_passes_within_budget(tmp_path: Path) -> None:
    module = _load_change_slice_module()
    baseline = tmp_path / "change-slice-baseline.json"
    _write_valid_change_slice_baseline(baseline)

    payload = module.validate_change_slice_baseline(
        baseline_path=baseline,
        strict=True,
        changed_files=[
            "docs/README.md",
            "docs/04-releases/README.md",
            "bin/bos_cli/main.py",
            "scripts/governance/validate_capability_baseline.py",
            "tests/unit/test_public_docs_quality.py",
        ],
    )

    assert payload["status"] == "pass"
    assert payload["exit_code"] == 0
    assert payload["counts"]["changed_files"] == 5
    assert payload["violations"] == []


def test_validate_change_slice_baseline_main_json_output_is_machine_readable(
    tmp_path: Path,
    capsys,
) -> None:
    module = _load_change_slice_module()
    baseline = tmp_path / "change-slice-baseline.json"
    files_json = tmp_path / "changed-files.json"
    _write_valid_change_slice_baseline(baseline)
    files_json.write_text(
        json.dumps(["docs/README.md", "bin/bos_cli/main.py"], ensure_ascii=False),
        encoding="utf-8",
    )

    exit_code = module.main(
        [
            "--baseline",
            str(baseline),
            "--changed-files-json",
            str(files_json),
            "--strict",
            "--format",
            "json",
        ]
    )

    payload = json.loads(capsys.readouterr().out)
    assert exit_code == 0
    assert payload["status"] == "pass"
    assert payload["counts"]["changed_files"] == 2


def test_validate_growth_consistency_baseline_fails_on_duplicate_surfaces(tmp_path: Path) -> None:
    module = _load_growth_baseline_module()
    baseline = tmp_path / "growth-consistency-baseline.json"
    baseline.write_text(
        json.dumps(
            {
                "version": 1,
                "records": [
                    {
                        "surface": "dup-surface",
                        "maturity": "mature",
                        "owner_domain": "D-Execution",
                        "truth_source": "docs/01-users/03-guides/cli-guide.md",
                        "evidence": "tests/unit/scripts/test_governance_gate_scripts.py",
                        "last_reviewed": "2026-05-15",
                    },
                    {
                        "surface": "dup-surface",
                        "maturity": "mature",
                        "owner_domain": "D-Execution",
                        "truth_source": "docs/01-users/03-guides/cli-guide.md",
                        "evidence": "tests/unit/scripts/test_governance_gate_scripts.py",
                        "last_reviewed": "2026-05-15",
                    },
                ],
                "growth_governance_tracks": [
                    {
                        "track_id": "track-b-observability-continuity",
                        "owner_scope": "D-Monitoring operators own the continuity slice.",
                        "canonical_docs": [
                            "docs/03-operations/monitoring.md",
                            "docs/03-operations/runbook.md",
                        ],
                        "truth_objects": [
                            "docs/04-releases/_truth/continuity-observability-contract.json"
                        ],
                        "success_kpis": [
                            "operator can record CLI-first continuity acceptance"
                        ],
                        "dod": [
                            "canonical operator entrypoints are documented"
                        ],
                        "evidence_commands": [
                            "bos pulse --follow"
                        ],
                        "proof_artifacts": [
                            "tests/unit/test_public_docs_quality.py"
                        ],
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = module.validate_growth_consistency_baseline(
        baseline_path=baseline,
        strict=True,
        check_paths=True,
    )

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 3
    assert payload["invalid_records"]
    assert "duplicate surface" in payload["invalid_records"][0]["reason"]


def test_validate_growth_consistency_baseline_requires_growth_governance_tracks(
    tmp_path: Path,
) -> None:
    module = _load_growth_baseline_module()
    baseline = tmp_path / "growth-consistency-baseline.json"
    baseline.write_text(
        json.dumps(
            {
                "version": 1,
                "records": [
                    {
                        "surface": "continuity-observability-cli",
                        "maturity": "mature",
                        "owner_domain": "D-Execution",
                        "truth_source": "docs/01-users/03-guides/cli-guide.md",
                        "evidence": "tests/unit/test_public_docs_quality.py",
                        "last_reviewed": "2026-05-15",
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = module.validate_growth_consistency_baseline(
        baseline_path=baseline,
        strict=True,
        check_paths=False,
    )

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 4
    assert payload["structural_issues"]
    assert "growth_governance_tracks" in payload["structural_issues"][0]["reason"]


def test_validate_growth_consistency_baseline_passes_for_valid_baseline(tmp_path: Path) -> None:
    module = _load_growth_baseline_module()
    baseline = tmp_path / "growth-consistency-baseline.json"
    _write_valid_growth_baseline(baseline)

    payload = module.validate_growth_consistency_baseline(
        baseline_path=baseline,
        strict=True,
        check_paths=False,
    )

    assert payload["status"] == "pass"
    assert payload["exit_code"] == 0
    assert payload["record_count"] == 2


def test_validate_growth_lane_truths_fails_on_unknown_lifecycle_phase(tmp_path: Path) -> None:
    module = _load_growth_lane_truths_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_growth_lane_truths(truth_dir)
    mapping_path = truth_dir / "role-federation-plugin-mapping.json"
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    mapping["role_mappings"]["operator"]["plugin_productization"]["lifecycle_sequence"] = [
        "discover",
        "missing-phase",
    ]
    mapping_path.write_text(json.dumps(mapping, ensure_ascii=False), encoding="utf-8")

    payload = module.validate_growth_lane_truths(truth_dir=truth_dir, strict=True)

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 3
    assert payload["violations"]
    assert "unknown lifecycle phase" in payload["violations"][0]["reason"]


def test_validate_growth_lane_truths_passes_for_valid_truth_artifacts(tmp_path: Path) -> None:
    module = _load_growth_lane_truths_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_growth_lane_truths(truth_dir)

    payload = module.validate_growth_lane_truths(truth_dir=truth_dir, strict=True)

    assert payload["status"] == "pass"
    assert payload["exit_code"] == 0
    assert payload["missing_artifacts"] == []
    assert payload["structural_issues"] == []
    assert payload["violations"] == []


def test_validate_growth_lane_truths_fails_on_extension_machine_key_drift(tmp_path: Path) -> None:
    module = _load_growth_lane_truths_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_growth_lane_truths(truth_dir)

    readiness_policy = truth_dir / "ecosystem-readiness-policy.json"
    readiness_payload = json.loads(readiness_policy.read_text(encoding="utf-8"))
    readiness_payload["scope"] = ["extension", "mcp"]
    readiness_policy.write_text(json.dumps(readiness_payload, ensure_ascii=False), encoding="utf-8")

    payload = module.validate_growth_lane_truths(truth_dir=truth_dir, strict=True)

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 3
    assert any("unknown ecosystem surfaces" in issue["reason"] for issue in payload["violations"])


def test_validate_ecosystem_truths_fails_on_missing_adoption_gate(tmp_path: Path) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)
    (truth_dir / "ecosystem-adoption-gate.json").unlink()

    payload = module.validate_ecosystem_truths(
        truth_dir=truth_dir,
        strict=True,
        check_paths=True,
    )

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 4
    assert "ecosystem-adoption-gate.json" in payload["missing_artifacts"]


def test_validate_ecosystem_truths_fails_on_missing_starter_kit(tmp_path: Path) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)
    (truth_dir / "ecosystem-starter-kit-baseline.json").unlink()

    payload = module.validate_ecosystem_truths(
        truth_dir=truth_dir,
        strict=True,
        check_paths=True,
    )

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 4
    assert "ecosystem-starter-kit-baseline.json" in payload["missing_artifacts"]


def test_validate_ecosystem_truths_fails_on_missing_surface_manifest(tmp_path: Path) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)
    (truth_dir / "ecosystem-surface-manifest.json").unlink()

    payload = module.validate_ecosystem_truths(
        truth_dir=truth_dir,
        strict=True,
        check_paths=True,
    )

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 4
    assert "ecosystem-surface-manifest.json" in payload["missing_artifacts"]


def test_validate_ecosystem_truths_fails_on_missing_decision_rubric(tmp_path: Path) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)
    (truth_dir / "ecosystem-decision-rubric.json").unlink()

    payload = module.validate_ecosystem_truths(
        truth_dir=truth_dir,
        strict=True,
        check_paths=False,
    )

    assert payload["status"] == "fail"
    assert "ecosystem-decision-rubric.json" in payload["missing_artifacts"]


def test_validate_ecosystem_truths_fails_on_invalid_adoption_gate_structure(tmp_path: Path) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)
    (truth_dir / "ecosystem-adoption-gate.json").write_text(
        json.dumps({"artifact": "ecosystem-adoption-gate", "version": 1}, ensure_ascii=False),
        encoding="utf-8",
    )

    payload = module.validate_ecosystem_truths(
        truth_dir=truth_dir,
        strict=True,
        check_paths=False,
    )

    assert payload["status"] == "fail"
    assert payload["violations"]
    assert any("surfaces" in issue["reason"] for issue in payload["violations"])


def test_validate_ecosystem_truths_fails_on_surface_manifest_journey_mismatch(
    tmp_path: Path,
) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)
    manifest_path = truth_dir / "ecosystem-surface-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["surfaces"]["plugin"]["journey_id"] = "plugin-mismatch"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

    payload = module.validate_ecosystem_truths(
        truth_dir=truth_dir,
        strict=True,
        check_paths=True,
    )

    assert payload["status"] == "fail"
    assert any(
        "surface-manifest vs supported-journeys" in issue["reason"]
        for issue in payload["violations"]
    )


def test_validate_ecosystem_truths_enforces_starter_kit_required_fields(tmp_path: Path) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)
    (truth_dir / "ecosystem-starter-kit-baseline.json").write_text(
        json.dumps(
            {
                "artifact": "ecosystem-starter-kit-baseline",
                "version": 1,
                "required_fields": ["journey_id", "primary_actor"],
                "surfaces": {
                    "plugin": {
                        "journey_id": "plugin-min-supported-journey",
                        "primary_actor": "builder",
                    }
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = module.validate_ecosystem_truths(
        truth_dir=truth_dir,
        strict=True,
        check_paths=False,
    )

    assert payload["status"] == "fail"
    assert payload["violations"] or payload["structural_issues"]


def test_validate_ecosystem_truths_enforces_surface_manifest_guidance_fields(
    tmp_path: Path,
) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)
    manifest_path = truth_dir / "ecosystem-surface-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    del manifest["surfaces"]["plugin"]["choose_when"]
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

    payload = module.validate_ecosystem_truths(
        truth_dir=truth_dir,
        strict=True,
        check_paths=False,
    )

    assert payload["status"] == "fail"
    assert any("missing keys: choose_when" in issue["reason"] for issue in payload["violations"])


def test_validate_ecosystem_truths_enforces_exactly_three_next_actions(
    tmp_path: Path,
) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)
    manifest_path = truth_dir / "ecosystem-surface-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["surfaces"]["plugin"]["next_actions"] = ["only one step"]
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

    payload = module.validate_ecosystem_truths(
        truth_dir=truth_dir,
        strict=True,
        check_paths=False,
    )

    assert payload["status"] == "fail"
    assert any(
        "next_actions must contain exactly 3 entries" in issue["reason"]
        for issue in payload["violations"]
    )


def test_validate_ecosystem_truths_rejects_unknown_recommended_target(tmp_path: Path) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)
    rubric_path = truth_dir / "ecosystem-decision-rubric.json"
    rubric = json.loads(rubric_path.read_text(encoding="utf-8"))
    rubric["use_cases"]["local_extension"]["recommended_target"] = "committee"
    rubric_path.write_text(json.dumps(rubric, ensure_ascii=False), encoding="utf-8")

    payload = module.validate_ecosystem_truths(
        truth_dir=truth_dir,
        strict=True,
        check_paths=False,
    )

    assert payload["status"] == "fail"
    assert any("invalid recommended_target" in issue["reason"] for issue in payload["violations"])


def test_validate_ecosystem_truths_enforces_scenario_proof_surface_entries(tmp_path: Path) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)
    (truth_dir / "ecosystem-scenario-proof-bundle.json").write_text(
        json.dumps(
            {
                "artifact": "ecosystem-scenario-proof-bundle",
                "version": 1,
                "surfaces": {},
                "operator_acceptance_view": {"description": "empty", "required_checks": [], "ssot_refs": []},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = module.validate_ecosystem_truths(
        truth_dir=truth_dir,
        strict=True,
        check_paths=False,
    )

    assert payload["status"] == "fail"
    assert any("surfaces" in issue.get("reason", "") for issue in payload.get("violations", []))


def test_validate_ecosystem_truths_passes_for_valid_artifacts(tmp_path: Path) -> None:
    module = _load_ecosystem_module()
    truth_dir = tmp_path / "_truth"
    _write_valid_ecosystem_truth_bundle(truth_dir)

    payload = module.validate_ecosystem_truths(truth_dir=truth_dir, strict=True)

    assert payload["status"] == "pass"
    assert payload["exit_code"] == 0
    assert payload["missing_artifacts"] == []
    assert payload["structural_issues"] == []


def test_product_governance_scorecard_fails_on_ecosystem_truth_semantic_violation(
    tmp_path: Path,
) -> None:
    module = _load_scorecard_module()
    baseline = tmp_path / "baseline.json"
    registry = tmp_path / "registry.json"
    fragments_dir = tmp_path / "_fragments"
    change_slice = tmp_path / "change-slice-baseline.json"
    growth_baseline = tmp_path / "growth-consistency-baseline.json"
    growth_lane_truths_dir = tmp_path / "_truth"
    ecosystem_adoption_gate = tmp_path / "ecosystem-adoption-gate.json"
    ecosystem_starter_kit = tmp_path / "ecosystem-starter-kit-baseline.json"
    ecosystem_proof_bundle = tmp_path / "ecosystem-scenario-proof-bundle.json"
    ecosystem_operator_readiness = tmp_path / "ecosystem-operator-readiness.json"
    fragments_dir.mkdir()

    _write_valid_baseline(baseline)
    _write_valid_registry(registry)
    _write_valid_fragment(fragments_dir / "feature-a.json")
    _write_valid_change_slice_baseline(change_slice)
    _write_valid_growth_baseline(growth_baseline)
    _write_valid_growth_lane_truths(growth_lane_truths_dir)
    _write_valid_ecosystem_truth_bundle(tmp_path)

    starter_payload = json.loads(ecosystem_starter_kit.read_text(encoding="utf-8"))
    starter_payload["surfaces"]["mcp"]["starter_mode"] = "broken-mode"
    ecosystem_starter_kit.write_text(
        json.dumps(starter_payload, ensure_ascii=False),
        encoding="utf-8",
    )

    payload = module.build_scorecard(
        baseline_path=baseline,
        registry_path=registry,
        fragments_dir=fragments_dir,
        change_slice_baseline_path=change_slice,
        growth_consistency_baseline_path=growth_baseline,
        growth_lane_truths_dir=growth_lane_truths_dir,
        ecosystem_adoption_gate_path=ecosystem_adoption_gate,
        ecosystem_starter_kit_baseline_path=ecosystem_starter_kit,
        ecosystem_scenario_proof_bundle_path=ecosystem_proof_bundle,
        ecosystem_operator_readiness_path=ecosystem_operator_readiness,
        changed_files=[],
        strict=True,
    )

    assert payload["status"] == "fail"
    assert "ecosystem_truths" in payload["failing_checks"]


def test_product_governance_scorecard_fails_when_any_gate_fails(tmp_path: Path) -> None:
    module = _load_scorecard_module()
    baseline = tmp_path / "baseline.json"
    registry = tmp_path / "registry.json"
    fragments_dir = tmp_path / "_fragments"
    change_slice = tmp_path / "change-slice-baseline.json"
    growth_baseline = tmp_path / "growth-consistency-baseline.json"
    growth_lane_truths_dir = tmp_path / "_truth"
    ecosystem_adoption_gate = tmp_path / "ecosystem-adoption-gate.json"
    ecosystem_starter_kit = tmp_path / "ecosystem-starter-kit-baseline.json"
    ecosystem_proof_bundle = tmp_path / "ecosystem-scenario-proof-bundle.json"
    ecosystem_operator_readiness = tmp_path / "ecosystem-operator-readiness.json"
    fragments_dir.mkdir()

    _write_valid_baseline(baseline)
    _write_valid_registry(registry)
    _write_valid_change_slice_baseline(change_slice)
    _write_valid_growth_baseline(growth_baseline)
    _write_valid_growth_lane_truths(growth_lane_truths_dir)
    _write_valid_ecosystem_truth_bundle(tmp_path)

    payload = module.build_scorecard(
        baseline_path=baseline,
        registry_path=registry,
        fragments_dir=fragments_dir,
        change_slice_baseline_path=change_slice,
        growth_consistency_baseline_path=growth_baseline,
        growth_lane_truths_dir=growth_lane_truths_dir,
        ecosystem_adoption_gate_path=ecosystem_adoption_gate,
        ecosystem_starter_kit_baseline_path=ecosystem_starter_kit,
        ecosystem_scenario_proof_bundle_path=ecosystem_proof_bundle,
        ecosystem_operator_readiness_path=ecosystem_operator_readiness,
        changed_files=[],
        strict=True,
    )

    assert payload["status"] == "fail"
    assert payload["exit_code"] == 1
    assert payload["failing_checks"] == ["release_fragments"]
    assert payload["checks"]["release_fragments"]["status"] == "fail"
    assert payload["checks"]["release_fragments"]["exit_code"] == 4


def test_product_governance_scorecard_passes_when_all_gates_pass(tmp_path: Path) -> None:
    module = _load_scorecard_module()
    baseline = tmp_path / "baseline.json"
    registry = tmp_path / "registry.json"
    fragments_dir = tmp_path / "_fragments"
    change_slice = tmp_path / "change-slice-baseline.json"
    growth_baseline = tmp_path / "growth-consistency-baseline.json"
    growth_lane_truths_dir = tmp_path / "_truth"
    ecosystem_adoption_gate = tmp_path / "ecosystem-adoption-gate.json"
    ecosystem_starter_kit = tmp_path / "ecosystem-starter-kit-baseline.json"
    ecosystem_proof_bundle = tmp_path / "ecosystem-scenario-proof-bundle.json"
    ecosystem_operator_readiness = tmp_path / "ecosystem-operator-readiness.json"
    fragments_dir.mkdir()

    _write_valid_baseline(baseline)
    _write_valid_registry(registry)
    _write_valid_fragment(fragments_dir / "feature-a.json")
    _write_valid_change_slice_baseline(change_slice)
    _write_valid_growth_baseline(growth_baseline)
    _write_valid_growth_lane_truths(growth_lane_truths_dir)
    _write_valid_ecosystem_truth_bundle(tmp_path)

    payload = module.build_scorecard(
        baseline_path=baseline,
        registry_path=registry,
        fragments_dir=fragments_dir,
        change_slice_baseline_path=change_slice,
        growth_consistency_baseline_path=growth_baseline,
        growth_lane_truths_dir=growth_lane_truths_dir,
        ecosystem_adoption_gate_path=ecosystem_adoption_gate,
        ecosystem_starter_kit_baseline_path=ecosystem_starter_kit,
        ecosystem_scenario_proof_bundle_path=ecosystem_proof_bundle,
        ecosystem_operator_readiness_path=ecosystem_operator_readiness,
        changed_files=[],
        strict=True,
    )

    assert payload["status"] == "pass"
    assert payload["exit_code"] == 0
    assert payload["failing_checks"] == []
    assert payload["passing_checks"] == [
        "capability_baseline",
        "change_slice_baseline",
        "ecosystem_truths",
        "growth_consistency_baseline",
        "growth_lane_truths",
        "maturity_registry",
        "release_fragments",
    ]


def test_product_governance_scorecard_main_json_output_is_machine_readable(
    tmp_path: Path,
    capsys,
) -> None:
    module = _load_scorecard_module()
    baseline = tmp_path / "baseline.json"
    registry = tmp_path / "registry.json"
    fragments_dir = tmp_path / "_fragments"
    change_slice = tmp_path / "change-slice-baseline.json"
    growth_baseline = tmp_path / "growth-consistency-baseline.json"
    growth_lane_truths_dir = tmp_path / "_truth"
    ecosystem_adoption_gate = tmp_path / "ecosystem-adoption-gate.json"
    ecosystem_starter_kit = tmp_path / "ecosystem-starter-kit-baseline.json"
    ecosystem_proof_bundle = tmp_path / "ecosystem-scenario-proof-bundle.json"
    ecosystem_operator_readiness = tmp_path / "ecosystem-operator-readiness.json"
    changed_files = tmp_path / "changed-files.json"
    fragments_dir.mkdir()

    _write_valid_baseline(baseline)
    registry.write_text(json.dumps({"version": 1, "entries": []}, ensure_ascii=False), encoding="utf-8")
    _write_valid_fragment(fragments_dir / "feature-a.json")
    _write_valid_change_slice_baseline(change_slice)
    _write_valid_growth_baseline(growth_baseline)
    _write_valid_growth_lane_truths(growth_lane_truths_dir)
    _write_valid_ecosystem_truth_bundle(tmp_path)
    changed_files.write_text(json.dumps(["docs/README.md"], ensure_ascii=False), encoding="utf-8")

    exit_code = module.main(
        [
            "--baseline",
            str(baseline),
            "--registry",
            str(registry),
            "--fragments-dir",
            str(fragments_dir),
            "--change-slice-baseline",
            str(change_slice),
            "--growth-consistency-baseline",
            str(growth_baseline),
            "--growth-lane-truths-dir",
            str(growth_lane_truths_dir),
            "--ecosystem-adoption-gate",
            str(ecosystem_adoption_gate),
            "--ecosystem-starter-kit-baseline",
            str(ecosystem_starter_kit),
            "--ecosystem-scenario-proof-bundle",
            str(ecosystem_proof_bundle),
            "--ecosystem-operator-readiness",
            str(ecosystem_operator_readiness),
            "--changed-files-json",
            str(changed_files),
            "--strict",
            "--format",
            "json",
        ]
    )

    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert exit_code == 1
    assert payload["status"] == "fail"
    assert payload["failing_checks"] == ["maturity_registry"]
    assert payload["checks"]["maturity_registry"]["status"] == "fail"
