# ---
# domain: D-Governance
# layer: script
# status: active
# ---
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

DEFAULT_THRESHOLDS: dict[str, float] = {
    "ci_pass_rate_7d_gte": 0.99,
    "false_positive_rate_14d_lte": 0.10,
}
DEFAULT_METRICS: dict[str, float] = {
    "ci_pass_rate_7d": 1.0,
    "false_positive_rate_14d": 0.0,
}


@dataclass(frozen=True)
class Violation:
    metric: str
    actual: float | None
    expected: str
    severity: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "metric": self.metric,
            "actual": self.actual,
            "expected": self.expected,
            "severity": self.severity,
        }


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _expected_label(threshold_key: str, threshold_value: float) -> str:
    if threshold_key.endswith("_gte"):
        return f">= {threshold_value}"
    return f"<= {threshold_value}"


def _metric_key_from_threshold(threshold_key: str) -> str:
    if threshold_key.endswith("_gte"):
        return threshold_key[: -len("_gte")]
    if threshold_key.endswith("_lte"):
        return threshold_key[: -len("_lte")]
    return threshold_key


def _is_violation(threshold_key: str, metric_value: float, threshold_value: float) -> bool:
    if threshold_key.endswith("_gte"):
        return metric_value < threshold_value
    if threshold_key.endswith("_lte"):
        return metric_value > threshold_value
    return False


def evaluate_gate(
    metrics: dict[str, float | None],
    thresholds: dict[str, float],
    mode: str,
) -> dict[str, Any]:
    mode = mode.lower()
    violations: list[Violation] = []
    missing_required = False

    for threshold_key, threshold_value in thresholds.items():
        metric_key = _metric_key_from_threshold(threshold_key)
        actual = metrics.get(metric_key)
        if actual is None:
            missing_required = True
            severity = "hard" if mode == "hard" else "soft"
            violations.append(
                Violation(
                    metric=metric_key,
                    actual=None,
                    expected=_expected_label(threshold_key, threshold_value),
                    severity=severity,
                )
            )
            continue

        if _is_violation(threshold_key, float(actual), threshold_value):
            severity = "hard" if mode == "hard" else "soft"
            violations.append(
                Violation(
                    metric=metric_key,
                    actual=float(actual),
                    expected=_expected_label(threshold_key, threshold_value),
                    severity=severity,
                )
            )

    if not violations:
        status = "pass"
        exit_code = 0
    elif mode == "audit":
        status = "warn"
        exit_code = 0
    elif mode == "hard":
        status = "fail"
        exit_code = 5 if missing_required else 3
    else:
        status = "warn"
        exit_code = 2

    return {
        "script": "enforce_wave_b_gate",
        "mode": mode,
        "status": status,
        "exit_code": exit_code,
        "metrics": metrics,
        "thresholds": thresholds,
        "violations": [violation.as_dict() for violation in violations],
        "timestamp": _now_iso(),
    }


def _load_json_map(raw: str | None, fallback: dict[str, Any]) -> dict[str, Any]:
    if not raw:
        return dict(fallback)
    parsed = json.loads(raw)
    if not isinstance(parsed, dict):
        raise ValueError("Expected JSON object")
    return parsed


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Evaluate wave-B governance gate thresholds.")
    parser.add_argument("--repo")
    parser.add_argument("--base-branch", default="main")
    parser.add_argument("--head-sha")
    parser.add_argument("--mode", choices=("audit", "soft", "hard"), default="audit")
    parser.add_argument("--window-days", type=int, default=7)
    parser.add_argument("--min-samples", type=int, default=60)
    parser.add_argument("--baseline-ts")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--metrics-json", help="Inline JSON map for metrics")
    parser.add_argument("--thresholds-json", help="Inline JSON map for thresholds")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        metrics = _load_json_map(args.metrics_json, DEFAULT_METRICS)
        thresholds = _load_json_map(args.thresholds_json, DEFAULT_THRESHOLDS)
        result = evaluate_gate(metrics=metrics, thresholds=thresholds, mode=args.mode)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        error_payload = {
            "script": "enforce_wave_b_gate",
            "status": "error",
            "exit_code": 4,
            "message": str(exc),
            "timestamp": _now_iso(),
        }
        if args.format == "json":
            print(json.dumps(error_payload, ensure_ascii=False))
        else:
            print(f"ERROR {error_payload['message']}")
        return 4

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(
            f"{result['status'].upper()} mode={result['mode']} "
            f"violations={len(result['violations'])}"
        )
        for violation in result["violations"]:
            print(
                f"- {violation['metric']}: actual={violation['actual']} "
                f"expected={violation['expected']} severity={violation['severity']}"
            )
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
