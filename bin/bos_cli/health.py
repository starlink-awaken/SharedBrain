from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: bos health — Offline health check command.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Health ≡ Module
# 内涵 ≝ {Health}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Health)}
# 功能 ⊢ {Init_Health, Execute_Health, Validate_Health}
# =============================================================================



import argparse
import logging
import os
import sys

_log = logging.getLogger(__name__)


def register_health_parser(subparsers: argparse._SubParsersAction) -> None:
    health_parser = subparsers.add_parser(
        "health",
        help="Offline health check — verify CLI deps and config (no daemon required)",
        description=(
            "Verify CLI dependencies and local configuration without the daemon.\n\n"
            "Checks that required Python packages (yaml, rich, httpx) are available,\n"
            "that nucleus/ and organs/ directories exist under BOS_ROOT, and probes\n"
            "the RPC path to determine daemon reachability.\n\n"
            "Use 'bos doctor' for a more comprehensive system self-diagnosis."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos health                  # quick offline dependency check\n"
            "  bos health --verbose        # add EU balance, workers, SLO latency\n"
            "  bos health --json           # machine-readable JSON output\n"
            "  bos doctor                  # full 21-point system diagnosis\n"
        ),
    )
    health_parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        default=False,
        help="Show extended info: EU balance, active workers, SLO latency, alert status",
    )
    health_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as machine-readable JSON for scripted consumers",
    )


def handle_health(args: argparse.Namespace) -> None:
    """Offline health check — verifies CLI dependencies and config (no daemon required)."""
    import importlib
    import time

    from .api_client import DaemonConnectionError, make_request
    from .ui import console, print_error, print_success, print_warning

    t0 = time.monotonic()
    issues = []

    # Show progress indicator; suppress it before final output
    if getattr(args, "json", False) is not True:
        print("Running health checks...", end="\r", flush=True)

    required_modules = ["yaml", "rich", "httpx"]
    for mod in required_modules:
        try:
            importlib.import_module(mod)
        except ImportError:
            issues.append(f"Missing dependency: {mod}")

    # Check BOS_ROOT. In daemon-backed and test-isolated flows BOS_ROOT may point
    # at a runtime workspace rather than the code checkout, so only treat missing
    # source-tree dirs as fatal when RPC is also unreachable.
    bos_root = os.environ.get("BOS_ROOT", os.getcwd())
    bos_root_issues: list[str] = []
    if not os.path.isdir(os.path.join(bos_root, "nucleus")):
        bos_root_issues.append(f"nucleus/ directory not found under BOS_ROOT={bos_root}")
    if not os.path.isdir(os.path.join(bos_root, "organs")):
        bos_root_issues.append(f"organs/ directory not found under BOS_ROOT={bos_root}")

    daemon_probe: dict[str, object] | None = None
    try:
        daemon_probe = make_request(
            "/bos/rpc",
            method="POST",
            payload={"uri": "bos://execution/task/list", "params": {}},
        )
        daemon_ok = True
    except DaemonConnectionError:
        daemon_ok = False

    if not daemon_ok:
        issues.extend(bos_root_issues)

    _elapsed_ms = (time.monotonic() - t0) * 1000
    try:
        from organs.D_Monitoring.slo_dashboard import get_slo_dashboard

        get_slo_dashboard().record("bos_health", _elapsed_ms)
    except (ImportError, AttributeError, RuntimeError):
        pass

    if getattr(args, "json", False) is True:
        import json as _json

        output = {
            "status": "ok" if not issues else "error",
            "issues": issues,
            "daemon_reachable": daemon_ok,
            "bos_root": bos_root,
        }
        print(_json.dumps(output, indent=2))
        if issues:
            sys.exit(1)
        return

    # Clear progress indicator before final output
    print(" " * 30, end="\r", flush=True)
    console.rule("[bold cyan]B-OS CLI Health Check")

    if issues:
        for issue in issues:
            print_error(issue)
        if daemon_ok:
            console.print("[info]Daemon:[/] [green]✅ reachable[/]")
        else:
            console.print("[yellow]⚠️  Daemon:[/] offline  (run: [bold]bos daemon start[/])")
        sys.exit(1)
    else:
        print_success("All CLI dependencies satisfied")
        if daemon_ok:
            console.print("[info]Daemon:[/] [green]✅ reachable[/]")
        else:
            console.print("[yellow]⚠️  Daemon:[/] offline  (run: [bold]bos daemon start[/])")
        console.print(f"[info]BOS_ROOT:[/] {bos_root}")

    # --verbose logic
    verbose = getattr(args, "verbose", False)
    if not verbose:
        return

    console.rule("[bold cyan]Verbose Health Details")

    if daemon_ok:
        task_count = 0
        if isinstance(daemon_probe, dict):
            data = daemon_probe.get("data")
            if isinstance(data, list):
                task_count = len(data)
        console.print("[info]RPC endpoint:[/]    reachable")
        console.print(f"[info]Known tasks:[/]     {task_count}")
    else:
        print_warning("Daemon offline — skipping RPC-backed details")

    try:
        from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle
        from organs.D_Monitoring.slo_dashboard import get_slo_dashboard

        dashboard = get_slo_dashboard()
        oracle = MetricsOracle()

        _win = dashboard.get_window("bos_health")
        if _win and _win.count > 0:
            console.print("\n[bold]Current Session Latency (bos_health):[/]")
            console.print(
                f"  P50: {_win.p50:.1f} ms  |  P95: {_win.p95:.1f} ms  |  P99: {_win.p99:.1f} ms  |  N={_win.count}"
            )

        success_rate = oracle.get_api_success_rate()
        health_score = oracle.get_system_health_score()
        console.print("\n[bold]System Performance Oracle:[/]")
        console.print(f"  API Success Rate: [bold green]{success_rate * 100:.2f}%[/]")
        console.print(f"  System Health Score: [bold cyan]{health_score * 100:.1f}/100[/]")

        slo_report = oracle.get_slo_report()
        if slo_report:
            console.print("\n[bold]Global SLO Latency (All Endpoints):[/]")
            from rich.table import Table

            table = Table(box=None)
            table.add_column("Endpoint", style="dim")
            table.add_column("P50", justify="right")
            table.add_column("P99", justify="right")
            table.add_column("Samples", justify="right")
            for item in slo_report[:10]:
                table.add_row(
                    item["endpoint"], f"{item['p50']}ms", f"{item['p99']}ms", str(item["count"])
                )
            console.print(table)
    except ImportError as exc:
        console.print(f"[info]SLO:[/] unavailable ({exc})")
        print_warning("SLO module or MetricsOracle unavailable — skipping latency details")
