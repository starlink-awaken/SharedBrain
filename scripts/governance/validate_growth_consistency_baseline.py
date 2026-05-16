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

ALLOWED_MATURITY = {
    "core",
    "mature",
    "usable-but-narrow",
    "emerging",
    "experimental",
}

REQUIRED_RECORD_KEYS = {
    "surface",
    "maturity",
    "owner_domain",
    "truth_source",
    "evidence",
    "last_reviewed",
}

REQUIRED_TRACK_KEYS = {
    "track_id",
    "owner_scope",
    "canonical_docs",
    "truth_objects",
    "success_kpis",
    "dod",
    "evidence_commands",
    "proof_artifacts",
}


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _load_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"growth consistency baseline file not found: {path}") from None
    except json.JSONDecodeError as exc:
        raise ValueError(f"growth consistency baseline is not valid JSON: {exc}") from exc

    if not isinstance(payload, dict):
        raise ValueError("growth consistency baseline root must be a JSON object")
    return payload


def _validate_repo_relative_path(
    *,
    repo_root: Path,
    raw_value: str,
    key: str,
) -> str | None:
    if "://" in raw_value:
        return f"{key} must be a repository-relative path, got URI: {raw_value}"
    value = raw_value.strip()
    if not value:
        return f"{key} must not be empty"
    path = Path(value)
    if path.is_absolute():
        return f"{key} must be repository-relative, got absolute path: {value}"
    if not (repo_root / path).exists():
        return f"{key} path not found: {value}"
    return None


def _validate_non_empty_string_list(value: Any, *, key: str) -> str | None:
    if not isinstance(value, list):
        return f"{key} must be a list"
    if not value:
        return f"{key} must not be empty"
    for idx, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            return f"{key}[{idx}] must be a non-empty string"
    return None


def validate_growth_consistency_baseline(
    *,
    baseline_path: Path,
    strict: bool,
    check_paths: bool = True,
) -> dict[str, Any]:
    structural_issues: list[dict[str, Any]] = []
    invalid_records: list[dict[str, Any]] = []
    invalid_tracks: list[dict[str, Any]] = []
    records: list[Any] = []
    growth_tracks: list[Any] = []
    seen_surfaces: set[str] = set()
    seen_track_ids: set[str] = set()
    repo_root = Path(__file__).resolve().parents[2]

    try:
        payload = _load_json(baseline_path)
    except ValueError as exc:
        status = "fail" if strict else "warn"
        exit_code = 4 if strict else 2
        return {
            "script": "validate_growth_consistency_baseline",
            "status": status,
            "exit_code": exit_code,
            "baseline": str(baseline_path),
            "record_count": 0,
            "check_paths": check_paths,
            "structural_issues": [{"reason": str(exc)}],
            "invalid_records": [],
            "timestamp": _now_iso(),
        }

    version = payload.get("version")
    if not isinstance(version, int):
        structural_issues.append({"reason": "version must be an integer"})

    raw_records = payload.get("records")
    if raw_records is None:
        structural_issues.append({"reason": "records missing"})
    elif not isinstance(raw_records, list):
        structural_issues.append({"reason": "records must be a list"})
    else:
        records = raw_records

    raw_growth_tracks = payload.get("growth_governance_tracks")
    if raw_growth_tracks is None:
        structural_issues.append({"reason": "growth_governance_tracks missing"})
    elif not isinstance(raw_growth_tracks, list):
        structural_issues.append({"reason": "growth_governance_tracks must be a list"})
    else:
        growth_tracks = raw_growth_tracks

    if not structural_issues and not records:
        structural_issues.append({"reason": "records must not be empty"})
    if not structural_issues and not growth_tracks:
        structural_issues.append({"reason": "growth_governance_tracks must not be empty"})

    for idx, item in enumerate(records):
        if not isinstance(item, dict):
            invalid_records.append({"index": idx, "reason": "record must be an object"})
            continue

        missing_keys = sorted(REQUIRED_RECORD_KEYS - set(item.keys()))
        if missing_keys:
            invalid_records.append({"index": idx, "reason": f"missing keys: {', '.join(missing_keys)}"})
            continue

        empty_keys = sorted(
            key for key in REQUIRED_RECORD_KEYS if not str(item.get(key, "")).strip()
        )
        if empty_keys:
            invalid_records.append({"index": idx, "reason": f"empty values: {', '.join(empty_keys)}"})
            continue

        maturity = str(item.get("maturity", "")).strip()
        if maturity not in ALLOWED_MATURITY:
            invalid_records.append({"index": idx, "reason": f"invalid maturity: {maturity}"})
            continue

        surface = str(item.get("surface", "")).strip()
        if surface in seen_surfaces:
            invalid_records.append({"index": idx, "reason": f"duplicate surface: {surface}"})
            continue
        seen_surfaces.add(surface)

        if check_paths:
            for key in ("truth_source", "evidence"):
                issue = _validate_repo_relative_path(
                    repo_root=repo_root,
                    raw_value=str(item.get(key, "")).strip(),
                    key=key,
                )
                if issue:
                    invalid_records.append({"index": idx, "reason": issue})

    for idx, item in enumerate(growth_tracks):
        if not isinstance(item, dict):
            invalid_tracks.append({"index": idx, "reason": "track must be an object"})
            continue

        missing_keys = sorted(REQUIRED_TRACK_KEYS - set(item.keys()))
        if missing_keys:
            invalid_tracks.append({"index": idx, "reason": f"missing keys: {', '.join(missing_keys)}"})
            continue

        track_id = str(item.get("track_id", "")).strip()
        owner_scope = str(item.get("owner_scope", "")).strip()
        if not track_id:
            invalid_tracks.append({"index": idx, "reason": "track_id must not be empty"})
            continue
        if track_id in seen_track_ids:
            invalid_tracks.append({"index": idx, "reason": f"duplicate track_id: {track_id}"})
            continue
        seen_track_ids.add(track_id)
        if not owner_scope:
            invalid_tracks.append({"index": idx, "reason": "owner_scope must not be empty"})
            continue

        for key in (
            "canonical_docs",
            "truth_objects",
            "success_kpis",
            "dod",
            "evidence_commands",
            "proof_artifacts",
        ):
            issue = _validate_non_empty_string_list(item.get(key), key=key)
            if issue:
                invalid_tracks.append({"index": idx, "reason": issue})
                break
        else:
            if check_paths:
                for key in ("canonical_docs", "truth_objects", "proof_artifacts"):
                    for raw_value in item.get(key, []):
                        issue = _validate_repo_relative_path(
                            repo_root=repo_root,
                            raw_value=str(raw_value).strip(),
                            key=key,
                        )
                        if issue:
                            invalid_tracks.append({"index": idx, "reason": issue})
                            break
                    else:
                        continue
                    break

    if structural_issues:
        status = "fail" if strict else "warn"
        exit_code = 4 if strict else 2
    elif invalid_records or invalid_tracks:
        status = "fail" if strict else "warn"
        exit_code = 3 if strict else 2
    else:
        status = "pass"
        exit_code = 0

    return {
        "script": "validate_growth_consistency_baseline",
        "status": status,
        "exit_code": exit_code,
        "baseline": str(baseline_path),
        "record_count": len(records),
        "track_count": len(growth_tracks),
        "check_paths": check_paths,
        "structural_issues": structural_issues,
        "invalid_records": invalid_records,
        "invalid_tracks": invalid_tracks,
        "timestamp": _now_iso(),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate growth consistency baseline for observability/continuity/ecosystem surfaces."
    )
    parser.add_argument(
        "--baseline",
        default="docs/04-releases/_truth/growth-consistency-baseline.json",
        help="Path to growth consistency baseline JSON",
    )
    parser.add_argument("--strict", action="store_true")
    parser.add_argument(
        "--no-check-paths",
        action="store_true",
        help="Skip repository path existence checks for truth_source/evidence",
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    result = validate_growth_consistency_baseline(
        baseline_path=Path(args.baseline),
        strict=args.strict,
        check_paths=not args.no_check_paths,
    )
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(
            f"{result['status'].upper()} record_count={result['record_count']} "
            f"structural={len(result['structural_issues'])} invalid={len(result['invalid_records'])}"
        )
        for issue in result["structural_issues"]:
            print(f"baseline: {issue['reason']}")
        for issue in result["invalid_records"]:
            print(f"record[{issue['index']}]: {issue['reason']}")
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
