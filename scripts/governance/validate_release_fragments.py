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

REQUIRED_FRAGMENT_KEYS = {
    "fragment_id",
    "category",
    "change_type",
    "summary",
    "evidence",
}


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _load_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"fragment file not found: {path}") from None
    except json.JSONDecodeError as exc:
        raise ValueError(f"fragment is not valid JSON: {exc}") from exc

    if not isinstance(payload, dict):
        raise ValueError("fragment root must be a JSON object")
    return payload


def _validate_fragment(path: Path) -> dict[str, Any] | None:
    try:
        payload = _load_json(path)
    except ValueError as exc:
        return {"path": str(path), "reason": str(exc)}

    missing_keys = sorted(REQUIRED_FRAGMENT_KEYS - set(payload.keys()))
    if missing_keys:
        return {"path": str(path), "reason": f"missing keys: {', '.join(missing_keys)}"}

    empty_keys = sorted(
        key for key in REQUIRED_FRAGMENT_KEYS if not str(payload.get(key, "")).strip()
    )
    if empty_keys:
        return {"path": str(path), "reason": f"empty values: {', '.join(empty_keys)}"}
    return None


def validate_release_fragments(fragments_dir: Path, strict: bool) -> dict[str, Any]:
    if not fragments_dir.exists() or not fragments_dir.is_dir():
        status = "fail" if strict else "warn"
        exit_code = 4 if strict else 2
        return {
            "script": "validate_release_fragments",
            "status": status,
            "exit_code": exit_code,
            "fragments_dir": str(fragments_dir),
            "fragment_count": 0,
            "invalid_fragments": [{"path": str(fragments_dir), "reason": "fragments directory not found"}],
            "timestamp": _now_iso(),
        }

    fragment_paths = sorted(fragments_dir.glob("*.json"))
    if not fragment_paths:
        status = "fail" if strict else "warn"
        exit_code = 4 if strict else 2
        return {
            "script": "validate_release_fragments",
            "status": status,
            "exit_code": exit_code,
            "fragments_dir": str(fragments_dir),
            "fragment_count": 0,
            "invalid_fragments": [{"path": str(fragments_dir), "reason": "no JSON fragments found"}],
            "timestamp": _now_iso(),
        }

    invalid_fragments = [
        issue for issue in (_validate_fragment(path) for path in fragment_paths) if issue is not None
    ]
    if invalid_fragments:
        status = "fail" if strict else "warn"
        exit_code = 3 if strict else 2
    else:
        status = "pass"
        exit_code = 0

    return {
        "script": "validate_release_fragments",
        "status": status,
        "exit_code": exit_code,
        "fragments_dir": str(fragments_dir),
        "fragment_count": len(fragment_paths),
        "invalid_fragments": invalid_fragments,
        "timestamp": _now_iso(),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate machine-readable release note fragments."
    )
    parser.add_argument(
        "--fragments-dir",
        default="docs/04-releases/_fragments",
        help="Path to release fragment directory",
    )
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    result = validate_release_fragments(fragments_dir=Path(args.fragments_dir), strict=args.strict)
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(
            f"{result['status'].upper()} fragment_count={result['fragment_count']} "
            f"invalid={len(result['invalid_fragments'])}"
        )
        for issue in result["invalid_fragments"]:
            print(f"fragment[{issue['path']}]: {issue['reason']}")
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
