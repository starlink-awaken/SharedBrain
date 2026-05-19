from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Generate Protocol Compatibility ≡ Module
# 内涵 ≝ {Generate, Protocol, Compatibility}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, GenerateProtocolCompatibility)}
# 功能 ⊢ {Generate_Protocol, Protocol_Compatibility, Compatibility_Init}
# =============================================================================

# ---
# domain: scripts
# layer: tooling
# status: active
# ---

import argparse
import json
import os
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from bin.bos_cli import command_registry
from organs.D_Gateway.organs.unified_protocol_adapter import UnifiedProtocolAdapter


@dataclass
class ProfileSurface:
    profile: str
    command_count: int
    commands: list[str]


@dataclass
class ProtocolCompatibilityReport:
    timestamp: str
    protocol_matrix: dict[str, Any]
    runtime_negotiation: list[dict[str, Any]]
    profile_surfaces: list[ProfileSurface]
    command_surface_delta: list[str]


def _collect_commands(profile: str) -> list[str]:
    previous = os.environ.get("BOS_CLI_PROFILE")
    os.environ["BOS_CLI_PROFILE"] = profile
    try:
        parser = argparse.ArgumentParser(prog="bos", add_help=False)
        subparsers = parser.add_subparsers(dest="command")
        command_registry.register_all_commands(subparsers)
        command_action = next(
            action for action in parser._actions if getattr(action, "dest", None) == "command"
        )
        return sorted(command_action.choices.keys())
    finally:
        if previous is None:
            os.environ.pop("BOS_CLI_PROFILE", None)
        else:
            os.environ["BOS_CLI_PROFILE"] = previous


def _parse_runtime_versions(values: list[str]) -> dict[str, str]:
    runtime_versions: dict[str, str] = {}
    for item in values:
        if "=" not in item:
            continue
        runtime, version = item.split("=", 1)
        runtime = runtime.strip().lower()
        version = version.strip()
        if runtime and version:
            runtime_versions[runtime] = version
    return runtime_versions


def _generate_report(runtime_versions: dict[str, str]) -> ProtocolCompatibilityReport:
    adapter = UnifiedProtocolAdapter()
    protocol_matrix = adapter.compatibility_matrix()

    runtimes = protocol_matrix.get("runtimes", {})
    if not runtime_versions:
        runtime_versions = {
            str(name).strip().lower(): str(meta.get("min_version", "0.0.0"))
            for name, meta in runtimes.items()
            if isinstance(meta, dict)
        }
    runtime_negotiation = [
        adapter.negotiate_runtime(runtime, version)
        for runtime, version in sorted(runtime_versions.items(), key=lambda item: item[0])
    ]

    minimal_commands = _collect_commands("minimal")
    full_commands = _collect_commands("full")
    command_surface_delta = sorted(set(full_commands) - set(minimal_commands))

    return ProtocolCompatibilityReport(
        timestamp=datetime.now(UTC).isoformat(),
        protocol_matrix=protocol_matrix,
        runtime_negotiation=runtime_negotiation,
        profile_surfaces=[
            ProfileSurface(
                profile="minimal",
                command_count=len(minimal_commands),
                commands=minimal_commands,
            ),
            ProfileSurface(
                profile="full",
                command_count=len(full_commands),
                commands=full_commands,
            ),
        ],
        command_surface_delta=command_surface_delta,
    )


def _to_markdown(report: ProtocolCompatibilityReport) -> str:
    lines = [
        "# Protocol Compatibility Report",
        "",
        f"- Timestamp: `{report.timestamp}`",
        "",
        "## Runtime Negotiation",
        "",
        "| Runtime | Requested | Minimum | Adapter | Status | Supported |",
        "|---|---|---|---|---|---|",
    ]
    for row in report.runtime_negotiation:
        lines.append(
            "| {runtime} | {requested_version} | {min_version} | {adapter} | {status} | {supported} |".format(
                runtime=row.get("runtime", ""),
                requested_version=row.get("requested_version", ""),
                min_version=row.get("min_version", ""),
                adapter=row.get("adapter", ""),
                status=row.get("status", ""),
                supported=row.get("supported", False),
            )
        )

    lines.extend(
        [
            "",
            "## CLI Profile Surfaces",
            "",
            "| Profile | Command Count |",
            "|---|---:|",
        ]
    )
    for surface in report.profile_surfaces:
        lines.append(f"| {surface.profile} | {surface.command_count} |")

    lines.extend(
        [
            "",
            "## Full Profile Additions",
            "",
        ]
    )
    if report.command_surface_delta:
        lines.extend([f"- {name}" for name in report.command_surface_delta])
    else:
        lines.append("- No extra commands in full profile.")
    return "\n".join(lines) + "\n"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate protocol compatibility and CLI profile matrix artifacts.")
    parser.add_argument("--output-dir", default="artifacts", help="Output directory for compatibility artifacts")
    parser.add_argument(
        "--runtime-version",
        action="append",
        default=[],
        metavar="RUNTIME=VERSION",
        help="Optional runtime negotiation target (repeatable), e.g. --runtime-version langgraph=0.2.1",
    )
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    report = _generate_report(_parse_runtime_versions(list(args.runtime_version)))

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "protocol-compatibility.json"
    md_path = output_dir / "protocol-compatibility.md"

    json_path.write_text(json.dumps(asdict(report), indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(_to_markdown(report), encoding="utf-8")

    print(f"Generated JSON: {json_path}")
    print(f"Generated Markdown: {md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
