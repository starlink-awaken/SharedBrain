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
# Generate Evaluation Hub ≡ Module
# 内涵 ≝ {Generate, Evaluation, Hub}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, GenerateEvaluationHub)}
# 功能 ⊢ {Generate_Evaluation, Evaluation_Hub, Hub_Init}
# =============================================================================

# ---
# domain: scripts
# layer: tooling
# status: active
# ---

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# Allow direct script execution from repo root without external PYTHONPATH setup.
_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from organs.D_Governance.organs.audit.audit_query import AuditQueryEngine
from organs.D_Governance.organs.governance.compliance.governance_observability_bridge import (
    EvaluationGateDecision,
)
from organs.D_Governance.organs.governance_observability_bridge import (
    GovernanceObservabilityBridge,
)


@dataclass
class EvaluationThresholds:
    total: float = 80.0
    quality: float = 70.0
    slo: float = 70.0
    risk: float = 60.0
    dx: float = 65.0


@dataclass
class Scorecard:
    quality: float
    slo: float
    risk: float
    dx: float
    total: float


@dataclass
class ScenarioGate:
    name: str
    metric: str
    score: float
    floor: float
    passed: bool
    evidence: str


@dataclass
class TrendSnapshot:
    samples: int
    current_total: float
    previous_total: float | None
    delta: float | None
    direction: str
    recent_average: float | None


@dataclass
class ReleaseGateEvidence:
    name: str
    status: str
    detail: str
    source: str


@dataclass
class EvaluationHubReport:
    timestamp: str
    release_baseline: str
    fault_stress: str
    governance_signals: str
    compatibility_matrix: str
    scorecard: Scorecard
    thresholds: EvaluationThresholds
    gate_passed: bool
    gate_reasons: list[str]
    governance_decision: dict[str, Any]
    scenario_gates: list[ScenarioGate]
    release_gate_evidence: list[ReleaseGateEvidence]
    trend_snapshot: TrendSnapshot | None
    trend_delta: float | None


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _quality_score(release_baseline: dict[str, Any]) -> float:
    checks = list(release_baseline.get("checks", []))
    if not checks:
        return 0.0
    weights = {
        "pass": 1.0,
        "warn": 0.5,
        "warning": 0.5,
        "fail": 0.0,
        "failed": 0.0,
    }
    weighted = 0.0
    for check in checks:
        status = str(check.get("status", "")).strip().lower()
        weighted += weights.get(status, 0.0)
    return round((weighted / len(checks)) * 100.0, 2)


def _slo_score(fault_stress: dict[str, Any] | None) -> float:
    if fault_stress is None:
        return 100.0
    summary = fault_stress.get("summary", {})
    total = int(summary.get("total", 0))
    passed = int(summary.get("passed", 0))
    if total <= 0:
        return 0.0
    return round((passed / total) * 100.0, 2)


def _risk_score(
    release_baseline: dict[str, Any],
    governance_signals: dict[str, Any] | None,
) -> float:
    penalty = 0.0
    for risk in release_baseline.get("risks", []):
        normalized = str(risk).upper()
        if "[HIGH]" in normalized:
            penalty += 20.0
        elif "[MEDIUM]" in normalized:
            penalty += 10.0
        elif "[LOW]" in normalized:
            penalty += 5.0

    signals = governance_signals or {}
    if bool(signals.get("safe_mode_active", False)):
        penalty += 20.0
    pending_approvals = int(signals.get("pending_approvals", 0))
    critical_events = int(signals.get("critical_audit_events_24h", 0))
    penalty += min(20.0, pending_approvals * 5.0)
    penalty += min(20.0, critical_events * 4.0)

    return round(max(0.0, 100.0 - penalty), 2)


def _compatibility_coverage(compatibility_matrix: dict[str, Any] | None) -> float:
    if compatibility_matrix is None:
        return 100.0

    protocol_matrix = compatibility_matrix.get("protocol_matrix", compatibility_matrix)
    runtimes = protocol_matrix.get("runtimes", {})
    if not isinstance(runtimes, dict) or not runtimes:
        return 100.0

    status_weight = {
        "stable": 1.0,
        "validated": 0.9,
        "experimental": 0.6,
    }
    weighted = 0.0
    for value in runtimes.values():
        if not isinstance(value, dict):
            continue
        status = str(value.get("status", "")).strip().lower()
        weighted += status_weight.get(status, 0.4)
    return round((weighted / len(runtimes)) * 100.0, 2)


def _dx_score(
    governance_signals: dict[str, Any] | None,
    compatibility_matrix: dict[str, Any] | None,
) -> float:
    signals = governance_signals or {}
    dependency_drift = int(signals.get("dependency_drift_count", 0))
    startup_warnings = int(signals.get("startup_warning_count", 0))
    install_failures = int(signals.get("install_failure_count", 0))
    penalty = min(70.0, dependency_drift * 5.0 + startup_warnings * 3.0 + install_failures * 10.0)
    compatibility_coverage = _compatibility_coverage(compatibility_matrix)
    if compatibility_coverage < 80.0:
        penalty += min(20.0, (80.0 - compatibility_coverage) * 0.5)
    return round(max(0.0, 100.0 - penalty), 2)


def compute_scorecard(
    release_baseline: dict[str, Any],
    fault_stress: dict[str, Any] | None,
    governance_signals: dict[str, Any] | None,
    compatibility_matrix: dict[str, Any] | None = None,
) -> Scorecard:
    quality = _quality_score(release_baseline)
    slo = _slo_score(fault_stress)
    risk = _risk_score(release_baseline, governance_signals)
    dx = _dx_score(governance_signals, compatibility_matrix)
    total = round(quality * 0.40 + slo * 0.30 + risk * 0.20 + dx * 0.10, 2)
    return Scorecard(quality=quality, slo=slo, risk=risk, dx=dx, total=total)


def evaluate_gate(scorecard: Scorecard, thresholds: EvaluationThresholds) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    if scorecard.total < thresholds.total:
        reasons.append(f"total<{thresholds.total}")
    if scorecard.quality < thresholds.quality:
        reasons.append(f"quality<{thresholds.quality}")
    if scorecard.slo < thresholds.slo:
        reasons.append(f"slo<{thresholds.slo}")
    if scorecard.risk < thresholds.risk:
        reasons.append(f"risk<{thresholds.risk}")
    if scorecard.dx < thresholds.dx:
        reasons.append(f"dx<{thresholds.dx}")
    return (len(reasons) == 0), reasons


def _load_history(history_path: Path) -> list[dict[str, Any]]:
    if not history_path.exists():
        return []
    payload = json.loads(history_path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    return []


def _append_history(
    history_path: Path,
    report: EvaluationHubReport,
) -> tuple[float | None, TrendSnapshot]:
    history = _load_history(history_path)
    previous_raw = history[-1].get("score_total") if history else None
    previous = float(previous_raw) if isinstance(previous_raw, int | float) else None
    entry = {
        "timestamp": report.timestamp,
        "score_total": report.scorecard.total,
        "gate_passed": report.gate_passed,
        "decision": report.governance_decision.get("decision", ""),
        "risk_level": report.governance_decision.get("risk_level", ""),
    }
    history.append(entry)
    history_path.parent.mkdir(parents=True, exist_ok=True)
    history_path.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")
    if previous is None:
        delta: float | None = None
    else:
        delta = round(report.scorecard.total - previous, 2)
    scores = [float(item["score_total"]) for item in history if isinstance(item.get("score_total"), int | float)]
    recent = scores[-5:]
    recent_average = round(sum(recent) / len(recent), 2) if recent else None
    direction = "steady"
    if delta is not None:
        if delta > 0:
            direction = "up"
        elif delta < 0:
            direction = "down"
    snapshot = TrendSnapshot(
        samples=len(history),
        current_total=report.scorecard.total,
        previous_total=previous,
        delta=delta,
        direction=direction,
        recent_average=recent_average,
    )
    return delta, snapshot


def _scenario_gates(
    scorecard: Scorecard,
    thresholds: EvaluationThresholds,
    compatibility_matrix: dict[str, Any] | None,
) -> list[ScenarioGate]:
    compatibility_coverage = _compatibility_coverage(compatibility_matrix)
    return [
        ScenarioGate(
            name="release-readiness",
            metric="quality",
            score=scorecard.quality,
            floor=thresholds.quality,
            passed=scorecard.quality >= thresholds.quality,
            evidence="release baseline checks and risks",
        ),
        ScenarioGate(
            name="runtime-resilience",
            metric="slo",
            score=scorecard.slo,
            floor=thresholds.slo,
            passed=scorecard.slo >= thresholds.slo,
            evidence="fault stress pass ratio",
        ),
        ScenarioGate(
            name="governance-risk-control",
            metric="risk",
            score=scorecard.risk,
            floor=thresholds.risk,
            passed=scorecard.risk >= thresholds.risk,
            evidence="governance signals and risk penalties",
        ),
        ScenarioGate(
            name="ecosystem-dx",
            metric="dx",
            score=scorecard.dx,
            floor=thresholds.dx,
            passed=scorecard.dx >= thresholds.dx,
            evidence=f"dependency/startup hygiene + compatibility coverage {compatibility_coverage:.2f}",
        ),
    ]


def _release_gate_evidence(
    *,
    release_baseline: dict[str, Any],
    fault_stress: dict[str, Any] | None,
    scorecard: Scorecard,
    gate_passed: bool,
    governance_decision: EvaluationGateDecision,
    compatibility_matrix: dict[str, Any] | None,
    release_baseline_path: Path,
    fault_stress_path: Path | None,
    compatibility_matrix_path: Path | None,
) -> list[ReleaseGateEvidence]:
    baseline_status = str(release_baseline.get("overall_status", "unknown")).lower()
    baseline_ok = baseline_status in {"passed", "warning"}

    fault_summary = (fault_stress or {}).get("summary", {}) if isinstance(fault_stress, dict) else {}
    fault_total = int(fault_summary.get("total", 0))
    fault_failed = int(fault_summary.get("failed", 0))
    fault_ok = fault_total == 0 or fault_failed == 0
    compatibility_coverage = _compatibility_coverage(compatibility_matrix)

    return [
        ReleaseGateEvidence(
            name="baseline-overall",
            status="pass" if baseline_ok else "fail",
            detail=f"overall_status={baseline_status}",
            source=str(release_baseline_path),
        ),
        ReleaseGateEvidence(
            name="fault-stress",
            status="pass" if fault_ok else "fail",
            detail=f"failed={fault_failed}, total={fault_total}",
            source=str(fault_stress_path) if fault_stress_path else "N/A",
        ),
        ReleaseGateEvidence(
            name="evaluation-gate",
            status="pass" if gate_passed else "fail",
            detail=f"score_total={scorecard.total:.2f}",
            source="evaluation-hub",
        ),
        ReleaseGateEvidence(
            name="governance-decision",
            status="pass" if governance_decision.decision != "blocked" else "fail",
            detail=f"decision={governance_decision.decision}, risk={governance_decision.risk_level}",
            source="governance-observability-bridge",
        ),
        ReleaseGateEvidence(
            name="compatibility-coverage",
            status="pass" if compatibility_coverage >= 70.0 else "warn",
            detail=f"coverage={compatibility_coverage:.2f}",
            source=str(compatibility_matrix_path) if compatibility_matrix_path else "N/A",
        ),
    ]


def _report_to_markdown(report: EvaluationHubReport) -> str:
    trend = "N/A" if report.trend_delta is None else f"{report.trend_delta:+.2f}"
    trend_snapshot = report.trend_snapshot
    trend_direction = trend_snapshot.direction if trend_snapshot else "steady"
    trend_recent_avg = "N/A" if not trend_snapshot or trend_snapshot.recent_average is None else f"{trend_snapshot.recent_average:.2f}"
    lines = [
        "# Phase5 Evaluation Hub Report",
        "",
        f"- Timestamp: `{report.timestamp}`",
        f"- Gate Passed: `{report.gate_passed}`",
        f"- Trend Delta: `{trend}`",
        "",
        "## Scorecard",
        "",
        "| Dimension | Score | Floor |",
        "|---|---:|---:|",
        f"| Quality | {report.scorecard.quality:.2f} | {report.thresholds.quality:.2f} |",
        f"| SLO | {report.scorecard.slo:.2f} | {report.thresholds.slo:.2f} |",
        f"| Risk | {report.scorecard.risk:.2f} | {report.thresholds.risk:.2f} |",
        f"| DX | {report.scorecard.dx:.2f} | {report.thresholds.dx:.2f} |",
        f"| Total | {report.scorecard.total:.2f} | {report.thresholds.total:.2f} |",
        "",
        "## Gate Reasons",
        "",
    ]
    if report.gate_reasons:
        lines.extend([f"- {reason}" for reason in report.gate_reasons])
    else:
        lines.append("- All thresholds satisfied.")

    lines.extend(
        [
            "",
            "## Scenario Gates",
            "",
            "| Scenario | Metric | Score | Floor | Passed | Evidence |",
            "|---|---|---:|---:|---|---|",
        ]
    )
    for gate in report.scenario_gates:
        lines.append(
            f"| {gate.name} | {gate.metric} | {gate.score:.2f} | {gate.floor:.2f} | {gate.passed} | {gate.evidence} |"
        )

    lines.extend(
        [
            "",
            "## Trend Snapshot",
            "",
            f"- Direction: `{trend_direction}`",
            f"- Samples: `{trend_snapshot.samples if trend_snapshot else 0}`",
            f"- Recent Average (last 5): `{trend_recent_avg}`",
            "",
            "## Release Gate Evidence",
            "",
        ]
    )
    for item in report.release_gate_evidence:
        lines.append(f"- [{item.status.upper()}] {item.name}: {item.detail} ({item.source})")

    lines.extend(
        [
            "",
            "## Governance Decision",
            "",
            f"- Decision: `{report.governance_decision.get('decision', '')}`",
            f"- Risk Level: `{report.governance_decision.get('risk_level', '')}`",
            f"- Approval Required: `{report.governance_decision.get('approval_required', False)}`",
            f"- Approval Request ID: `{report.governance_decision.get('approval_request_id', '')}`",
        ]
    )
    return "\n".join(lines) + "\n"


def _governance_decision(
    *,
    evaluation_id: str,
    actor: str,
    scorecard: Scorecard,
    thresholds: EvaluationThresholds,
    gate_passed: bool,
    gate_reasons: list[str],
    audit_db: str,
    governance_signals: dict[str, Any] | None,
) -> EvaluationGateDecision:
    bridge = GovernanceObservabilityBridge(
        audit_query=AuditQueryEngine(db_path=audit_db),
    )
    context = dict(governance_signals or {})
    context["gate_reasons"] = list(gate_reasons)
    context["gate_passed"] = gate_passed
    return bridge.evaluate_execution_gate(
        evaluation_id=evaluation_id,
        actor=actor,
        quality_score=scorecard.quality,
        slo_score=scorecard.slo,
        risk_score=scorecard.risk,
        quality_floor=thresholds.quality,
        slo_floor=thresholds.slo,
        risk_floor=thresholds.risk,
        context=context,
    )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Phase5 Evaluation Hub score and governance decision.")
    parser.add_argument("--release-baseline", required=True, help="Path to release-baseline.json")
    parser.add_argument("--fault-stress", default="", help="Path to fault stress summary JSON")
    parser.add_argument("--governance-signals", default="", help="Optional governance signals JSON path")
    parser.add_argument(
        "--compatibility-matrix",
        default="",
        help="Optional protocol compatibility matrix JSON path",
    )
    parser.add_argument("--output-dir", default="artifacts", help="Output directory for evaluation artifacts")
    parser.add_argument(
        "--history-file",
        default="analysis/analysis/artifacts/evaluation-history.json",
        help="JSON file used for score trend tracking",
    )
    parser.add_argument("--evaluation-id", default="", help="Optional explicit evaluation id")
    parser.add_argument("--actor", default="@EvaluationHub", help="Actor identity for governance logs")
    parser.add_argument(
        "--audit-db",
        default="data/db/organs/governance/audit.db",
        help="Audit DB path used by governance decision bridge",
    )
    parser.add_argument("--threshold-total", type=float, default=80.0)
    parser.add_argument("--threshold-quality", type=float, default=70.0)
    parser.add_argument("--threshold-slo", type=float, default=70.0)
    parser.add_argument("--threshold-risk", type=float, default=60.0)
    parser.add_argument("--threshold-dx", type=float, default=65.0)
    parser.add_argument("--fail-on-gate", action="store_true", help="Exit non-zero when gate fails")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    now = datetime.now(UTC).isoformat()
    evaluation_id = args.evaluation_id or f"eval-{datetime.now(UTC).strftime('%Y%m%d%H%M%S')}"

    release_baseline_path = Path(args.release_baseline)
    if not release_baseline_path.exists():
        raise FileNotFoundError(f"release baseline file not found: {release_baseline_path}")
    release_baseline = _load_json(release_baseline_path)

    fault_stress_path = Path(args.fault_stress) if args.fault_stress else None
    fault_stress = _load_json(fault_stress_path) if fault_stress_path and fault_stress_path.exists() else None

    governance_signals_path = Path(args.governance_signals) if args.governance_signals else None
    governance_signals = (
        _load_json(governance_signals_path)
        if governance_signals_path and governance_signals_path.exists()
        else None
    )
    compatibility_matrix_path = Path(args.compatibility_matrix) if args.compatibility_matrix else None
    compatibility_matrix = (
        _load_json(compatibility_matrix_path)
        if compatibility_matrix_path and compatibility_matrix_path.exists()
        else None
    )

    thresholds = EvaluationThresholds(
        total=args.threshold_total,
        quality=args.threshold_quality,
        slo=args.threshold_slo,
        risk=args.threshold_risk,
        dx=args.threshold_dx,
    )
    scorecard = compute_scorecard(release_baseline, fault_stress, governance_signals, compatibility_matrix)
    gate_passed, gate_reasons = evaluate_gate(scorecard, thresholds)
    governance_decision = _governance_decision(
        evaluation_id=evaluation_id,
        actor=args.actor,
        scorecard=scorecard,
        thresholds=thresholds,
        gate_passed=gate_passed,
        gate_reasons=gate_reasons,
        audit_db=args.audit_db,
        governance_signals=governance_signals,
    )

    report = EvaluationHubReport(
        timestamp=now,
        release_baseline=str(release_baseline_path),
        fault_stress=str(fault_stress_path) if fault_stress_path else "",
        governance_signals=str(governance_signals_path) if governance_signals_path else "",
        compatibility_matrix=str(compatibility_matrix_path) if compatibility_matrix_path else "",
        scorecard=scorecard,
        thresholds=thresholds,
        gate_passed=gate_passed,
        gate_reasons=gate_reasons,
        governance_decision=asdict(governance_decision),
        scenario_gates=_scenario_gates(scorecard, thresholds, compatibility_matrix),
        release_gate_evidence=_release_gate_evidence(
            release_baseline=release_baseline,
            fault_stress=fault_stress,
            scorecard=scorecard,
            gate_passed=gate_passed,
            governance_decision=governance_decision,
            compatibility_matrix=compatibility_matrix,
            release_baseline_path=release_baseline_path,
            fault_stress_path=fault_stress_path,
            compatibility_matrix_path=compatibility_matrix_path,
        ),
        trend_snapshot=None,
        trend_delta=None,
    )

    history_path = Path(args.history_file)
    report.trend_delta, report.trend_snapshot = _append_history(history_path, report)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "evaluation-hub.json"
    md_path = output_dir / "evaluation-hub.md"

    json_path.write_text(json.dumps(asdict(report), indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(_report_to_markdown(report), encoding="utf-8")

    print(f"Generated JSON: {json_path}")
    print(f"Generated Markdown: {md_path}")
    print(f"Gate passed: {report.gate_passed}")
    print(f"Governance decision: {report.governance_decision.get('decision', '')}")
    if args.fail_on_gate and not report.gate_passed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
