# ---
# domain: D-Governance
# layer: script
# status: active
# ---
from __future__ import annotations

import argparse
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _load_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"change-slice baseline file not found: {path}") from None
    except json.JSONDecodeError as exc:
        raise ValueError(f"change-slice baseline is not valid JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("change-slice baseline root must be a JSON object")
    return payload


def _parse_slice_budget(payload: dict[str, Any]) -> dict[str, Any]:
    budget = payload.get("slice_budget")
    if not isinstance(budget, dict):
        raise ValueError("slice_budget must be a JSON object")

    max_changed_files = budget.get("max_changed_files")
    max_runtime_changed_files = budget.get("max_runtime_changed_files")
    runtime_roots = budget.get("runtime_roots")

    if not isinstance(max_changed_files, int) or max_changed_files < 1:
        raise ValueError("slice_budget.max_changed_files must be a positive integer")
    if not isinstance(max_runtime_changed_files, int) or max_runtime_changed_files < 0:
        raise ValueError("slice_budget.max_runtime_changed_files must be a non-negative integer")
    if not isinstance(runtime_roots, list) or not runtime_roots:
        raise ValueError("slice_budget.runtime_roots must be a non-empty list")
    if not all(isinstance(root, str) and root.strip() for root in runtime_roots):
        raise ValueError("slice_budget.runtime_roots entries must be non-empty strings")

    normalized_roots = [str(root).strip() for root in runtime_roots]
    if max_runtime_changed_files > max_changed_files:
        raise ValueError(
            "slice_budget.max_runtime_changed_files must be <= slice_budget.max_changed_files"
        )

    return {
        "max_changed_files": max_changed_files,
        "max_runtime_changed_files": max_runtime_changed_files,
        "runtime_roots": normalized_roots,
    }


def _parse_changed_files_json(path: Path) -> list[str]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"changed-files JSON not found: {path}") from None
    except json.JSONDecodeError as exc:
        raise ValueError(f"changed-files JSON is not valid JSON: {exc}") from exc

    if not isinstance(payload, list):
        raise ValueError("changed-files JSON must be a JSON array")
    if not all(isinstance(item, str) and item.strip() for item in payload):
        raise ValueError("changed-files JSON entries must be non-empty strings")
    return [item.strip() for item in payload]


def _collect_changed_files_from_git(*, mode: str, base_ref: str, head_ref: str) -> list[str]:
    if mode == "git-diff":
        cmd = [
            "git",
            "--no-pager",
            "diff",
            "--name-only",
            "--diff-filter=ACMR",
            f"{base_ref}...{head_ref}",
        ]
    else:
        cmd = ["git", "--no-pager", "status", "--porcelain"]

    try:
        result = subprocess.run(
            cmd,
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as exc:
        raise ValueError(f"failed to run {' '.join(cmd)}: {exc}") from exc

    if result.returncode != 0:
        err = result.stderr.strip() or "git command returned non-zero exit code"
        raise ValueError(f"failed to collect changed files via {' '.join(cmd)}: {err}")

    lines = [line.rstrip("\n") for line in result.stdout.splitlines() if line.strip()]
    if mode == "git-diff":
        return [line.strip() for line in lines]

    files: list[str] = []
    for line in lines:
        if len(line) < 4:
            continue
        candidate = line[3:].strip()
        if " -> " in candidate:
            candidate = candidate.split(" -> ", 1)[1].strip()
        if candidate:
            files.append(candidate)
    return files


def validate_change_slice_baseline(
    *,
    baseline_path: Path,
    strict: bool,
    changed_files: list[str] | None = None,
    mode: str = "git-diff",
    base_ref: str = "origin/main",
    head_ref: str = "HEAD",
) -> dict[str, Any]:
    try:
        payload = _load_json(baseline_path)
        budget = _parse_slice_budget(payload)
    except ValueError as exc:
        status = "fail" if strict else "warn"
        exit_code = 4 if strict else 2
        return {
            "script": "validate_change_slice_baseline",
            "status": status,
            "exit_code": exit_code,
            "baseline": str(baseline_path),
            "mode": mode,
            "base_ref": base_ref,
            "head_ref": head_ref,
            "counts": {"changed_files": 0, "runtime_changed_files": 0},
            "violations": [{"reason": str(exc)}],
            "timestamp": _now_iso(),
        }

    if changed_files is None:
        try:
            changed_files = _collect_changed_files_from_git(
                mode=mode,
                base_ref=base_ref,
                head_ref=head_ref,
            )
        except ValueError as exc:
            status = "fail" if strict else "warn"
            exit_code = 4 if strict else 2
            return {
                "script": "validate_change_slice_baseline",
                "status": status,
                "exit_code": exit_code,
                "baseline": str(baseline_path),
                "mode": mode,
                "base_ref": base_ref,
                "head_ref": head_ref,
                "budget": budget,
                "counts": {"changed_files": 0, "runtime_changed_files": 0},
                "violations": [{"reason": str(exc)}],
                "timestamp": _now_iso(),
            }

    normalized_files = sorted({path.strip() for path in changed_files if path.strip()})
    runtime_roots = tuple(budget["runtime_roots"])
    runtime_files = [path for path in normalized_files if path.startswith(runtime_roots)]

    violations: list[dict[str, Any]] = []
    if len(normalized_files) > int(budget["max_changed_files"]):
        violations.append(
            {
                "kind": "max_changed_files_exceeded",
                "actual": len(normalized_files),
                "budget": int(budget["max_changed_files"]),
            }
        )
    if len(runtime_files) > int(budget["max_runtime_changed_files"]):
        violations.append(
            {
                "kind": "max_runtime_changed_files_exceeded",
                "actual": len(runtime_files),
                "budget": int(budget["max_runtime_changed_files"]),
            }
        )

    if violations:
        status = "fail" if strict else "warn"
        exit_code = 1 if strict else 2
    else:
        status = "pass"
        exit_code = 0

    return {
        "script": "validate_change_slice_baseline",
        "status": status,
        "exit_code": exit_code,
        "baseline": str(baseline_path),
        "mode": mode,
        "base_ref": base_ref,
        "head_ref": head_ref,
        "budget": budget,
        "counts": {
            "changed_files": len(normalized_files),
            "runtime_changed_files": len(runtime_files),
        },
        "samples": {
            "changed_files": normalized_files[:20],
            "runtime_changed_files": runtime_files[:20],
        },
        "violations": violations,
        "timestamp": _now_iso(),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate release change-slice baseline against changed-file surface."
    )
    parser.add_argument(
        "--baseline",
        default="docs/04-releases/_truth/change-slice-baseline.json",
        help="Path to change-slice baseline JSON",
    )
    parser.add_argument(
        "--mode",
        choices=("git-diff", "worktree"),
        default="git-diff",
        help="How to collect changed files when --changed-files-json is not provided",
    )
    parser.add_argument("--base-ref", default="origin/main")
    parser.add_argument("--head-ref", default="HEAD")
    parser.add_argument(
        "--changed-files-json",
        help="Optional JSON file containing changed file paths (array of strings)",
    )
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    changed_files: list[str] | None = None
    if args.changed_files_json:
        try:
            changed_files = _parse_changed_files_json(Path(args.changed_files_json))
        except ValueError as exc:
            status = "fail" if args.strict else "warn"
            exit_code = 4 if args.strict else 2
            payload = {
                "script": "validate_change_slice_baseline",
                "status": status,
                "exit_code": exit_code,
                "violations": [{"reason": str(exc)}],
                "timestamp": _now_iso(),
            }
            if args.format == "json":
                print(json.dumps(payload, ensure_ascii=False))
            else:
                print(f"{status.upper()} invalid changed-files JSON: {exc}")
            return int(exit_code)

    result = validate_change_slice_baseline(
        baseline_path=Path(args.baseline),
        strict=args.strict,
        changed_files=changed_files,
        mode=args.mode,
        base_ref=args.base_ref,
        head_ref=args.head_ref,
    )

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(
            f"{result['status'].upper()} changed={result['counts']['changed_files']}"
            f"/{result.get('budget', {}).get('max_changed_files', 'n/a')} "
            f"runtime={result['counts']['runtime_changed_files']}"
            f"/{result.get('budget', {}).get('max_runtime_changed_files', 'n/a')}"
        )
        for issue in result["violations"]:
            print(f"violation[{issue.get('kind', 'schema')}]: {issue.get('reason', issue)}")
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
