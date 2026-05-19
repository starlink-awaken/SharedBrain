# ---
# domain: D-Governance
# layer: script
# status: active
# ---
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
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


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def collect_cli_commands() -> set[str]:
    repo_root = Path(__file__).resolve().parents[2]
    probe = (
        "import json;"
        "from bin.bos_cli import main as cli_main;"
        "parser,_=cli_main.build_parser();"
        "action=next(a for a in parser._actions if getattr(a,'dest',None)=='command');"
        "print(json.dumps(sorted(action.choices.keys()), ensure_ascii=False))"
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(repo_root)
    result = subprocess.run(
        [sys.executable, "-c", probe],
        cwd=str(repo_root),
        env=env,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise ValueError(
            "failed to load CLI command contract: "
            + (result.stderr.strip() or result.stdout.strip() or "unknown error")
        )
    commands = json.loads(result.stdout)
    if not isinstance(commands, list):
        raise ValueError("CLI probe did not return a command list")
    return {str(item).strip() for item in commands if str(item).strip()}


def _load_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"baseline file not found: {path}") from None
    except json.JSONDecodeError as exc:
        raise ValueError(f"baseline is not valid JSON: {exc}") from exc

    if not isinstance(payload, dict):
        raise ValueError("baseline root must be a JSON object")
    return payload


def _validate_records(records: Any) -> list[dict[str, Any]]:
    if records is None:
        return [{"index": -1, "reason": "capability_records missing"}]
    if not isinstance(records, list):
        return [{"index": -1, "reason": "capability_records must be a list"}]

    issues: list[dict[str, Any]] = []
    for idx, item in enumerate(records):
        if not isinstance(item, dict):
            issues.append({"index": idx, "reason": "record must be an object"})
            continue
        missing_keys = sorted(REQUIRED_RECORD_KEYS - set(item.keys()))
        if missing_keys:
            issues.append({"index": idx, "reason": f"missing keys: {', '.join(missing_keys)}"})
        maturity = str(item.get("maturity", "")).strip()
        if maturity not in ALLOWED_MATURITY:
            issues.append({"index": idx, "reason": f"invalid maturity: {maturity}"})
    return issues


def validate_baseline(baseline_path: Path, strict: bool) -> dict[str, Any]:
    payload = _load_json(baseline_path)
    command_contract = payload.get("command_contract", {})
    top_level = command_contract.get("top_level_commands", []) if isinstance(command_contract, dict) else []
    if not isinstance(top_level, list):
        raise ValueError("command_contract.top_level_commands must be a list")

    expected_commands = {str(item).strip() for item in top_level if str(item).strip()}
    runtime_commands = collect_cli_commands()
    missing_commands = sorted(runtime_commands - expected_commands)
    extra_commands = sorted(expected_commands - runtime_commands)
    invalid_records = _validate_records(payload.get("capability_records"))

    if missing_commands or extra_commands:
        status = "fail" if strict else "warn"
        exit_code = 1 if strict else 2
    elif invalid_records:
        status = "fail" if strict else "warn"
        exit_code = 3 if strict else 2
    else:
        status = "pass"
        exit_code = 0

    return {
        "script": "validate_capability_baseline",
        "status": status,
        "exit_code": exit_code,
        "baseline": str(baseline_path),
        "runtime_command_count": len(runtime_commands),
        "baseline_command_count": len(expected_commands),
        "missing_commands": missing_commands,
        "extra_commands": extra_commands,
        "invalid_capability_records": invalid_records,
        "timestamp": _now_iso(),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate product capability baseline against current CLI contract.")
    parser.add_argument(
        "--baseline",
        default="docs/04-releases/_truth/cli-capability-baseline.json",
        help="Path to capability baseline JSON",
    )
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    result = validate_baseline(baseline_path=Path(args.baseline), strict=args.strict)
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(
            f"{result['status'].upper()} runtime={result['runtime_command_count']} "
            f"baseline={result['baseline_command_count']}"
        )
        if result["missing_commands"]:
            print("missing: " + ", ".join(result["missing_commands"]))
        if result["extra_commands"]:
            print("extra: " + ", ".join(result["extra_commands"]))
        if result["invalid_capability_records"]:
            for issue in result["invalid_capability_records"]:
                print(f"record[{issue['index']}]: {issue['reason']}")
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
