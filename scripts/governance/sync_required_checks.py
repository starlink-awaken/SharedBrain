# ---
# domain: D-Governance
# layer: script
# status: active
# ---
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml


def load_manifest(path: Path) -> list[str]:
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    checks = payload.get("required_checks")
    if not isinstance(checks, list):
        raise ValueError("required_checks must be a list")
    values = [str(item).strip() for item in checks if str(item).strip()]
    if not values:
        raise ValueError("required_checks is empty")
    return values


def compare_checks(expected: list[str], current: list[str]) -> dict[str, Any]:
    expected_set = set(expected)
    current_set = set(current)
    return {
        "missing": sorted(expected_set - current_set),
        "unexpected": sorted(current_set - expected_set),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate/sync required status checks manifest.")
    parser.add_argument("--manifest", default=".github/required-checks-main.yaml")
    parser.add_argument("--current-json", help="JSON array of current check contexts for local comparison")
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--fail-close", action="store_true")
    parser.add_argument("--branch", default="main")
    parser.add_argument("--source")
    parser.add_argument("--apply", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    manifest_path = Path(args.source or args.manifest)
    expected = load_manifest(manifest_path)
    current = []
    if args.current_json:
        current = list(json.loads(args.current_json))
    diff = compare_checks(expected=expected, current=current)

    payload = {"branch": args.branch, "expected": expected, "diff": diff}
    print(json.dumps(payload, ensure_ascii=False))

    has_drift = bool(diff["missing"] or diff["unexpected"])
    if has_drift and args.fail_close:
        return 3
    if has_drift:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
