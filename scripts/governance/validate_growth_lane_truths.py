#!/usr/bin/env python3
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

REQUIRED_ARTIFACT_FILES = {
    "continuity-observability-contract": "continuity-observability-contract.json",
    "ecosystem-readiness-policy": "ecosystem-readiness-policy.json",
    "federation-productization-profile": "federation-productization-profile.json",
    "plugin-lifecycle-productization": "plugin-lifecycle-productization.json",
    "role-federation-plugin-mapping": "role-federation-plugin-mapping.json",
    "role-ecosystem-packaging": "role-ecosystem-packaging.json",
}
EXPECTED_ECOSYSTEM_SURFACES = {"plugin", "mcp"}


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


def _status_for(strict: bool, missing: list[str], structural: list[dict[str, Any]], violations: list[dict[str, Any]]) -> tuple[str, int]:
    if missing or structural:
        return ("fail", 4) if strict else ("warn", 2)
    if violations:
        return ("fail", 3) if strict else ("warn", 2)
    return ("pass", 0)


def validate_growth_lane_truths(*, truth_dir: Path, strict: bool) -> dict[str, Any]:
    missing_artifacts: list[str] = []
    structural_issues: list[dict[str, Any]] = []
    violations: list[dict[str, Any]] = []
    loaded: dict[str, dict[str, Any]] = {}

    for artifact_name, filename in REQUIRED_ARTIFACT_FILES.items():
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
        if payload.get("artifact") != artifact_name:
            structural_issues.append(
                {
                    "artifact": filename,
                    "reason": f"artifact field must be '{artifact_name}'",
                }
            )

    continuity = loaded.get("continuity-observability-contract")
    if continuity:
        steps = continuity.get("steps")
        acceptance = continuity.get("acceptance")
        if not isinstance(steps, list) or not steps or not all(isinstance(item, str) and item.strip() for item in steps):
            structural_issues.append({"artifact": "continuity-observability-contract.json", "reason": "steps must be a non-empty list of strings"})
        if not isinstance(acceptance, dict):
            structural_issues.append({"artifact": "continuity-observability-contract.json", "reason": "acceptance must be an object"})
        elif isinstance(steps, list):
            step_names = {item.strip() for item in steps if isinstance(item, str) and item.strip()}
            missing_acceptance = sorted(step for step in step_names if step not in acceptance)
            if missing_acceptance:
                violations.append(
                    {
                        "artifact": "continuity-observability-contract.json",
                        "reason": f"acceptance missing steps: {', '.join(missing_acceptance)}",
                    }
                )

    ecosystem = loaded.get("ecosystem-readiness-policy")
    if ecosystem:
        scope = ecosystem.get("scope")
        readiness_levels = ecosystem.get("readiness_levels")
        if not isinstance(scope, list) or not scope:
            structural_issues.append({"artifact": "ecosystem-readiness-policy.json", "reason": "scope must be a non-empty list"})
        elif any(not isinstance(item, str) or not item.strip() for item in scope):
            structural_issues.append(
                {"artifact": "ecosystem-readiness-policy.json", "reason": "scope entries must be non-empty strings"}
            )
        else:
            invalid_scope = sorted(item for item in scope if item not in EXPECTED_ECOSYSTEM_SURFACES)
            if invalid_scope:
                violations.append(
                    {
                        "artifact": "ecosystem-readiness-policy.json",
                        "reason": f"scope references unknown ecosystem surfaces: {', '.join(invalid_scope)}",
                    }
                )
        if not isinstance(readiness_levels, dict) or not readiness_levels:
            structural_issues.append({"artifact": "ecosystem-readiness-policy.json", "reason": "readiness_levels must be a non-empty object"})

    federation = loaded.get("federation-productization-profile")
    known_tiers: set[str] = set()
    if federation:
        tiers = federation.get("tiers")
        default_tier = federation.get("default_tier")
        promotion_path = federation.get("promotion_path")
        if not isinstance(tiers, dict) or not tiers:
            structural_issues.append({"artifact": "federation-productization-profile.json", "reason": "tiers must be a non-empty object"})
        else:
            known_tiers = {key for key in tiers.keys() if isinstance(key, str) and key.strip()}
        if not isinstance(default_tier, str) or default_tier not in known_tiers:
            violations.append({"artifact": "federation-productization-profile.json", "reason": "default_tier must reference a tier key"})
        if not isinstance(promotion_path, list) or not promotion_path:
            structural_issues.append({"artifact": "federation-productization-profile.json", "reason": "promotion_path must be a non-empty list"})
        elif known_tiers:
            unknown_tiers = sorted(
                tier for tier in promotion_path if not isinstance(tier, str) or tier not in known_tiers
            )
            if unknown_tiers:
                violations.append(
                    {
                        "artifact": "federation-productization-profile.json",
                        "reason": f"promotion_path references unknown tiers: {', '.join(map(str, unknown_tiers))}",
                    }
                )

    plugin = loaded.get("plugin-lifecycle-productization")
    known_phases: set[str] = set()
    known_hooks: set[str] = set()
    known_risk_levels: set[str] = set()
    if plugin:
        lifecycle_phases = plugin.get("lifecycle_phases")
        risk_levels = plugin.get("risk_levels")
        if not isinstance(lifecycle_phases, list) or not lifecycle_phases:
            structural_issues.append({"artifact": "plugin-lifecycle-productization.json", "reason": "lifecycle_phases must be a non-empty list"})
        else:
            for index, entry in enumerate(lifecycle_phases):
                if not isinstance(entry, dict):
                    structural_issues.append(
                        {
                            "artifact": "plugin-lifecycle-productization.json",
                            "reason": f"lifecycle_phases[{index}] must be an object",
                        }
                    )
                    continue
                phase = entry.get("phase")
                hooks = entry.get("governance_hooks")
                if not isinstance(phase, str) or not phase.strip():
                    structural_issues.append(
                        {
                            "artifact": "plugin-lifecycle-productization.json",
                            "reason": f"lifecycle_phases[{index}].phase must be a non-empty string",
                        }
                    )
                else:
                    known_phases.add(phase.strip())
                if isinstance(hooks, list):
                    known_hooks.update(
                        hook.strip() for hook in hooks if isinstance(hook, str) and hook.strip()
                    )
        if not isinstance(risk_levels, dict) or not risk_levels:
            structural_issues.append({"artifact": "plugin-lifecycle-productization.json", "reason": "risk_levels must be a non-empty object"})
        else:
            known_risk_levels = {key for key in risk_levels.keys() if isinstance(key, str) and key.strip()}

    role_packaging = loaded.get("role-ecosystem-packaging")
    known_roles: set[str] = set()
    known_ecosystem_surfaces: set[str] = set()
    if role_packaging:
        roles = role_packaging.get("roles")
        if not isinstance(roles, dict) or not roles:
            structural_issues.append({"artifact": "role-ecosystem-packaging.json", "reason": "roles must be a non-empty object"})
        else:
            known_roles = {key for key in roles.keys() if isinstance(key, str) and key.strip()}
        ecosystem_surfaces = role_packaging.get("ecosystem_surfaces")
        if not isinstance(ecosystem_surfaces, dict) or not ecosystem_surfaces:
            structural_issues.append(
                {"artifact": "role-ecosystem-packaging.json", "reason": "ecosystem_surfaces must be a non-empty object"}
            )
        else:
            known_ecosystem_surfaces = {
                key for key in ecosystem_surfaces.keys() if isinstance(key, str) and key.strip()
            }
            invalid_surfaces = sorted(known_ecosystem_surfaces - EXPECTED_ECOSYSTEM_SURFACES)
            if invalid_surfaces:
                violations.append(
                    {
                        "artifact": "role-ecosystem-packaging.json",
                        "reason": f"ecosystem_surfaces contains unknown keys: {', '.join(invalid_surfaces)}",
                    }
                )
            missing_surfaces = sorted(EXPECTED_ECOSYSTEM_SURFACES - known_ecosystem_surfaces)
            if missing_surfaces:
                violations.append(
                    {
                        "artifact": "role-ecosystem-packaging.json",
                        "reason": f"ecosystem_surfaces missing required keys: {', '.join(missing_surfaces)}",
                    }
                )

    if ecosystem and known_ecosystem_surfaces:
        scope = ecosystem.get("scope")
        if isinstance(scope, list):
            scope_set = {item for item in scope if isinstance(item, str) and item.strip()}
            if scope_set != known_ecosystem_surfaces:
                violations.append(
                    {
                        "artifact": "ecosystem-readiness-policy.json",
                        "reason": "scope must match role-ecosystem-packaging ecosystem_surfaces keys",
                    }
                )

    mapping = loaded.get("role-federation-plugin-mapping")
    if mapping:
        role_mappings = mapping.get("role_mappings")
        if not isinstance(role_mappings, dict) or not role_mappings:
            structural_issues.append({"artifact": "role-federation-plugin-mapping.json", "reason": "role_mappings must be a non-empty object"})
        else:
            for role_key, entry in role_mappings.items():
                if not isinstance(role_key, str) or not role_key.strip():
                    violations.append(
                        {
                            "artifact": "role-federation-plugin-mapping.json",
                            "reason": "role mapping key must be a non-empty string",
                        }
                    )
                    continue
                if known_roles and role_key not in known_roles:
                    violations.append(
                        {
                            "artifact": "role-federation-plugin-mapping.json",
                            "role": role_key,
                            "reason": f"unknown role in role_mappings: {role_key}",
                        }
                    )
                if not isinstance(entry, dict):
                    structural_issues.append(
                        {
                            "artifact": "role-federation-plugin-mapping.json",
                            "role": role_key,
                            "reason": "role mapping value must be an object",
                        }
                    )
                    continue

                expected_ref = f"roles.{role_key}"
                ref = entry.get("role_package_ref")
                if isinstance(ref, str) and ref.strip() and ref != expected_ref:
                    violations.append(
                        {
                            "artifact": "role-federation-plugin-mapping.json",
                            "role": role_key,
                            "reason": f"role_package_ref must equal '{expected_ref}'",
                        }
                    )

                federation_productization = entry.get("federation_productization")
                if isinstance(federation_productization, dict):
                    candidate_tiers = []
                    for key in ("preferred_tiers", "conditional_tiers"):
                        value = federation_productization.get(key, [])
                        if isinstance(value, list):
                            candidate_tiers.extend(value)
                    if known_tiers:
                        unknown_tiers = sorted(
                            tier for tier in candidate_tiers if not isinstance(tier, str) or tier not in known_tiers
                        )
                        if unknown_tiers:
                            violations.append(
                                {
                                    "artifact": "role-federation-plugin-mapping.json",
                                    "role": role_key,
                                    "reason": f"unknown federation tier(s): {', '.join(map(str, unknown_tiers))}",
                                }
                            )

                plugin_productization = entry.get("plugin_productization")
                if isinstance(plugin_productization, dict):
                    lifecycle_sequence = plugin_productization.get("lifecycle_sequence", [])
                    if isinstance(lifecycle_sequence, list) and known_phases:
                        unknown_phases = sorted(
                            phase for phase in lifecycle_sequence if not isinstance(phase, str) or phase not in known_phases
                        )
                        if unknown_phases:
                            violations.append(
                                {
                                    "artifact": "role-federation-plugin-mapping.json",
                                    "role": role_key,
                                    "reason": f"unknown lifecycle phase(s): {', '.join(map(str, unknown_phases))}",
                                }
                            )
                    max_risk = plugin_productization.get("max_risk_level")
                    if isinstance(max_risk, str) and known_risk_levels and max_risk not in known_risk_levels:
                        violations.append(
                            {
                                "artifact": "role-federation-plugin-mapping.json",
                                "role": role_key,
                                "reason": f"unknown max_risk_level: {max_risk}",
                            }
                        )
                    required_hooks = plugin_productization.get("required_hooks", [])
                    if isinstance(required_hooks, list) and known_hooks:
                        unknown_hooks = sorted(
                            hook for hook in required_hooks if not isinstance(hook, str) or hook not in known_hooks
                        )
                        if unknown_hooks:
                            violations.append(
                                {
                                    "artifact": "role-federation-plugin-mapping.json",
                                    "role": role_key,
                                    "reason": f"unknown required hook(s): {', '.join(map(str, unknown_hooks))}",
                                }
                            )

    status, exit_code = _status_for(strict, missing_artifacts, structural_issues, violations)
    return {
        "script": "validate_growth_lane_truths",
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
        description="Validate cross-lane growth truth contracts for governance fail-close gates."
    )
    parser.add_argument(
        "--truth-dir",
        default="docs/04-releases/_truth",
        help="Path to growth-lane truth artifact directory",
    )
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    result = validate_growth_lane_truths(truth_dir=Path(args.truth_dir), strict=args.strict)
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
            print(f"violation[{issue.get('artifact', '-')}] {issue['reason']}")
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
