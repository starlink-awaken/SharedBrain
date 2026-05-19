# ---
# domain: D-Governance
# layer: script
# status: active
# ---
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _extract_decision(path: Path) -> str | None:
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("decision:"):
            return stripped.split(":", 1)[1].strip()
    return None


def _conflict_id(ssot_path: Path, surface_path: Path, ssot_value: str, surface_value: str) -> str:
    payload = f"{ssot_path}:{surface_path}:{ssot_value}:{surface_value}".encode()
    return "SSOT-" + hashlib.sha1(payload).hexdigest()[:10].upper()


def _read_allowlist(path: Path | None) -> set[str]:
    if path is None or not path.exists():
        return set()
    values = set()
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        item = line.strip()
        if item and not item.startswith("#"):
            values.add(item)
    return values


def scan_conflicts(
    ssot_files: list[Path],
    surface_files: list[Path],
    allowlist: set[str],
    strict: bool,
) -> dict[str, Any]:
    conflicts: list[dict[str, Any]] = []
    comparable_pairs = 0
    ssot_decisions = {path: _extract_decision(path) for path in ssot_files if path.exists()}

    for surface in surface_files:
        if not surface.exists():
            continue
        surface_decision = _extract_decision(surface)
        if surface_decision is None:
            continue
        for ssot_path, ssot_decision in ssot_decisions.items():
            if ssot_decision is None:
                continue
            comparable_pairs += 1
            if ssot_decision == surface_decision:
                continue
            cid = _conflict_id(ssot_path, surface, ssot_decision, surface_decision)
            allowlisted = cid in allowlist
            severity = "soft" if allowlisted else "hard"
            conflicts.append(
                {
                    "id": cid,
                    "type": "normative_conflict",
                    "files": [str(ssot_path), str(surface)],
                    "rule": "decision_mismatch",
                    "ssot_value": ssot_decision,
                    "surface_value": surface_decision,
                    "severity": severity,
                    "allowlisted": allowlisted,
                }
            )

    hard_conflicts = [item for item in conflicts if item["severity"] == "hard"]
    if strict and comparable_pairs == 0:
        status = "fail"
        exit_code = 4
    elif hard_conflicts and strict:
        status = "fail"
        exit_code = 1
    elif conflicts:
        status = "warn"
        exit_code = 2
    else:
        status = "pass"
        exit_code = 0

    return {
        "script": "check_ssot_conflicts",
        "status": status,
        "exit_code": exit_code,
        "conflict_count": len(conflicts),
        "conflicts": conflicts,
        "timestamp": _now_iso(),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Detect SSOT conflicts between canonical and surface docs.")
    parser.add_argument("--ssot", nargs="*", default=[])
    parser.add_argument("--surfaces", nargs="*", default=[])
    parser.add_argument("--allowlist")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--base-ref")
    parser.add_argument("--head-ref")
    parser.add_argument("--scope")
    return parser


def _resolve_paths(explicit: list[str], scope: str | None) -> tuple[list[Path], list[Path]]:
    if explicit:
        return [Path(item) for item in explicit], []
    if not scope:
        return [], []
    scope_items = [item.strip() for item in scope.split(",") if item.strip()]
    ssot_paths: list[Path] = []
    surface_paths: list[Path] = []
    for item in scope_items:
        path = Path(item)
        if "ARCHITECTURE" in path.name.upper():
            ssot_paths.append(path)
        else:
            surface_paths.append(path)
    return ssot_paths, surface_paths


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    explicit_ssot = [Path(item) for item in args.ssot]
    explicit_surfaces = [Path(item) for item in args.surfaces]

    if not explicit_ssot and args.scope:
        scope_ssot, scope_surfaces = _resolve_paths([], args.scope)
        explicit_ssot = scope_ssot
        explicit_surfaces = scope_surfaces if not explicit_surfaces else explicit_surfaces

    if args.strict and (not explicit_ssot or not explicit_surfaces):
        if args.format == "json":
            print(
                json.dumps(
                    {
                        "script": "check_ssot_conflicts",
                        "status": "fail",
                        "exit_code": 4,
                        "reason": "strict_mode_requires_non_empty_ssot_and_surfaces",
                        "conflict_count": 0,
                        "conflicts": [],
                        "timestamp": _now_iso(),
                    },
                    ensure_ascii=False,
                )
            )
        else:
            print("FAIL strict mode requires non-empty --ssot and --surfaces")
        return 4

    allowlist = _read_allowlist(Path(args.allowlist) if args.allowlist else None)
    payload = scan_conflicts(
        ssot_files=explicit_ssot,
        surface_files=explicit_surfaces,
        allowlist=allowlist,
        strict=args.strict,
    )
    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False))
    else:
        print(f"{payload['status'].upper()} conflict_count={payload['conflict_count']}")
        for conflict in payload["conflicts"]:
            print(
                f"- {conflict['id']} severity={conflict['severity']} "
                f"{conflict['files'][0]} -> {conflict['files'][1]}"
            )
    return int(payload["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
