from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: bos ecosystem — Offline manifest-backed ecosystem onboarding and diagnostics.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import click

from bin.bos_cli.ecosystem_presenter import (
    render_doctor_text,
    render_recommendation_text,
    render_show_text,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TRUTH_DIR = PROJECT_ROOT / "docs" / "04-releases" / "_truth"
VALID_SURFACES = ("plugin", "mcp", "federation")
VALID_USE_CASES = ("local_extension", "external_bridge", "topology_rollout", "stay_core")


@dataclass(frozen=True)
class SurfacePacket:
    surface: str
    journey_id: str
    primary_actor: str
    entrypoint: str
    starter_sample_ref: str
    starter_mode: str
    starter_steps: list[str]
    smoke_commands: list[str]
    success_condition: str
    fallback_target: str
    rollback_ref: str
    readiness_ref: str
    proof_bundle_ref: str
    proof_artifacts: list[str]
    boundary_note: str
    choose_when: str
    starter_outcome: str
    next_actions: list[str]
    risk_note: str
    adoption_class: str
    readiness_level: str


@dataclass(frozen=True)
class RecommendationPacket:
    use_case: str
    recommended_target: str
    recommended_surface: str | None
    rationale: str
    why_not: list[str]
    rollout_posture: str
    next_suggested_command: str
    runtime_core_default_path: str
    adoption_class: str | None
    readiness_level: str | None


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _ensure_surface(surface: str) -> str:
    normalized = surface.strip().lower()
    if normalized not in VALID_SURFACES:
        allowed = ", ".join(VALID_SURFACES)
        raise ValueError(f"Unknown ecosystem surface: {surface}. Expected one of: {allowed}")
    return normalized


def load_surface_packet(surface: str) -> SurfacePacket:
    surface_key = _ensure_surface(surface)
    manifest = _load_json(TRUTH_DIR / "ecosystem-surface-manifest.json")
    adoption = _load_json(TRUTH_DIR / "ecosystem-adoption-gate.json")
    readiness = _load_json(TRUTH_DIR / "ecosystem-operator-readiness.json")

    manifest_surface = manifest["surfaces"][surface_key]
    adoption_surface = adoption["surfaces"][surface_key]
    readiness_surface = readiness["surfaces"][surface_key]

    return SurfacePacket(
        surface=surface_key,
        journey_id=manifest_surface["journey_id"],
        primary_actor=manifest_surface["primary_actor"],
        entrypoint=manifest_surface["entrypoint"],
        starter_sample_ref=manifest_surface["starter_sample_ref"],
        starter_mode=manifest_surface["starter_mode"],
        starter_steps=list(manifest_surface["starter_steps"]),
        smoke_commands=list(manifest_surface["smoke_commands"]),
        success_condition=manifest_surface["success_condition"],
        fallback_target=manifest_surface["fallback_target"],
        rollback_ref=manifest_surface["rollback_ref"],
        readiness_ref=manifest_surface["readiness_ref"],
        proof_bundle_ref=manifest_surface["proof_bundle_ref"],
        proof_artifacts=list(manifest_surface["proof_artifacts"]),
        boundary_note=manifest_surface["boundary_note"],
        choose_when=manifest_surface["choose_when"],
        starter_outcome=manifest_surface["starter_outcome"],
        next_actions=list(manifest_surface["next_actions"]),
        risk_note=manifest_surface["risk_note"],
        adoption_class=adoption_surface["adoption_class"],
        readiness_level=readiness_surface["readiness_level"],
    )


def load_recommendation_packet(use_case: str) -> RecommendationPacket:
    normalized = use_case.strip().lower()
    if normalized not in VALID_USE_CASES:
        allowed = ", ".join(VALID_USE_CASES)
        raise ValueError(f"Unknown ecosystem use case: {use_case}. Expected one of: {allowed}")

    rubric = _load_json(TRUTH_DIR / "ecosystem-decision-rubric.json")
    rubric_packet = rubric["use_cases"][normalized]
    recommended_target = rubric_packet["recommended_target"]
    recommended_surface = None if recommended_target == "runtime_core" else _ensure_surface(recommended_target)

    adoption_class: str | None = None
    readiness_level: str | None = None
    if recommended_surface is not None:
        surface_packet = load_surface_packet(recommended_surface)
        adoption_class = surface_packet.adoption_class
        readiness_level = surface_packet.readiness_level

    return RecommendationPacket(
        use_case=normalized,
        recommended_target=recommended_target,
        recommended_surface=recommended_surface,
        rationale=rubric_packet["rationale"],
        why_not=list(rubric_packet["why_not"]),
        rollout_posture=rubric_packet["rollout_posture"],
        next_suggested_command=rubric_packet["next_suggested_command"],
        runtime_core_default_path=rubric["runtime_core_default_path"],
        adoption_class=adoption_class,
        readiness_level=readiness_level,
    )


def register_ecosystem_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    ecosystem_parser = subparsers.add_parser(
        "ecosystem",
        help="Manifest-backed ecosystem onboarding and diagnostics",
        description=(
            "Manifest-backed ecosystem onboarding and diagnostics.\n\n"
            "Discover plugin, MCP, and federation onboarding paths from the "
            "canonical ecosystem surface manifest.\n\n"
            "Use list to compare surfaces, show to inspect one surface packet, "
            "and doctor to validate that the packet is complete and trustworthy."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ecosystem_subparsers = ecosystem_parser.add_subparsers(dest="ecosystem_cmd", required=True)

    list_parser = ecosystem_subparsers.add_parser(
        "list",
        help="List manifest-backed ecosystem surfaces",
    )
    list_parser.add_argument("--json", action="store_true", help="Output as JSON")

    show_parser = ecosystem_subparsers.add_parser("show", help="Show one ecosystem onboarding packet")
    show_parser.add_argument("surface", choices=VALID_SURFACES)
    show_parser.add_argument("--json", action="store_true", help="Output as JSON")

    doctor_parser = ecosystem_subparsers.add_parser(
        "doctor",
        help="Validate ecosystem onboarding contracts",
    )
    doctor_parser.add_argument("--surface", choices=VALID_SURFACES)
    doctor_parser.add_argument("--json", action="store_true", help="Output as JSON")

    recommend_parser = ecosystem_subparsers.add_parser(
        "recommend",
        help="Recommend the right ecosystem surface or runtime core path",
    )
    recommend_parser.add_argument("--use-case", choices=VALID_USE_CASES, required=True)
    recommend_parser.add_argument("--json", action="store_true", help="Output as JSON")


def _list_packets() -> list[SurfacePacket]:
    return [load_surface_packet(surface) for surface in VALID_SURFACES]


def _fix_hint_for(ref_kind: str, ref: str) -> str:
    if ref_kind == "entrypoint":
        return "restore the onboarding entrypoint or update the manifest entrypoint reference"
    if ref_kind == "starter_sample_ref":
        return "restore the starter asset directory or update starter_sample_ref"
    if ref_kind == "proof_artifact":
        return "restore the proof artifact or remove the stale proof_artifacts entry"
    if ref_kind == "packet_field":
        return "repair the surface packet list field so doctor can trust the onboarding guidance"
    if ref_kind == "rollback_ref":
        return "repair the rollback runbook reference before presenting this surface as safe to unwind"
    if ref_kind == "readiness_ref":
        return "repair docs routing before presenting this surface as ready"
    if ref_kind == "proof_bundle_ref":
        return "restore the proof bundle or update the manifest proof reference"
    return f"restore the referenced path or update the manifest entry for {ref}"


def _append_violation(
    violations: list[dict[str, str]],
    *,
    surface: str,
    ref_kind: str,
    ref: str,
    reason: str,
) -> None:
    violations.append(
        {
            "surface": surface,
            "ref_kind": ref_kind,
            "ref": ref,
            "reason": reason,
            "fix_hint": _fix_hint_for(ref_kind, ref),
        }
    )


def _validate_packet_list_field(
    violations: list[dict[str, str]],
    *,
    surface: str,
    field_name: str,
    value: object,
) -> None:
    if not isinstance(value, list) or not value or any(not isinstance(item, str) or not item.strip() for item in value):
        _append_violation(
            violations,
            surface=surface,
            ref_kind="packet_field",
            ref=field_name,
            reason=f"{field_name} must be a non-empty list of strings",
        )


def _validate_starter_sample_ref(
    violations: list[dict[str, str]],
    *,
    surface: str,
    packet: SurfacePacket,
) -> None:
    starter_path = PROJECT_ROOT / packet.starter_sample_ref
    if packet.starter_mode != "directory_sample":
        return
    if not starter_path.exists():
        return
    if not starter_path.is_dir():
        _append_violation(
            violations,
            surface=surface,
            ref_kind="starter_sample_ref",
            ref=packet.starter_sample_ref,
            reason=f"directory_sample starter must resolve to a directory: {packet.starter_sample_ref}",
        )
        return
    starter_readme = starter_path / "README.md"
    if not starter_readme.is_file() and not any(starter_path.iterdir()):
        _append_violation(
            violations,
            surface=surface,
            ref_kind="starter_sample_ref",
            ref=str(starter_readme.relative_to(PROJECT_ROOT)),
            reason=f"directory_sample starter is missing README.md: {starter_readme.relative_to(PROJECT_ROOT)}",
        )


def _validate_proof_artifacts(
    violations: list[dict[str, str]],
    *,
    surface: str,
    packet: SurfacePacket,
) -> None:
    for proof_artifact in packet.proof_artifacts:
        if not (PROJECT_ROOT / proof_artifact).exists():
            _append_violation(
                violations,
                surface=surface,
                ref_kind="proof_artifact",
                ref=proof_artifact,
                reason=f"missing proof artifact: {proof_artifact}",
            )


def _doctor(surface: str | None) -> dict[str, Any]:
    targets = [_ensure_surface(surface)] if surface else list(VALID_SURFACES)
    violations: list[dict[str, str]] = []

    for target in targets:
        packet = load_surface_packet(target)
        for ref_kind, ref in (
            ("entrypoint", packet.entrypoint),
            ("starter_sample_ref", packet.starter_sample_ref),
            ("rollback_ref", packet.rollback_ref),
            ("readiness_ref", packet.readiness_ref),
            ("proof_bundle_ref", packet.proof_bundle_ref),
        ):
            if not (PROJECT_ROOT / ref).exists():
                _append_violation(
                    violations,
                    surface=target,
                    ref_kind=ref_kind,
                    ref=ref,
                    reason=f"missing ref: {ref}",
                )
        _validate_starter_sample_ref(violations, surface=target, packet=packet)
        _validate_proof_artifacts(violations, surface=target, packet=packet)
        _validate_packet_list_field(
            violations,
            surface=target,
            field_name="starter_steps",
            value=packet.starter_steps,
        )
        _validate_packet_list_field(
            violations,
            surface=target,
            field_name="smoke_commands",
            value=packet.smoke_commands,
        )
        _validate_packet_list_field(
            violations,
            surface=target,
            field_name="next_actions",
            value=packet.next_actions,
        )

    payload = {
        "status": "fail" if violations else "pass",
        "checked_surfaces": sorted(targets),
        "violations": violations,
    }
    if not violations:
        payload["next_suggested_command"] = (
            f"bos ecosystem show {targets[0]}" if surface else "bos ecosystem list"
        )
    return payload


def _emit_json(payload: dict[str, Any]) -> None:
    click.echo(json.dumps(payload, indent=2))


def handle_ecosystem(args: argparse.Namespace) -> None:
    is_json = getattr(args, "json", False)

    if args.ecosystem_cmd == "list":
        manifest = _load_json(TRUTH_DIR / "ecosystem-surface-manifest.json")
        payload = {
            "runtime_core_default_path": manifest["runtime_core_default_path"],
            "surfaces": [
                {
                    "surface": packet.surface,
                    "primary_actor": packet.primary_actor,
                    "starter_mode": packet.starter_mode,
                    "starter_sample_ref": packet.starter_sample_ref,
                    "adoption_class": packet.adoption_class,
                    "readiness_level": packet.readiness_level,
                }
                for packet in _list_packets()
            ],
        }
        if is_json:
            _emit_json(payload)
            return

        for item in payload["surfaces"]:
            click.echo(
                f"{item['surface']}: {item['adoption_class']} | "
                f"{item['readiness_level']} | {item['starter_sample_ref']}"
            )
        return

    if args.ecosystem_cmd == "show":
        payload = asdict(load_surface_packet(args.surface))
        if is_json:
            _emit_json(payload)
            return

        click.echo(render_show_text(payload))
        return

    if args.ecosystem_cmd == "doctor":
        payload = _doctor(getattr(args, "surface", None))
        if is_json:
            _emit_json(payload)
            return

        click.echo(render_doctor_text(payload))
        return

    if args.ecosystem_cmd == "recommend":
        payload = asdict(load_recommendation_packet(args.use_case))
        if is_json:
            _emit_json(payload)
            return

        click.echo(render_recommendation_text(payload))
        return

    raise ValueError(f"Unknown ecosystem subcommand: {args.ecosystem_cmd}")
