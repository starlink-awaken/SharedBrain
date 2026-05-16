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
                        "surface": "ecosystem-extension-lifecycle",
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
                "scope": ["extension", "mcp"],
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
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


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


def test_product_governance_scorecard_fails_when_any_gate_fails(tmp_path: Path) -> None:
    module = _load_scorecard_module()
    baseline = tmp_path / "baseline.json"
    registry = tmp_path / "registry.json"
    fragments_dir = tmp_path / "_fragments"
    change_slice = tmp_path / "change-slice-baseline.json"
    growth_baseline = tmp_path / "growth-consistency-baseline.json"
    growth_lane_truths_dir = tmp_path / "_truth"
    fragments_dir.mkdir()

    _write_valid_baseline(baseline)
    _write_valid_registry(registry)
    _write_valid_change_slice_baseline(change_slice)
    _write_valid_growth_baseline(growth_baseline)
    _write_valid_growth_lane_truths(growth_lane_truths_dir)

    payload = module.build_scorecard(
        baseline_path=baseline,
        registry_path=registry,
        fragments_dir=fragments_dir,
        change_slice_baseline_path=change_slice,
        growth_consistency_baseline_path=growth_baseline,
        growth_lane_truths_dir=growth_lane_truths_dir,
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
    fragments_dir.mkdir()

    _write_valid_baseline(baseline)
    _write_valid_registry(registry)
    _write_valid_fragment(fragments_dir / "feature-a.json")
    _write_valid_change_slice_baseline(change_slice)
    _write_valid_growth_baseline(growth_baseline)
    _write_valid_growth_lane_truths(growth_lane_truths_dir)

    payload = module.build_scorecard(
        baseline_path=baseline,
        registry_path=registry,
        fragments_dir=fragments_dir,
        change_slice_baseline_path=change_slice,
        growth_consistency_baseline_path=growth_baseline,
        growth_lane_truths_dir=growth_lane_truths_dir,
        changed_files=[],
        strict=True,
    )

    assert payload["status"] == "pass"
    assert payload["exit_code"] == 0
    assert payload["failing_checks"] == []
    assert payload["passing_checks"] == [
        "capability_baseline",
        "change_slice_baseline",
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
    changed_files = tmp_path / "changed-files.json"
    fragments_dir.mkdir()

    _write_valid_baseline(baseline)
    registry.write_text(json.dumps({"version": 1, "entries": []}, ensure_ascii=False), encoding="utf-8")
    _write_valid_fragment(fragments_dir / "feature-a.json")
    _write_valid_change_slice_baseline(change_slice)
    _write_valid_growth_baseline(growth_baseline)
    _write_valid_growth_lane_truths(growth_lane_truths_dir)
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
