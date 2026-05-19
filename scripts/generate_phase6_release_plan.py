from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Generate Phase6 Release Plan ≡ Module
# 内涵 ≝ {Generate, Phase6, Release, Plan}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, GeneratePhase6ReleasePlan)}
# 功能 ⊢ {Generate_Phase6, Phase6_Release, Release_Init}
# =============================================================================

# ---
# domain: scripts
# layer: tooling
# status: active
# ---

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


@dataclass
class GateCheck:
    name: str
    status: str
    detail: str
    source: str


@dataclass
class Phase6ReleasePlan:
    timestamp: str
    decision: str
    checks: list[GateCheck]
    blockers: list[str]
    rollout_stages: list[str]
    rollback_steps: list[str]


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _check_release_baseline(payload: dict[str, Any], source: str) -> GateCheck:
    overall_status = str(payload.get("overall_status", "unknown")).lower()
    passed = overall_status in {"passed", "warning"}
    return GateCheck(
        name="release-baseline",
        status="pass" if passed else "fail",
        detail=f"overall_status={overall_status}",
        source=source,
    )


def _check_fault_stress(payload: dict[str, Any] | None, source: str) -> GateCheck:
    if payload is None:
        return GateCheck(
            name="fault-stress",
            status="warn",
            detail="fault stress artifact not provided",
            source=source,
        )
    summary = payload.get("summary", {})
    total = int(summary.get("total", 0))
    failed = int(summary.get("failed", 0))
    passed = total == 0 or failed == 0
    return GateCheck(
        name="fault-stress",
        status="pass" if passed else "fail",
        detail=f"failed={failed}, total={total}",
        source=source,
    )


def _check_evaluation_hub(payload: dict[str, Any], source: str) -> GateCheck:
    gate_passed = bool(payload.get("gate_passed", False))
    scorecard = payload.get("scorecard", {})
    total = float(scorecard.get("total", 0.0))
    return GateCheck(
        name="evaluation-hub",
        status="pass" if gate_passed else "fail",
        detail=f"gate_passed={gate_passed}, score_total={total:.2f}",
        source=source,
    )


def _check_protocol_compatibility(payload: dict[str, Any] | None, source: str) -> GateCheck:
    if payload is None:
        return GateCheck(
            name="protocol-compatibility",
            status="warn",
            detail="compatibility artifact not provided",
            source=source,
        )

    negotiation = payload.get("runtime_negotiation", [])
    if isinstance(negotiation, list) and negotiation:
        supported = sum(1 for row in negotiation if isinstance(row, dict) and bool(row.get("supported", False)))
        coverage = round((supported / len(negotiation)) * 100.0, 2)
    else:
        coverage = 0.0
    status = "pass" if coverage >= 70.0 else "warn"
    return GateCheck(
        name="protocol-compatibility",
        status=status,
        detail=f"supported_coverage={coverage:.2f}",
        source=source,
    )


def _build_plan(
    *,
    release_baseline: dict[str, Any],
    release_baseline_source: str,
    evaluation_hub: dict[str, Any],
    evaluation_hub_source: str,
    fault_stress: dict[str, Any] | None,
    fault_stress_source: str,
    protocol_compatibility: dict[str, Any] | None,
    protocol_compatibility_source: str,
) -> Phase6ReleasePlan:
    checks = [
        _check_release_baseline(release_baseline, release_baseline_source),
        _check_fault_stress(fault_stress, fault_stress_source),
        _check_evaluation_hub(evaluation_hub, evaluation_hub_source),
        _check_protocol_compatibility(protocol_compatibility, protocol_compatibility_source),
    ]
    blockers = [f"{check.name}: {check.detail}" for check in checks if check.status == "fail"]
    decision = "go" if not blockers else "hold"
    return Phase6ReleasePlan(
        timestamp=datetime.now(UTC).isoformat(),
        decision=decision,
        checks=checks,
        blockers=blockers,
        rollout_stages=[
            "stage-1 canary: internal traffic + monitoring only",
            "stage-2 limited rollout: 20% tenants with approval router watch",
            "stage-3 full rollout: 100% after 24h stable SLO and audit clean",
        ],
        rollback_steps=[
            "freeze new rollout and keep current traffic allocation",
            "rollback to previous stable release tag and restart daemon fleet",
            "re-run phase6 evaluation gate before next rollout attempt",
        ],
    )


def _to_markdown(plan: Phase6ReleasePlan) -> str:
    lines = [
        "# Phase6 Release Gate Plan",
        "",
        f"- Timestamp: `{plan.timestamp}`",
        f"- Decision: `{plan.decision}`",
        "",
        "## Gate Checks",
        "",
        "| Check | Status | Detail | Source |",
        "|---|---|---|---|",
    ]
    for check in plan.checks:
        lines.append(f"| {check.name} | {check.status} | {check.detail} | {check.source} |")

    lines.extend(["", "## Blockers", ""])
    if plan.blockers:
        lines.extend([f"- {item}" for item in plan.blockers])
    else:
        lines.append("- None")

    lines.extend(["", "## Rollout Stages", ""])
    lines.extend([f"- {stage}" for stage in plan.rollout_stages])

    lines.extend(["", "## Rollback Steps", ""])
    lines.extend([f"- {step}" for step in plan.rollback_steps])
    return "\n".join(lines) + "\n"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Phase6 release gate plan artifacts.")
    parser.add_argument("--release-baseline", required=True, help="Path to release-baseline.json")
    parser.add_argument("--evaluation-hub", required=True, help="Path to evaluation-hub.json")
    parser.add_argument("--fault-stress", default="", help="Optional path to fault-stress-summary.json")
    parser.add_argument("--protocol-compatibility", default="", help="Optional path to protocol-compatibility.json")
    parser.add_argument("--output-dir", default="artifacts", help="Output directory for plan artifacts")
    parser.add_argument("--fail-on-hold", action="store_true", help="Exit non-zero when plan decision is hold")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()

    release_baseline_path = Path(args.release_baseline)
    evaluation_hub_path = Path(args.evaluation_hub)
    if not release_baseline_path.exists():
        raise FileNotFoundError(f"release baseline file not found: {release_baseline_path}")
    if not evaluation_hub_path.exists():
        raise FileNotFoundError(f"evaluation hub file not found: {evaluation_hub_path}")

    fault_stress_path = Path(args.fault_stress) if args.fault_stress else None
    protocol_compatibility_path = Path(args.protocol_compatibility) if args.protocol_compatibility else None

    plan = _build_plan(
        release_baseline=_load_json(release_baseline_path),
        release_baseline_source=str(release_baseline_path),
        evaluation_hub=_load_json(evaluation_hub_path),
        evaluation_hub_source=str(evaluation_hub_path),
        fault_stress=_load_json(fault_stress_path) if fault_stress_path and fault_stress_path.exists() else None,
        fault_stress_source=str(fault_stress_path) if fault_stress_path else "N/A",
        protocol_compatibility=(
            _load_json(protocol_compatibility_path)
            if protocol_compatibility_path and protocol_compatibility_path.exists()
            else None
        ),
        protocol_compatibility_source=str(protocol_compatibility_path) if protocol_compatibility_path else "N/A",
    )

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "phase6-release-plan.json"
    md_path = output_dir / "phase6-release-plan.md"
    json_path.write_text(json.dumps(asdict(plan), indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(_to_markdown(plan), encoding="utf-8")

    print(f"Generated JSON: {json_path}")
    print(f"Generated Markdown: {md_path}")
    print(f"Decision: {plan.decision}")

    if args.fail_on_hold and plan.decision == "hold":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
