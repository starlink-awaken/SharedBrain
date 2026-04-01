"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

# bos doctor — System diagnostics command.
import argparse

import click


def register_doctor_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    p = subparsers.add_parser(
        "doctor",
        help="Run system diagnostics and health checks",
        description=(
            "Run a full B-OS system self-diagnosis.\n\n"
            "Checks Python version, required imports, key directories, daemon port\n"
            "configuration, disk writability, and all registered organ interfaces.\n"
            "Each check reports ✅ PASS, ⚠️ WARN, or ❌ FAIL with an actionable fix hint.\n\n"
            "Exit code is 0 unless --fail-fast is used and at least one check fails."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos doctor                  # run all checks, pretty output\n"
            "  bos doctor --json           # machine-readable JSON report\n"
            "  bos doctor --fail-fast      # exit 1 if any check fails (CI use)\n"
        ),
    )
    p.add_argument("--json", action="store_true", help="Output results as JSON")
    p.add_argument("--fail-fast", action="store_true", help="Exit 1 if any check fails")


def handle_doctor(args: argparse.Namespace) -> None:
    import json as _json

    from nucleus.Z_Spore.interfaces.diagnostics import get_system_doctor

    doctor = get_system_doctor()
    report = doctor.run()

    if getattr(args, "json", False):
        output = {
            "timestamp": report.timestamp,
            "overall": report.overall_status.value,
            "passed": report.passed,
            "warned": report.warned,
            "failed": report.failed,
            "checks": [
                {
                    "name": r.name,
                    "status": r.status.value,
                    "message": r.message,
                    "duration_ms": r.duration_ms,
                    "fix_hint": r.fix_hint,
                }
                for r in report.results
            ],
        }
        click.echo(_json.dumps(output, indent=2))
    else:
        click.echo(report.summary())

    if getattr(args, "fail_fast", False) and report.failed > 0:
        raise SystemExit(1)
