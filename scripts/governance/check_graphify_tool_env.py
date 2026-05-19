#!/usr/bin/env python3
# ---
# domain: scripts
# layer: tool
# status: active
# ---
from __future__ import annotations

import argparse
import json
import shlex
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

DEFAULT_MODULES: tuple[str, ...] = ("graphify", "openai")


@dataclass(frozen=True)
class ToolEnvReport:
    graphify_bin: str | None
    tool_python: str | None
    exit_code: int
    missing_modules: tuple[str, ...]
    remediation_command: str | None
    message: str


def parse_tool_python_from_shebang(shebang: str) -> str | None:
    line = shebang.strip()
    if not line.startswith("#!"):
        return None
    interpreter = line[2:].strip()
    return interpreter or None


def _parse_probe_result(raw: str | None) -> dict[str, bool] | None:
    if not raw:
        return None

    result: dict[str, bool] = {}
    for item in raw.split(","):
        key, _, value = item.partition("=")
        normalized_key = key.strip()
        normalized_value = value.strip()
        if not normalized_key:
            continue
        result[normalized_key] = normalized_value in {"1", "true", "True", "yes"}
    return result


def _probe_tool_modules(tool_python: str, modules: tuple[str, ...]) -> dict[str, bool]:
    probe_code = f"""
import importlib.util
import json

modules = {repr(modules)}
print(json.dumps({{name: bool(importlib.util.find_spec(name)) for name in modules}}))
"""
    completed = subprocess.run(
        [tool_python, "-c", probe_code],
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        missing = dict.fromkeys(modules, False)
        return missing
    payload = json.loads(completed.stdout.strip() or "{}")
    return {name: bool(payload.get(name)) for name in modules}


def _remediation_command(tool_python: str, missing_modules: tuple[str, ...]) -> str:
    modules = " ".join(missing_modules)
    return f"uv pip install --python {shlex.quote(tool_python)} {modules}"


def inspect_graphify_tool_env(
    *,
    graphify_bin: Path | None = None,
    probe_result: dict[str, bool] | None = None,
) -> ToolEnvReport:
    resolved_graphify = graphify_bin
    if resolved_graphify is None:
        graphify_path = shutil.which("graphify")
        if not graphify_path:
            return ToolEnvReport(
                graphify_bin=None,
                tool_python=None,
                exit_code=1,
                missing_modules=(),
                remediation_command=None,
                message="graphify binary not found on PATH",
            )
        resolved_graphify = Path(graphify_path)

    shebang = resolved_graphify.read_text(encoding="utf-8").splitlines()[0]
    tool_python = parse_tool_python_from_shebang(shebang)
    if tool_python is None:
        return ToolEnvReport(
            graphify_bin=str(resolved_graphify),
            tool_python=None,
            exit_code=1,
            missing_modules=(),
            remediation_command=None,
            message="graphify shebang does not point to a tool Python interpreter",
        )

    probe = probe_result if probe_result is not None else _probe_tool_modules(tool_python, DEFAULT_MODULES)
    missing_modules = tuple(name for name in DEFAULT_MODULES if not probe.get(name, False))
    if missing_modules:
        remediation = _remediation_command(tool_python, missing_modules)
        return ToolEnvReport(
            graphify_bin=str(resolved_graphify),
            tool_python=tool_python,
            exit_code=2,
            missing_modules=missing_modules,
            remediation_command=remediation,
            message=f"graphify tool env is missing modules: {', '.join(missing_modules)}",
        )

    return ToolEnvReport(
        graphify_bin=str(resolved_graphify),
        tool_python=tool_python,
        exit_code=0,
        missing_modules=(),
        remediation_command=None,
        message="graphify tool env healthy",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check graphify uv tool environment health.")
    parser.add_argument(
        "--graphify-bin",
        type=Path,
        default=None,
        help="Optional path to the graphify binary. Defaults to graphify on PATH.",
    )
    parser.add_argument(
        "--probe-result",
        default=None,
        help="Test-only override, e.g. graphify=1,openai=0",
    )
    args = parser.parse_args(argv)

    report = inspect_graphify_tool_env(
        graphify_bin=args.graphify_bin,
        probe_result=_parse_probe_result(args.probe_result),
    )

    print(report.message)
    if report.graphify_bin:
        print(f"graphify_bin={report.graphify_bin}")
    if report.tool_python:
        print(f"tool_python={report.tool_python}")
    if report.remediation_command:
        print(f"remediation={report.remediation_command}")
    return report.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
