# ---
# domain: D-Governance
# layer: script
# status: active
# ---
from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

EXPECTED_ARTIFACTS = {
    "ecosystem-surface-manifest": "ecosystem-surface-manifest.json",
    "ecosystem-supported-journeys": "ecosystem-supported-journeys.json",
    "ecosystem-adoption-gate": "ecosystem-adoption-gate.json",
    "ecosystem-starter-kit-baseline": "ecosystem-starter-kit-baseline.json",
    "ecosystem-scenario-proof-bundle": "ecosystem-scenario-proof-bundle.json",
    "ecosystem-operator-readiness": "ecosystem-operator-readiness.json",
    "ecosystem-decision-rubric": "ecosystem-decision-rubric.json",
}

VALID_ADOPTION_CLASSES = {
    "recommended-default-trial",
    "limited-trial",
    "experimental-only",
}
VALID_RECOMMENDED_TARGETS = {"plugin", "mcp", "federation", "runtime_core"}
EXPECTED_USE_CASES = {"local_extension", "external_bridge", "topology_rollout", "stay_core"}

EXPECTED_SURFACES = {"plugin", "mcp", "federation"}
SURFACE_MANIFEST_REF = "docs/04-releases/_truth/ecosystem-surface-manifest.json"
SCENARIO_PROOF_BUNDLE_REF = "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json"
STARTER_KIT_BASELINE_REF = "docs/04-releases/_truth/ecosystem-starter-kit-baseline.json"
OPERATOR_READINESS_REF = "docs/04-releases/_truth/ecosystem-operator-readiness.json"

STARTER_KIT_REQUIRED_FIELDS = {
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

VALID_STARTER_MODES = {"directory_sample", "entrypoint_as_starter"}

SURFACE_MANIFEST_REQUIRED_FIELDS = {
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

ADOPTION_GATE_REQUIRED_SURFACE_KEYS = {
    "adoption_class",
    "journey_id",
    "scorecard",
    "promotion_criteria",
    "required_truth_refs",
}

PROOF_BUNDLE_REQUIRED_EVIDENCE = {
    "success_evidence",
    "fail_close_evidence",
    "rollback_evidence",
}

FAIL_CLOSE_REQUIRED_KEYS = {"contract_ref", "triggers", "rollback_target"}
SUCCESS_EVIDENCE_REQUIRED_KEYS = {"smoke_commands", "proof_artifacts"}
ROLLBACK_EVIDENCE_REQUIRED_KEYS = {"runbook_ref", "verification_commands", "fallback_target"}
DECISION_RUBRIC_REQUIRED_TOP_KEYS = {
    "artifact",
    "version",
    "runtime_core_default_path",
    "use_cases",
}
DECISION_RUBRIC_REQUIRED_USE_CASE_KEYS = {
    "recommended_target",
    "rationale",
    "why_not",
    "rollout_posture",
    "next_suggested_command",
}


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _load_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"artifact file not found: {path}") from None
    except json.JSONDecodeError as exc:
        raise ValueError(f"artifact is not valid JSON: {path} ({exc})") from exc
    if not isinstance(payload, dict):
        raise ValueError(f"artifact root must be JSON object: {path}")
    return payload


def _status_for(
    strict: bool,
    missing: list[str],
    structural: list[dict[str, Any]],
    violations: list[dict[str, Any]],
) -> tuple[str, int]:
    if missing or structural:
        return ("fail", 4) if strict else ("warn", 2)
    if violations:
        return ("fail", 3) if strict else ("warn", 2)
    return ("pass", 0)


SUPPORTED_JOURNEY_REQUIRED_FIELDS = {
    "surface",
    "journey_id",
    "primary_actor",
    "entrypoint",
    "starter_sample_ref",
    "proof_bundle_ref",
    "steps",
    "smoke_commands",
    "success_condition",
    "fallback_target",
    "proof_artifacts",
}

SURFACE_MANIFEST_REQUIRED_TOP_KEYS = {
    "artifact",
    "version",
    "runtime_core_default_path",
    "required_fields",
    "surfaces",
}
SUPPORTED_JOURNEYS_REQUIRED_TOP_KEYS = {
    "artifact",
    "version",
    "runtime_core_default_path",
    "surface_manifest_ref",
    "starter_kit_baseline_ref",
    "journeys",
}


def _validate_surface_manifest(payload: dict[str, Any]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    artifact_name = "ecosystem-surface-manifest"
    filename = EXPECTED_ARTIFACTS[artifact_name]

    if payload.get("artifact") != artifact_name:
        issues.append({"artifact": filename, "reason": f"artifact field must be '{artifact_name}'"})

    version = payload.get("version")
    if not isinstance(version, int):
        issues.append({"artifact": filename, "reason": "version must be an integer"})

    for key in SURFACE_MANIFEST_REQUIRED_TOP_KEYS:
        if key not in payload:
            issues.append({"artifact": filename, "reason": f"missing required top-level key: {key}"})

    required_fields = payload.get("required_fields")
    if not isinstance(required_fields, list) or not required_fields:
        issues.append({"artifact": filename, "reason": "required_fields must be a non-empty list"})
    elif set(required_fields) != SURFACE_MANIFEST_REQUIRED_FIELDS:
        issues.append({"artifact": filename, "reason": "required_fields must match the canonical surface manifest field set"})

    surfaces = payload.get("surfaces")
    if not isinstance(surfaces, dict) or not surfaces:
        issues.append({"artifact": filename, "reason": "surfaces must be a non-empty object"})
        return issues

    found_surfaces: set[str] = set()
    for surface_key, surface_data in surfaces.items():
        if not isinstance(surface_key, str) or not surface_key.strip():
            issues.append({"artifact": filename, "reason": "surface key must be a non-empty string"})
            continue
        if surface_key not in EXPECTED_SURFACES:
            issues.append({"artifact": filename, "reason": f"unknown surface: {surface_key}"})
            continue
        found_surfaces.add(surface_key)

        if not isinstance(surface_data, dict):
            issues.append({"artifact": filename, "surface": surface_key, "reason": "surface value must be an object"})
            continue

        missing_keys = sorted(SURFACE_MANIFEST_REQUIRED_FIELDS - set(surface_data.keys()))
        if missing_keys:
            issues.append({"artifact": filename, "surface": surface_key, "reason": f"missing keys: {', '.join(missing_keys)}"})
            continue

        starter_mode = str(surface_data.get("starter_mode", "")).strip()
        if starter_mode not in VALID_STARTER_MODES:
            issues.append({"artifact": filename, "surface": surface_key, "reason": f"invalid starter_mode: {starter_mode}"})

        proof_bundle_ref = str(surface_data.get("proof_bundle_ref", "")).strip()
        if proof_bundle_ref != SCENARIO_PROOF_BUNDLE_REF:
            issues.append({"artifact": filename, "surface": surface_key, "reason": "proof_bundle_ref must point to ecosystem-scenario-proof-bundle.json"})

        readiness_ref = str(surface_data.get("readiness_ref", "")).strip()
        if readiness_ref != "docs/03-operations/ecosystem-governance-readiness.md":
            issues.append({"artifact": filename, "surface": surface_key, "reason": "readiness_ref must point to docs/03-operations/ecosystem-governance-readiness.md"})

        rollback_ref = str(surface_data.get("rollback_ref", "")).strip()
        if rollback_ref != "docs/03-operations/ecosystem-rollback-runbook.md":
            issues.append({"artifact": filename, "surface": surface_key, "reason": "rollback_ref must point to docs/03-operations/ecosystem-rollback-runbook.md"})

        for list_key in ("starter_steps", "smoke_commands", "proof_artifacts"):
            value = surface_data.get(list_key)
            if not isinstance(value, list) or not value:
                issues.append({"artifact": filename, "surface": surface_key, "reason": f"{list_key} must be a non-empty list"})
            elif not all(isinstance(item, str) and item.strip() for item in value):
                issues.append({"artifact": filename, "surface": surface_key, "reason": f"{list_key} entries must be non-empty strings"})

        next_actions = surface_data.get("next_actions")
        if not isinstance(next_actions, list) or len(next_actions) != 3:
            issues.append(
                {
                    "artifact": filename,
                    "surface": surface_key,
                    "reason": "next_actions must contain exactly 3 entries",
                }
            )
        elif not all(isinstance(item, str) and item.strip() for item in next_actions):
            issues.append(
                {
                    "artifact": filename,
                    "surface": surface_key,
                    "reason": "next_actions entries must be non-empty strings",
                }
            )

        for str_key in (
            "journey_id",
            "primary_actor",
            "entrypoint",
            "starter_sample_ref",
            "success_condition",
            "fallback_target",
            "boundary_note",
            "choose_when",
            "starter_outcome",
            "risk_note",
        ):
            value = surface_data.get(str_key)
            if not isinstance(value, str) or not value.strip():
                issues.append({"artifact": filename, "surface": surface_key, "reason": f"{str_key} must be a non-empty string"})

    missing_surfaces = sorted(EXPECTED_SURFACES - found_surfaces)
    for surface_key in missing_surfaces:
        issues.append({"artifact": filename, "reason": f"missing surface: {surface_key}"})

    return issues


def _validate_supported_journeys(payload: dict[str, Any]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    artifact_name = "ecosystem-supported-journeys"
    filename = EXPECTED_ARTIFACTS[artifact_name]

    if payload.get("artifact") != artifact_name:
        issues.append({"artifact": filename, "reason": f"artifact field must be '{artifact_name}'"})

    version = payload.get("version")
    if not isinstance(version, int):
        issues.append({"artifact": filename, "reason": "version must be an integer"})

    for key in SUPPORTED_JOURNEYS_REQUIRED_TOP_KEYS:
        if key not in payload:
            issues.append({"artifact": filename, "reason": f"missing required top-level key: {key}"})

    surface_manifest_ref = payload.get("surface_manifest_ref", "")
    if not isinstance(surface_manifest_ref, str) or not surface_manifest_ref.strip():
        issues.append({"artifact": filename, "reason": "surface_manifest_ref must be a non-empty string"})
    elif surface_manifest_ref != SURFACE_MANIFEST_REF:
        issues.append({"artifact": filename, "reason": "surface_manifest_ref must point to ecosystem-surface-manifest.json"})

    starter_kit_baseline_ref = payload.get("starter_kit_baseline_ref", "")
    if not isinstance(starter_kit_baseline_ref, str) or not starter_kit_baseline_ref.strip():
        issues.append({"artifact": filename, "reason": "starter_kit_baseline_ref must be a non-empty string"})
    elif starter_kit_baseline_ref != STARTER_KIT_BASELINE_REF:
        issues.append({"artifact": filename, "reason": "starter_kit_baseline_ref must point to ecosystem-starter-kit-baseline.json"})

    journeys = payload.get("journeys")
    if not isinstance(journeys, list) or not journeys:
        issues.append({"artifact": filename, "reason": "journeys must be a non-empty list"})
        return issues

    found_surfaces: set[str] = set()
    for journey in journeys:
        if not isinstance(journey, dict):
            issues.append({"artifact": filename, "reason": "each journey entry must be an object"})
            continue

        surface = str(journey.get("surface", "")).strip()
        if not surface:
            issues.append({"artifact": filename, "reason": "journey surface must be a non-empty string"})
            continue
        if surface not in EXPECTED_SURFACES:
            issues.append({"artifact": filename, "reason": f"unknown journey surface: {surface}"})
            continue
        found_surfaces.add(surface)

        missing_keys = sorted(SUPPORTED_JOURNEY_REQUIRED_FIELDS - set(journey.keys()))
        if missing_keys:
            issues.append({"artifact": filename, "surface": surface, "reason": f"missing keys: {', '.join(missing_keys)}"})
            continue

        journey_id = str(journey.get("journey_id", "")).strip()
        if not journey_id:
            issues.append({"artifact": filename, "surface": surface, "reason": "journey_id must not be empty"})

        primary_actor = str(journey.get("primary_actor", "")).strip()
        if not primary_actor:
            issues.append({"artifact": filename, "surface": surface, "reason": "primary_actor must not be empty"})

        proof_bundle_ref = str(journey.get("proof_bundle_ref", "")).strip()
        if proof_bundle_ref != SCENARIO_PROOF_BUNDLE_REF:
            issues.append({"artifact": filename, "surface": surface, "reason": "proof_bundle_ref must point to ecosystem-scenario-proof-bundle.json"})

        for list_key in ("steps", "smoke_commands", "proof_artifacts"):
            value = journey.get(list_key)
            if not isinstance(value, list) or not value:
                issues.append({"artifact": filename, "surface": surface, "reason": f"{list_key} must be a non-empty list"})
            elif not all(isinstance(item, str) and item.strip() for item in value):
                issues.append({"artifact": filename, "surface": surface, "reason": f"{list_key} entries must be non-empty strings"})

        for str_key in ("entrypoint", "starter_sample_ref", "success_condition", "fallback_target"):
            value = journey.get(str_key)
            if not isinstance(value, str) or not value.strip():
                issues.append({"artifact": filename, "surface": surface, "reason": f"{str_key} must be a non-empty string"})

    missing_surfaces = sorted(EXPECTED_SURFACES - found_surfaces)
    for s in missing_surfaces:
        issues.append({"artifact": filename, "reason": f"missing surface in journeys: {s}"})

    return issues


def _validate_adoption_gate(payload: dict[str, Any]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    artifact_name = "ecosystem-adoption-gate"
    filename = EXPECTED_ARTIFACTS[artifact_name]

    if payload.get("artifact") != artifact_name:
        issues.append({"artifact": filename, "reason": f"artifact field must be '{artifact_name}'"})

    version = payload.get("version")
    if not isinstance(version, int):
        issues.append({"artifact": filename, "reason": "version must be an integer"})

    surface_manifest_ref = payload.get("surface_manifest_ref")
    if not isinstance(surface_manifest_ref, str) or not surface_manifest_ref.strip():
        issues.append({"artifact": filename, "reason": "surface_manifest_ref must be a non-empty string"})
    elif surface_manifest_ref != SURFACE_MANIFEST_REF:
        issues.append({"artifact": filename, "reason": "surface_manifest_ref must point to ecosystem-surface-manifest.json"})

    rollout_classes = payload.get("rollout_classes")
    if not isinstance(rollout_classes, dict) or not rollout_classes:
        issues.append({"artifact": filename, "reason": "rollout_classes must be a non-empty object"})
    else:
        for cls_name in ("recommended-default-trial", "limited-trial", "experimental-only"):
            if cls_name not in rollout_classes:
                issues.append({"artifact": filename, "reason": f"rollout_classes missing required class: {cls_name}"})

    surfaces = payload.get("surfaces")
    if not isinstance(surfaces, dict) or not surfaces:
        issues.append({"artifact": filename, "reason": "surfaces must be a non-empty object"})
        return issues

    found_surfaces = set()
    for surface_key, surface_data in surfaces.items():
        if not isinstance(surface_key, str) or not surface_key.strip():
            issues.append({"artifact": filename, "reason": "surface key must be a non-empty string"})
            continue
        if surface_key not in EXPECTED_SURFACES:
            issues.append({"artifact": filename, "reason": f"unknown surface: {surface_key}"})
            continue
        found_surfaces.add(surface_key)

        if not isinstance(surface_data, dict):
            issues.append({"artifact": filename, "surface": surface_key, "reason": "surface value must be an object"})
            continue

        missing_keys = sorted(ADOPTION_GATE_REQUIRED_SURFACE_KEYS - set(surface_data.keys()))
        if missing_keys:
            issues.append({"artifact": filename, "surface": surface_key, "reason": f"missing keys: {', '.join(missing_keys)}"})
            continue

        adoption_class = str(surface_data.get("adoption_class", "")).strip()
        if adoption_class not in VALID_ADOPTION_CLASSES:
            issues.append({"artifact": filename, "surface": surface_key, "reason": f"invalid adoption_class: {adoption_class}"})

        journey_id = str(surface_data.get("journey_id", "")).strip()
        if not journey_id:
            issues.append({"artifact": filename, "surface": surface_key, "reason": "journey_id must not be empty"})

        scorecard = surface_data.get("scorecard")
        if not isinstance(scorecard, dict):
            issues.append({"artifact": filename, "surface": surface_key, "reason": "scorecard must be an object"})
        else:
            for role in ("builder", "operator", "governance"):
                val = scorecard.get(role)
                if not isinstance(val, int) or val < 0 or val > 5:
                    issues.append({"artifact": filename, "surface": surface_key, "reason": f"scorecard.{role} must be int 0-5"})

        promotion_criteria = surface_data.get("promotion_criteria")
        if not isinstance(promotion_criteria, list) or not promotion_criteria:
            issues.append({"artifact": filename, "surface": surface_key, "reason": "promotion_criteria must be a non-empty list"})
        elif not all(isinstance(item, str) and item.strip() for item in promotion_criteria):
            issues.append({"artifact": filename, "surface": surface_key, "reason": "promotion_criteria entries must be non-empty strings"})

        required_truth_refs = surface_data.get("required_truth_refs")
        if not isinstance(required_truth_refs, list) or not required_truth_refs:
            issues.append({"artifact": filename, "surface": surface_key, "reason": "required_truth_refs must be a non-empty list"})
        elif not all(isinstance(item, str) and item.strip() for item in required_truth_refs):
            issues.append({"artifact": filename, "surface": surface_key, "reason": "required_truth_refs entries must be non-empty strings"})
        elif SURFACE_MANIFEST_REF not in required_truth_refs:
            issues.append({"artifact": filename, "surface": surface_key, "reason": "required_truth_refs must include ecosystem-surface-manifest.json"})

    missing_surfaces = sorted(EXPECTED_SURFACES - found_surfaces)
    for s in missing_surfaces:
        issues.append({"artifact": filename, "reason": f"missing surface: {s}"})

    release_checklist = payload.get("release_readiness_checklist")
    if not isinstance(release_checklist, list) or not release_checklist:
        issues.append({"artifact": filename, "reason": "release_readiness_checklist must be a non-empty list"})

    return issues


def _validate_starter_kit(payload: dict[str, Any]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    artifact_name = "ecosystem-starter-kit-baseline"
    filename = EXPECTED_ARTIFACTS[artifact_name]

    if payload.get("artifact") != artifact_name:
        issues.append({"artifact": filename, "reason": f"artifact field must be '{artifact_name}'"})

    version = payload.get("version")
    if not isinstance(version, int):
        issues.append({"artifact": filename, "reason": "version must be an integer"})

    surface_manifest_ref = payload.get("surface_manifest_ref")
    if not isinstance(surface_manifest_ref, str) or not surface_manifest_ref.strip():
        issues.append({"artifact": filename, "reason": "surface_manifest_ref must be a non-empty string"})
    elif surface_manifest_ref != SURFACE_MANIFEST_REF:
        issues.append({"artifact": filename, "reason": "surface_manifest_ref must point to ecosystem-surface-manifest.json"})

    required_fields = payload.get("required_fields")
    if not isinstance(required_fields, list) or not required_fields:
        issues.append({"artifact": filename, "reason": "required_fields must be a non-empty list"})
    elif set(required_fields) != STARTER_KIT_REQUIRED_FIELDS:
        issues.append({"artifact": filename, "reason": "required_fields must match the starter-kit canonical field set"})

    starter_modes = payload.get("starter_modes")
    if not isinstance(starter_modes, dict) or not starter_modes:
        issues.append({"artifact": filename, "reason": "starter_modes must be a non-empty object"})
    else:
        for mode_name in starter_modes:
            if mode_name not in VALID_STARTER_MODES:
                issues.append({"artifact": filename, "reason": f"unknown starter_mode: {mode_name}"})

    surfaces = payload.get("surfaces")
    if not isinstance(surfaces, dict) or not surfaces:
        issues.append({"artifact": filename, "reason": "surfaces must be a non-empty object"})
        return issues

    found_surfaces = set()
    for surface_key, surface_data in surfaces.items():
        if not isinstance(surface_key, str) or not surface_key.strip():
            continue
        if surface_key not in EXPECTED_SURFACES:
            issues.append({"artifact": filename, "reason": f"unknown surface: {surface_key}"})
            continue
        found_surfaces.add(surface_key)

        if not isinstance(surface_data, dict):
            issues.append({"artifact": filename, "surface": surface_key, "reason": "surface value must be an object"})
            continue

        missing_keys = sorted(STARTER_KIT_REQUIRED_FIELDS - set(surface_data.keys()))
        if missing_keys:
            issues.append({"artifact": filename, "surface": surface_key, "reason": f"missing keys: {', '.join(missing_keys)}"})
            continue

        journey_id = str(surface_data.get("journey_id", "")).strip()
        if not journey_id:
            issues.append({"artifact": filename, "surface": surface_key, "reason": "journey_id must not be empty"})

        primary_actor = str(surface_data.get("primary_actor", "")).strip()
        if not primary_actor:
            issues.append({"artifact": filename, "surface": surface_key, "reason": "primary_actor must not be empty"})

        starter_mode = str(surface_data.get("starter_mode", "")).strip()
        if starter_mode not in VALID_STARTER_MODES:
            issues.append({"artifact": filename, "surface": surface_key, "reason": f"invalid starter_mode: {starter_mode}"})

        for list_key in ("starter_steps", "smoke_commands", "proof_artifacts"):
            value = surface_data.get(list_key)
            if not isinstance(value, list) or not value:
                issues.append({"artifact": filename, "surface": surface_key, "reason": f"{list_key} must be a non-empty list"})
            elif not all(isinstance(item, str) and item.strip() for item in value):
                issues.append({"artifact": filename, "surface": surface_key, "reason": f"{list_key} entries must be non-empty strings"})

        proof_bundle_ref = str(surface_data.get("proof_bundle_ref", "")).strip()
        if proof_bundle_ref != "docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json":
            issues.append({"artifact": filename, "surface": surface_key, "reason": "proof_bundle_ref must point to ecosystem-scenario-proof-bundle.json"})

    missing_surfaces = sorted(EXPECTED_SURFACES - found_surfaces)
    for s in missing_surfaces:
        issues.append({"artifact": filename, "reason": f"missing surface: {s}"})

    return issues


def _validate_proof_bundle(payload: dict[str, Any]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    artifact_name = "ecosystem-scenario-proof-bundle"
    filename = EXPECTED_ARTIFACTS[artifact_name]

    if payload.get("artifact") != artifact_name:
        issues.append({"artifact": filename, "reason": f"artifact field must be '{artifact_name}'"})

    version = payload.get("version")
    if not isinstance(version, int):
        issues.append({"artifact": filename, "reason": "version must be an integer"})

    surfaces = payload.get("surfaces")
    if not isinstance(surfaces, dict) or not surfaces:
        issues.append({"artifact": filename, "reason": "surfaces must be a non-empty object"})
        return issues

    found_surfaces = set()
    for surface_key, surface_data in surfaces.items():
        if not isinstance(surface_key, str) or not surface_key.strip():
            continue
        if surface_key not in EXPECTED_SURFACES:
            issues.append({"artifact": filename, "reason": f"unknown surface: {surface_key}"})
            continue
        found_surfaces.add(surface_key)

        if not isinstance(surface_data, dict):
            issues.append({"artifact": filename, "surface": surface_key, "reason": "surface value must be an object"})
            continue

        missing_evidence = sorted(PROOF_BUNDLE_REQUIRED_EVIDENCE - set(surface_data.keys()))
        if missing_evidence:
            issues.append({"artifact": filename, "surface": surface_key, "reason": f"missing evidence sections: {', '.join(missing_evidence)}"})
            continue

        journey_id = str(surface_data.get("journey_id", "")).strip()
        if not journey_id:
            issues.append({"artifact": filename, "surface": surface_key, "reason": "journey_id must not be empty"})

        success_evidence = surface_data.get("success_evidence")
        if isinstance(success_evidence, dict):
            for key in SUCCESS_EVIDENCE_REQUIRED_KEYS:
                value = success_evidence.get(key)
                if not isinstance(value, list) or not value:
                    issues.append({"artifact": filename, "surface": surface_key, "reason": f"success_evidence.{key} must be a non-empty list"})

        fail_close = surface_data.get("fail_close_evidence")
        if isinstance(fail_close, dict):
            for key in FAIL_CLOSE_REQUIRED_KEYS:
                value = fail_close.get(key)
                if key == "triggers":
                    if not isinstance(value, list) or not value:
                        issues.append({"artifact": filename, "surface": surface_key, "reason": "fail_close_evidence.triggers must be a non-empty list"})
                elif not isinstance(value, str) or not value.strip():
                    issues.append({"artifact": filename, "surface": surface_key, "reason": f"fail_close_evidence.{key} must be a non-empty string"})

        rollback = surface_data.get("rollback_evidence")
        if isinstance(rollback, dict):
            for key in ROLLBACK_EVIDENCE_REQUIRED_KEYS:
                value = rollback.get(key)
                if key == "verification_commands":
                    if not isinstance(value, list) or not value:
                        issues.append({"artifact": filename, "surface": surface_key, "reason": "rollback_evidence.verification_commands must be a non-empty list"})
                elif not isinstance(value, str) or not value.strip():
                    issues.append({"artifact": filename, "surface": surface_key, "reason": f"rollback_evidence.{key} must be a non-empty string"})

    missing_surfaces = sorted(EXPECTED_SURFACES - found_surfaces)
    for s in missing_surfaces:
        issues.append({"artifact": filename, "reason": f"missing surface: {s}"})

    operator_view = payload.get("operator_acceptance_view")
    if isinstance(operator_view, dict):
        required_checks = operator_view.get("required_checks")
        if not isinstance(required_checks, list) or not required_checks:
            issues.append({"artifact": filename, "reason": "operator_acceptance_view.required_checks must be a non-empty list"})
        ssot_refs = operator_view.get("ssot_refs")
        if not isinstance(ssot_refs, list) or not ssot_refs:
            issues.append({"artifact": filename, "reason": "operator_acceptance_view.ssot_refs must be a non-empty list"})
        elif SURFACE_MANIFEST_REF not in ssot_refs:
            issues.append({"artifact": filename, "reason": "operator_acceptance_view.ssot_refs must include ecosystem-surface-manifest.json"})
    else:
        issues.append({"artifact": filename, "reason": "operator_acceptance_view must be an object"})

    return issues


OPERATOR_READINESS_SURFACE_REQUIRED = {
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
}

VALID_READINESS_LEVELS = {"r0-experimental", "r1-pilot", "r2-production-candidate", "r3-production"}
VALID_FAIL_CLOSE_MODES = {"conditional", "hard-fail-close", "bounded-degrade"}


def _validate_operator_readiness(payload: dict[str, Any]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    artifact_name = "ecosystem-operator-readiness"
    filename = EXPECTED_ARTIFACTS[artifact_name]

    if payload.get("artifact") != artifact_name:
        issues.append({"artifact": filename, "reason": f"artifact field must be '{artifact_name}'"})

    version = payload.get("version")
    if not isinstance(version, int):
        issues.append({"artifact": filename, "reason": "version must be an integer"})

    surface_manifest_ref = payload.get("surface_manifest_ref")
    if not isinstance(surface_manifest_ref, str) or not surface_manifest_ref.strip():
        issues.append({"artifact": filename, "reason": "surface_manifest_ref must be a non-empty string"})
    elif surface_manifest_ref != SURFACE_MANIFEST_REF:
        issues.append({"artifact": filename, "reason": "surface_manifest_ref must point to ecosystem-surface-manifest.json"})

    required_fields = payload.get("required_fields")
    if not isinstance(required_fields, list) or not required_fields:
        issues.append({"artifact": filename, "reason": "required_fields must be a non-empty list"})
    elif not all(isinstance(f, str) and f.strip() for f in required_fields):
        issues.append({"artifact": filename, "reason": "required_fields entries must be non-empty strings"})

    production_critical = payload.get("production_critical_requires")
    if not isinstance(production_critical, list) or not production_critical:
        issues.append({"artifact": filename, "reason": "production_critical_requires must be a non-empty list"})
    elif not all(isinstance(item, str) and item.strip() for item in production_critical):
        issues.append({"artifact": filename, "reason": "production_critical_requires entries must be non-empty strings"})

    surfaces = payload.get("surfaces")
    if not isinstance(surfaces, dict) or not surfaces:
        issues.append({"artifact": filename, "reason": "surfaces must be a non-empty object with per-surface readiness records"})
        return issues

    found_surfaces = set()
    for surface_key, surface_data in surfaces.items():
        if not isinstance(surface_key, str) or not surface_key.strip():
            continue
        if surface_key not in EXPECTED_SURFACES:
            issues.append({"artifact": filename, "reason": f"unknown surface: {surface_key}"})
            continue
        found_surfaces.add(surface_key)

        if not isinstance(surface_data, dict):
            issues.append({"artifact": filename, "surface": surface_key, "reason": "surface value must be an object"})
            continue

        missing_keys = sorted(OPERATOR_READINESS_SURFACE_REQUIRED - set(surface_data.keys()))
        if missing_keys:
            issues.append({"artifact": filename, "surface": surface_key, "reason": f"missing keys: {', '.join(missing_keys)}"})
            continue

        journey_id = str(surface_data.get("journey_id", "")).strip()
        if not journey_id:
            issues.append({"artifact": filename, "surface": surface_key, "reason": "journey_id must not be empty"})

        readiness_level = str(surface_data.get("readiness_level", "")).strip()
        if readiness_level not in VALID_READINESS_LEVELS:
            issues.append({"artifact": filename, "surface": surface_key, "reason": f"invalid readiness_level: {readiness_level}"})

        fail_close_mode = str(surface_data.get("fail_close_mode", "")).strip()
        if fail_close_mode not in VALID_FAIL_CLOSE_MODES:
            issues.append({"artifact": filename, "surface": surface_key, "reason": f"invalid fail_close_mode: {fail_close_mode}"})

        for str_field in ("owner", "on_call", "default_path", "fallback_path", "operator_runbook", "governance_approval_record"):
            value = surface_data.get(str_field)
            if not isinstance(value, str) or not value.strip():
                issues.append({"artifact": filename, "surface": surface_key, "reason": f"{str_field} must be a non-empty string"})

        proof_artifacts = surface_data.get("proof_artifacts")
        if not isinstance(proof_artifacts, list) or not proof_artifacts:
            issues.append({"artifact": filename, "surface": surface_key, "reason": "proof_artifacts must be a non-empty list"})
        elif not all(isinstance(item, str) and item.strip() for item in proof_artifacts):
            issues.append({"artifact": filename, "surface": surface_key, "reason": "proof_artifacts entries must be non-empty strings"})

        rollback_rehearsed = surface_data.get("rollback_rehearsed")
        if not isinstance(rollback_rehearsed, bool):
            issues.append({"artifact": filename, "surface": surface_key, "reason": "rollback_rehearsed must be a boolean"})

    missing_surfaces = sorted(EXPECTED_SURFACES - found_surfaces)
    for s in missing_surfaces:
        issues.append({"artifact": filename, "reason": f"missing surface: {s}"})

    return issues


def _validate_decision_rubric(payload: dict[str, Any]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    artifact_name = "ecosystem-decision-rubric"
    filename = EXPECTED_ARTIFACTS[artifact_name]

    if payload.get("artifact") != artifact_name:
        issues.append({"artifact": filename, "reason": f"artifact field must be '{artifact_name}'"})

    version = payload.get("version")
    if not isinstance(version, int):
        issues.append({"artifact": filename, "reason": "version must be an integer"})

    for key in DECISION_RUBRIC_REQUIRED_TOP_KEYS:
        if key not in payload:
            issues.append({"artifact": filename, "reason": f"missing required top-level key: {key}"})

    runtime_core_default_path = payload.get("runtime_core_default_path")
    if not isinstance(runtime_core_default_path, str) or not runtime_core_default_path.strip():
        issues.append({"artifact": filename, "reason": "runtime_core_default_path must be a non-empty string"})

    use_cases = payload.get("use_cases")
    if not isinstance(use_cases, dict) or not use_cases:
        issues.append({"artifact": filename, "reason": "use_cases must be a non-empty object"})
        return issues

    found_use_cases: set[str] = set()
    for use_case, packet in use_cases.items():
        if not isinstance(use_case, str) or not use_case.strip():
            issues.append({"artifact": filename, "reason": "use_case key must be a non-empty string"})
            continue
        if use_case not in EXPECTED_USE_CASES:
            issues.append({"artifact": filename, "reason": f"unknown use_case: {use_case}"})
            continue
        found_use_cases.add(use_case)

        if not isinstance(packet, dict):
            issues.append({"artifact": filename, "use_case": use_case, "reason": "use_case packet must be an object"})
            continue

        missing_keys = sorted(DECISION_RUBRIC_REQUIRED_USE_CASE_KEYS - set(packet))
        if missing_keys:
            issues.append({"artifact": filename, "use_case": use_case, "reason": f"missing keys: {', '.join(missing_keys)}"})
            continue

        recommended_target = str(packet.get("recommended_target", "")).strip()
        if recommended_target not in VALID_RECOMMENDED_TARGETS:
            issues.append({"artifact": filename, "use_case": use_case, "reason": f"invalid recommended_target: {recommended_target}"})

        for str_key in ("rationale", "rollout_posture", "next_suggested_command"):
            value = packet.get(str_key)
            if not isinstance(value, str) or not value.strip():
                issues.append({"artifact": filename, "use_case": use_case, "reason": f"{str_key} must be a non-empty string"})

        why_not = packet.get("why_not")
        if not isinstance(why_not, list) or not why_not:
            issues.append({"artifact": filename, "use_case": use_case, "reason": "why_not must be a non-empty list"})
        elif not all(isinstance(item, str) and item.strip() for item in why_not):
            issues.append({"artifact": filename, "use_case": use_case, "reason": "why_not entries must be non-empty strings"})

    for use_case in sorted(EXPECTED_USE_CASES - found_use_cases):
        issues.append({"artifact": filename, "reason": f"missing use_case: {use_case}"})

    return issues


def _cross_validate(loaded: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []

    surface_manifest = loaded.get("ecosystem-surface-manifest")
    supported_journeys = loaded.get("ecosystem-supported-journeys")
    adoption_gate = loaded.get("ecosystem-adoption-gate")
    starter_kit = loaded.get("ecosystem-starter-kit-baseline")
    proof_bundle = loaded.get("ecosystem-scenario-proof-bundle")
    operator_readiness = loaded.get("ecosystem-operator-readiness")
    decision_rubric = loaded.get("ecosystem-decision-rubric")

    manifest_surfaces = surface_manifest.get("surfaces", {}) if isinstance(surface_manifest, dict) else {}
    journey_map = {}
    if supported_journeys and isinstance(supported_journeys.get("journeys"), list):
        journey_map = {
            str(item.get("surface", "")).strip(): item
            for item in supported_journeys["journeys"]
            if isinstance(item, dict) and str(item.get("surface", "")).strip()
        }

    for surface_key in EXPECTED_SURFACES:
        manifest_surface = manifest_surfaces.get(surface_key) if isinstance(manifest_surfaces, dict) else None
        journey_surface = journey_map.get(surface_key)
        starter_surface = starter_kit.get("surfaces", {}).get(surface_key) if isinstance(starter_kit, dict) else None
        adoption_surface = adoption_gate.get("surfaces", {}).get(surface_key) if isinstance(adoption_gate, dict) else None
        proof_surface = proof_bundle.get("surfaces", {}).get(surface_key) if isinstance(proof_bundle, dict) else None
        readiness_surface = operator_readiness.get("surfaces", {}).get(surface_key) if isinstance(operator_readiness, dict) else None

        if isinstance(manifest_surface, dict) and isinstance(journey_surface, dict):
            comparisons = (
                ("journey_id", manifest_surface.get("journey_id"), journey_surface.get("journey_id")),
                ("primary_actor", manifest_surface.get("primary_actor"), journey_surface.get("primary_actor")),
                ("entrypoint", manifest_surface.get("entrypoint"), journey_surface.get("entrypoint")),
                ("starter_sample_ref", manifest_surface.get("starter_sample_ref"), journey_surface.get("starter_sample_ref")),
                ("smoke_commands", manifest_surface.get("smoke_commands"), journey_surface.get("smoke_commands")),
                ("proof_bundle_ref", manifest_surface.get("proof_bundle_ref"), journey_surface.get("proof_bundle_ref")),
                ("proof_artifacts", manifest_surface.get("proof_artifacts"), journey_surface.get("proof_artifacts")),
            )
            for field_name, manifest_value, journey_value in comparisons:
                if manifest_value != journey_value:
                    issues.append({
                        "surface": surface_key,
                        "reason": f"{field_name} mismatch for {surface_key}: surface-manifest vs supported-journeys",
                    })
            if manifest_surface.get("starter_steps") != journey_surface.get("steps"):
                issues.append({
                    "surface": surface_key,
                    "reason": f"starter_steps mismatch for {surface_key}: surface-manifest vs supported-journeys.steps",
                })
            if manifest_surface.get("success_condition") != journey_surface.get("success_condition"):
                issues.append({
                    "surface": surface_key,
                    "reason": f"success_condition mismatch for {surface_key}: surface-manifest vs supported-journeys",
                })
            if manifest_surface.get("fallback_target") != journey_surface.get("fallback_target"):
                issues.append({
                    "surface": surface_key,
                    "reason": f"fallback_target mismatch for {surface_key}: surface-manifest vs supported-journeys",
                })

        if isinstance(manifest_surface, dict) and isinstance(starter_surface, dict):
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
                if manifest_surface.get(field_name) != starter_surface.get(field_name):
                    issues.append({
                        "surface": surface_key,
                        "reason": f"{field_name} mismatch for {surface_key}: surface-manifest vs starter-kit",
                    })

        if isinstance(manifest_surface, dict) and isinstance(adoption_surface, dict):
            if adoption_surface.get("journey_id") != manifest_surface.get("journey_id"):
                issues.append({
                    "surface": surface_key,
                    "reason": f"journey_id mismatch for {surface_key}: surface-manifest vs adoption-gate",
                })
            required_truth_refs = adoption_surface.get("required_truth_refs", [])
            if isinstance(required_truth_refs, list) and SURFACE_MANIFEST_REF not in required_truth_refs:
                issues.append({
                    "surface": surface_key,
                    "reason": f"required_truth_refs missing surface manifest for {surface_key}",
                })

        if isinstance(manifest_surface, dict) and isinstance(proof_surface, dict):
            if proof_surface.get("journey_id") != manifest_surface.get("journey_id"):
                issues.append({
                    "surface": surface_key,
                    "reason": f"journey_id mismatch for {surface_key}: surface-manifest vs proof-bundle",
                })

        if isinstance(manifest_surface, dict) and isinstance(readiness_surface, dict):
            if readiness_surface.get("journey_id") != manifest_surface.get("journey_id"):
                issues.append({
                    "surface": surface_key,
                    "reason": f"journey_id mismatch for {surface_key}: surface-manifest vs operator-readiness",
                })

    if proof_bundle:
        operator_view = proof_bundle.get("operator_acceptance_view", {})
        if isinstance(operator_view, dict):
            ssot_refs = operator_view.get("ssot_refs", [])
            if isinstance(ssot_refs, list) and SURFACE_MANIFEST_REF not in ssot_refs:
                issues.append({"reason": "operator_acceptance_view.ssot_refs missing ecosystem-surface-manifest.json"})

    if adoption_gate:
        ag_surfaces = adoption_gate.get("surfaces", {})
        if isinstance(ag_surfaces, dict):
            repo_root = Path(__file__).resolve().parents[2]
            for surface_key, surface_data in ag_surfaces.items():
                if not isinstance(surface_data, dict):
                    continue
                required_truth_refs = surface_data.get("required_truth_refs", [])
                if isinstance(required_truth_refs, list):
                    for ref in required_truth_refs:
                        if isinstance(ref, str) and ref.strip():
                            ref_path = repo_root / ref.strip()
                            if not ref_path.exists():
                                issues.append({
                                    "surface": surface_key,
                                    "reason": f"required_truth_ref not found: {ref}",
                                })

    if decision_rubric:
        use_cases = decision_rubric.get("use_cases", {})
        if isinstance(use_cases, dict):
            for use_case, packet in use_cases.items():
                if not isinstance(packet, dict):
                    continue
                recommended_target = packet.get("recommended_target")
                next_command = packet.get("next_suggested_command")
                if recommended_target in EXPECTED_SURFACES and next_command != f"bos ecosystem show {recommended_target}":
                    issues.append({
                        "use_case": use_case,
                        "reason": f"next_suggested_command mismatch for {use_case}: expected bos ecosystem show {recommended_target}",
                    })
                if recommended_target == "runtime_core" and not isinstance(next_command, str):
                    issues.append({
                        "use_case": use_case,
                        "reason": f"runtime_core recommendation for {use_case} must declare a next_suggested_command",
                    })

    return issues


def validate_ecosystem_truths(*, truth_dir: Path, strict: bool, check_paths: bool = True) -> dict[str, Any]:
    missing_artifacts: list[str] = []
    structural_issues: list[dict[str, Any]] = []
    violations: list[dict[str, Any]] = []
    loaded: dict[str, dict[str, Any]] = {}

    validators = {
        "ecosystem-surface-manifest": _validate_surface_manifest,
        "ecosystem-supported-journeys": _validate_supported_journeys,
        "ecosystem-adoption-gate": _validate_adoption_gate,
        "ecosystem-starter-kit-baseline": _validate_starter_kit,
        "ecosystem-scenario-proof-bundle": _validate_proof_bundle,
        "ecosystem-operator-readiness": _validate_operator_readiness,
        "ecosystem-decision-rubric": _validate_decision_rubric,
    }

    for artifact_name, filename in EXPECTED_ARTIFACTS.items():
        path = truth_dir / filename
        if not path.exists():
            missing_artifacts.append(filename)
            continue
        try:
            payload = _load_json(path)
        except ValueError as exc:
            structural_issues.append({"artifact": filename, "reason": str(exc)})
            continue
        loaded[artifact_name] = payload

        validator = validators.get(artifact_name)
        if validator:
            result = validator(payload)
            if result:
                violations.extend(result)

    if check_paths and loaded:
        cross_issues = _cross_validate(loaded)
        violations.extend(cross_issues)

    status, exit_code = _status_for(strict, missing_artifacts, structural_issues, violations)

    return {
        "script": "validate_ecosystem_truths",
        "status": status,
        "exit_code": exit_code,
        "truth_dir": str(truth_dir),
        "checked_artifacts": sorted(loaded.keys()),
        "missing_artifacts": sorted(missing_artifacts),
        "structural_issues": structural_issues,
        "violations": violations,
        "timestamp": _now_iso(),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate ecosystem truth artifacts for governance fail-close enforcement."
    )
    parser.add_argument(
        "--truth-dir",
        default="docs/04-releases/_truth",
        help="Path to ecosystem truth artifact directory",
    )
    parser.add_argument("--strict", action="store_true")
    parser.add_argument(
        "--no-check-paths",
        action="store_true",
        help="Skip cross-artifact path existence checks",
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    result = validate_ecosystem_truths(
        truth_dir=Path(args.truth_dir),
        strict=args.strict,
        check_paths=not args.no_check_paths,
    )
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(
            f"{result['status'].upper()} checked={len(result['checked_artifacts'])} "
            f"missing={len(result['missing_artifacts'])} structural={len(result['structural_issues'])} "
            f"violations={len(result['violations'])}"
        )
        for name in result["missing_artifacts"]:
            print(f"missing: {name}")
        for issue in result["structural_issues"]:
            print(f"structural[{issue.get('artifact', '-')}] {issue['reason']}")
        for issue in result["violations"]:
            print(f"violation[{issue.get('artifact', issue.get('surface', '-'))}] {issue['reason']}")
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
