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

REQUIRED_ENTRY_KEYS = {
    "surface",
    "maturity",
    "owner_domain",
    "truth_source",
    "evidence",
    "last_reviewed",
}


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _load_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"registry file not found: {path}") from None
    except json.JSONDecodeError as exc:
        raise ValueError(f"registry is not valid JSON: {exc}") from exc

    if not isinstance(payload, dict):
        raise ValueError("registry root must be a JSON object")
    return payload


def validate_maturity_registry(registry_path: Path, strict: bool) -> dict[str, Any]:
    structural_issues: list[dict[str, Any]] = []
    invalid_entries: list[dict[str, Any]] = []
    entries: list[Any] = []

    try:
        payload = _load_json(registry_path)
    except ValueError as exc:
        status = "fail" if strict else "warn"
        exit_code = 4 if strict else 2
        return {
            "script": "validate_maturity_registry",
            "status": status,
            "exit_code": exit_code,
            "registry": str(registry_path),
            "entry_count": 0,
            "structural_issues": [{"reason": str(exc)}],
            "invalid_entries": [],
            "timestamp": _now_iso(),
        }

    version = payload.get("version")
    if not isinstance(version, int):
        structural_issues.append({"reason": "version must be an integer"})

    raw_entries = payload.get("entries")
    if raw_entries is None:
        structural_issues.append({"reason": "entries missing"})
    elif not isinstance(raw_entries, list):
        structural_issues.append({"reason": "entries must be a list"})
    else:
        entries = raw_entries

    if not structural_issues and not entries:
        structural_issues.append({"reason": "entries must not be empty"})

    for idx, item in enumerate(entries):
        if not isinstance(item, dict):
            invalid_entries.append({"index": idx, "reason": "entry must be an object"})
            continue
        missing_keys = sorted(REQUIRED_ENTRY_KEYS - set(item.keys()))
        if missing_keys:
            invalid_entries.append({"index": idx, "reason": f"missing keys: {', '.join(missing_keys)}"})
            continue
        empty_keys = sorted(
            key for key in REQUIRED_ENTRY_KEYS if not str(item.get(key, "")).strip()
        )
        if empty_keys:
            invalid_entries.append({"index": idx, "reason": f"empty values: {', '.join(empty_keys)}"})
            continue
        maturity = str(item.get("maturity", "")).strip()
        if maturity not in ALLOWED_MATURITY:
            invalid_entries.append({"index": idx, "reason": f"invalid maturity: {maturity}"})

    if structural_issues:
        status = "fail" if strict else "warn"
        exit_code = 4 if strict else 2
    elif invalid_entries:
        status = "fail" if strict else "warn"
        exit_code = 3 if strict else 2
    else:
        status = "pass"
        exit_code = 0

    return {
        "script": "validate_maturity_registry",
        "status": status,
        "exit_code": exit_code,
        "registry": str(registry_path),
        "entry_count": len(entries),
        "structural_issues": structural_issues,
        "invalid_entries": invalid_entries,
        "timestamp": _now_iso(),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate the release maturity registry."
    )
    parser.add_argument(
        "--registry",
        default="docs/04-releases/_maturity/registry.json",
        help="Path to maturity registry JSON",
    )
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    result = validate_maturity_registry(registry_path=Path(args.registry), strict=args.strict)
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(
            f"{result['status'].upper()} entry_count={result['entry_count']} "
            f"structural={len(result['structural_issues'])} invalid={len(result['invalid_entries'])}"
        )
        for issue in result["structural_issues"]:
            print(f"registry: {issue['reason']}")
        for issue in result["invalid_entries"]:
            print(f"entry[{issue['index']}]: {issue['reason']}")
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
