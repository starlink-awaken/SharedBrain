#!/usr/bin/env python3
# ---
# domain: D-Governance
# layer: script
# status: active
# ---
from __future__ import annotations

import argparse
import importlib.util
import json
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _load_sibling_module(module_name: str, filename: str) -> Any:
    module_path = Path(__file__).with_name(filename)
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load governance helper: {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_BASELINE_MODULE = _load_sibling_module(
    "product_governance_scorecard_baseline",
    "validate_capability_baseline.py",
)
_MATURITY_MODULE = _load_sibling_module(
    "product_governance_scorecard_maturity",
    "validate_maturity_registry.py",
)
_FRAGMENT_MODULE = _load_sibling_module(
    "product_governance_scorecard_fragments",
    "validate_release_fragments.py",
)
_CHANGE_SLICE_MODULE = _load_sibling_module(
    "product_governance_scorecard_change_slice",
    "validate_change_slice_baseline.py",
)


def _safe_check(
    *,
    name: str,
    runner: Callable[..., dict[str, Any]],
    strict: bool,
    kwargs: dict[str, Any],
) -> dict[str, Any]:
    try:
        return runner(strict=strict, **kwargs)
    except ValueError as exc:
        status = "fail" if strict else "warn"
        exit_code = 4 if strict else 2
        return {
            "script": name,
            "status": status,
            "exit_code": exit_code,
            "message": str(exc),
            "timestamp": _now_iso(),
        }


def build_scorecard(
    *,
    baseline_path: Path,
    registry_path: Path,
    fragments_dir: Path,
    change_slice_baseline_path: Path,
    changed_files: list[str] | None,
    strict: bool,
) -> dict[str, Any]:
    checks = {
        "capability_baseline": _safe_check(
            name="validate_capability_baseline",
            runner=_BASELINE_MODULE.validate_baseline,
            strict=strict,
            kwargs={"baseline_path": baseline_path},
        ),
        "maturity_registry": _safe_check(
            name="validate_maturity_registry",
            runner=_MATURITY_MODULE.validate_maturity_registry,
            strict=strict,
            kwargs={"registry_path": registry_path},
        ),
        "release_fragments": _safe_check(
            name="validate_release_fragments",
            runner=_FRAGMENT_MODULE.validate_release_fragments,
            strict=strict,
            kwargs={"fragments_dir": fragments_dir},
        ),
        "change_slice_baseline": _safe_check(
            name="validate_change_slice_baseline",
            runner=_CHANGE_SLICE_MODULE.validate_change_slice_baseline,
            strict=strict,
            kwargs={
                "baseline_path": change_slice_baseline_path,
                "changed_files": changed_files,
                "mode": "git-diff",
                "base_ref": "origin/main",
                "head_ref": "HEAD",
            },
        ),
    }

    failing_checks = sorted(name for name, payload in checks.items() if payload["status"] == "fail")
    warning_checks = sorted(name for name, payload in checks.items() if payload["status"] == "warn")
    passing_checks = sorted(name for name, payload in checks.items() if payload["status"] == "pass")

    if failing_checks:
        status = "fail"
        exit_code = 1
    elif warning_checks:
        status = "warn"
        exit_code = 2
    else:
        status = "pass"
        exit_code = 0

    return {
        "artifact": "product_governance_scorecard",
        "status": status,
        "exit_code": exit_code,
        "strict": strict,
        "check_count": len(checks),
        "passing_checks": passing_checks,
        "warning_checks": warning_checks,
        "failing_checks": failing_checks,
        "checks": checks,
        "truth_sources": {
            "baseline": str(baseline_path),
            "registry": str(registry_path),
            "fragments_dir": str(fragments_dir),
            "change_slice_baseline": str(change_slice_baseline_path),
        },
        "timestamp": _now_iso(),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Emit a machine-readable product governance scorecard from existing gate signals."
    )
    parser.add_argument(
        "--baseline",
        default="docs/04-releases/_truth/cli-capability-baseline.json",
        help="Path to capability baseline JSON",
    )
    parser.add_argument(
        "--registry",
        default="docs/04-releases/_maturity/registry.json",
        help="Path to maturity registry JSON",
    )
    parser.add_argument(
        "--fragments-dir",
        default="docs/04-releases/_fragments",
        help="Path to release fragment directory",
    )
    parser.add_argument(
        "--change-slice-baseline",
        default="docs/04-releases/_truth/change-slice-baseline.json",
        help="Path to change-slice baseline JSON",
    )
    parser.add_argument(
        "--changed-files-json",
        help="Optional JSON file with changed file paths (array of strings) to override git diff collection",
    )
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    changed_files: list[str] | None = None
    if args.changed_files_json:
        payload = json.loads(Path(args.changed_files_json).read_text(encoding="utf-8"))
        if not isinstance(payload, list) or not all(
            isinstance(item, str) and item.strip() for item in payload
        ):
            raise ValueError("--changed-files-json must contain an array of non-empty strings")
        changed_files = [item.strip() for item in payload]
    result = build_scorecard(
        baseline_path=Path(args.baseline),
        registry_path=Path(args.registry),
        fragments_dir=Path(args.fragments_dir),
        change_slice_baseline_path=Path(args.change_slice_baseline),
        changed_files=changed_files,
        strict=args.strict,
    )
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(
            f"{result['status'].upper()} checks={result['check_count']} "
            f"pass={len(result['passing_checks'])} warn={len(result['warning_checks'])} "
            f"fail={len(result['failing_checks'])}"
        )
        for check_name, payload in result["checks"].items():
            print(
                f"- {check_name}: status={payload['status']} exit_code={payload['exit_code']}"
            )
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
