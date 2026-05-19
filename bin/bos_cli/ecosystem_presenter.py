from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: Text presentation helpers for bos ecosystem guided onboarding output.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from typing import Any


def render_show_text(payload: dict[str, Any]) -> str:
    next_actions = "\n".join(
        f"  {index}. {item}" for index, item in enumerate(payload["next_actions"], start=1)
    )
    smoke_commands = "\n".join(f"  - {item}" for item in payload["smoke_commands"])
    proof_artifacts = "\n".join(f"  - {item}" for item in payload["proof_artifacts"])
    return (
        f"{payload['surface']} ({payload['adoption_class']}, {payload['readiness_level']})\n"
        f"Choose this when: {payload['choose_when']}\n"
        f"Start here:\n"
        f"  actor: {payload['primary_actor']}\n"
        f"  entrypoint: {payload['entrypoint']}\n"
        f"  starter: {payload['starter_sample_ref']}\n"
        f"  outcome: {payload['starter_outcome']}\n"
        f"Do these next:\n{next_actions}\n"
        f"Smoke path:\n{smoke_commands}\n"
        f"Rollback / boundary:\n"
        f"  fallback: {payload['fallback_target']}\n"
        f"  risk: {payload['risk_note']}\n"
        f"  boundary: {payload['boundary_note']}\n"
        f"Trust signals:\n"
        f"  readiness: {payload['readiness_ref']}\n"
        f"  proof bundle: {payload['proof_bundle_ref']}\n"
        f"  proof artifacts:\n{proof_artifacts}"
    )


def render_doctor_text(payload: dict[str, Any]) -> str:
    if payload["status"] == "pass":
        return f"PASS\nnext: {payload['next_suggested_command']}"

    lines = ["FAIL"]
    for item in payload["violations"]:
        lines.append(
            f"{item['surface']} [{item['ref_kind']}]: {item['reason']} -> {item['fix_hint']}"
        )
    return "\n".join(lines)


def render_recommendation_text(payload: dict[str, Any]) -> str:
    why_not = "\n".join(f"  - {item}" for item in payload["why_not"])
    posture_lines = [payload["rollout_posture"]]
    if payload["adoption_class"]:
        posture_lines.append(f"  adoption: {payload['adoption_class']}")
    if payload["readiness_level"]:
        posture_lines.append(f"  readiness: {payload['readiness_level']}")
    if payload["recommended_target"] == "runtime_core":
        posture_lines.append(f"  runtime core path: {payload['runtime_core_default_path']}")
    posture = "\n".join(posture_lines)
    return (
        f"Recommendation: {payload['recommended_target']}\n"
        f"Choose this when: {payload['rationale']}\n"
        f"Why not the others:\n{why_not}\n"
        f"Rollout posture:\n{posture}\n"
        f"Next suggested command: {payload['next_suggested_command']}"
    )
