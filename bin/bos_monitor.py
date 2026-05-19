from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bos Monitor ≡ Monitor
# 内涵 ≝ {Bos, Monitor}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, BosMonitor)}
# 功能 ⊢ {Bos_Monitor, Init_Bos, Validate_Monitor}
# =============================================================================

"""B-OS Monitoring & Alerting Management Tool.

Provides unified interface for monitoring, metrics collection,
and alerting management.

Usage:
    python bin/bos_monitor.py status
    python bin/bos_monitor.py metrics
    python bin/bos_monitor.py alerts
    python bin/bos_monitor.py logs [--tail N] [--level LEVEL]
    python bin/bos_monitor.py health
"""


import argparse
import importlib.util
import json
import sys
import time
from collections.abc import Callable
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
_MONITORING_CHECK_ERRORS = (ImportError, OSError, KeyError, TypeError, ValueError, RuntimeError)


def _load_bootstrap_helper() -> Callable[[], Path]:
    """Load the shared CLI bootstrap helper for direct script execution."""
    bootstrap_path = Path(__file__).resolve().with_name("bos_cli").joinpath("bootstrap.py")
    spec = importlib.util.spec_from_file_location("bos_cli_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ensure_project_root_on_sys_path


if __name__ == "__main__" and __package__ is None:
    _load_bootstrap_helper()()


def check_status() -> dict[str, any]:
    """Check monitoring system status."""
    results = {
        "status": "OK",
        "components": {},
        "errors": [],
    }

    # Check metrics collector
    try:
        from monitoring.prometheus_exporter import BOSMetricsCollector
        collector = BOSMetricsCollector()
        metrics = collector.get_metrics()
        results["components"]["metrics_collector"] = {
            "status": "running",
            "counters": len(metrics["counters"]),
            "gauges": len(metrics["gauges"]),
            "histograms": len(metrics["histograms"]),
        }
    except _MONITORING_CHECK_ERRORS as e:
        results["components"]["metrics_collector"] = {"status": "error", "error": str(e)}
        results["errors"].append(f"Metrics collector error: {e}")

    # Check log file
    try:
        from nucleus.Z_Microkernel.constants import LoggingConfig
        log_file = LoggingConfig.get_log_file()
        if log_file and Path(log_file).exists():
            size = Path(log_file).stat().st_size
            results["components"]["log_file"] = {
                "status": "exists",
                "path": log_file,
                "size_bytes": size,
            }
        else:
            results["components"]["log_file"] = {"status": "not_found", "path": log_file}
    except _MONITORING_CHECK_ERRORS as e:
        results["components"]["log_file"] = {"status": "error", "error": str(e)}

    # Check alert rules
    try:
        alert_file = PROJECT_ROOT / "config" / "monitoring" / "alert_rules.yaml"
        if alert_file.exists():
            results["components"]["alert_rules"] = {
                "status": "exists",
                "path": str(alert_file),
            }
        else:
            results["components"]["alert_rules"] = {"status": "not_found"}
    except _MONITORING_CHECK_ERRORS as e:
        results["components"]["alert_rules"] = {"status": "error", "error": str(e)}

    if results["errors"]:
        results["status"] = "WARNING"

    return results


def get_metrics() -> dict[str, any]:
    """Get current metrics."""
    results = {
        "timestamp": time.time(),
        "metrics": {},
    }

    try:
        from monitoring.prometheus_exporter import get_metrics_collector
        collector = get_metrics_collector()
        results["metrics"] = collector.get_metrics()
    except _MONITORING_CHECK_ERRORS as e:
        results["error"] = str(e)

    return results


def get_alerts() -> dict[str, any]:
    """Get alert rules summary."""
    results = {
        "alert_rules": [],
        "status": "OK",
    }

    try:
        import yaml
        alert_file = PROJECT_ROOT / "config" / "monitoring" / "alert_rules.yaml"
        if alert_file.exists():
            with open(alert_file) as f:
                rules = yaml.safe_load(f)

            if rules and "groups" in rules:
                for group in rules["groups"]:
                    group_name = group.get("name", "unknown")
                    for rule in group.get("rules", []):
                        alert_info = {
                            "name": rule.get("alert", "unknown"),
                            "group": group_name,
                            "severity": rule.get("labels", {}).get("severity", "unknown"),
                            "expression": rule.get("expr", ""),
                        }
                        results["alert_rules"].append(alert_info)
    except _MONITORING_CHECK_ERRORS as e:
        results["status"] = "ERROR"
        results["error"] = str(e)

    return results


def get_logs(tail: int = 20, level: str | None = None) -> dict[str, any]:
    """Get recent logs."""
    results = {
        "logs": [],
        "status": "OK",
    }

    try:
        from nucleus.Z_Microkernel.constants import LoggingConfig
        log_file = LoggingConfig.get_log_file()

        if not log_file or not Path(log_file).exists():
            results["status"] = "NOT_FOUND"
            results["message"] = f"Log file not found: {log_file}"
            return results

        # Read last N lines
        with open(log_file) as f:
            lines = f.readlines()

        # Filter by level if specified
        if level:
            lines = [line for line in lines if level.upper() in line]

        # Get last N lines
        results["logs"] = lines[-tail:]
        results["total_lines"] = len(lines)

    except _MONITORING_CHECK_ERRORS as e:
        results["status"] = "ERROR"
        results["error"] = str(e)

    return results


def check_health() -> dict[str, any]:
    """Check overall system health."""
    results = {
        "status": "HEALTHY",
        "checks": {},
        "timestamp": time.time(),
    }

    # Check StateMgmt
    try:
        from nucleus.Z_Microkernel.organs.state_mgmt import StateMgmt
        sm = StateMgmt(":memory:")
        results["checks"]["state_mgmt"] = "OK"
        sm.close()
    except _MONITORING_CHECK_ERRORS as e:
        results["checks"]["state_mgmt"] = f"ERROR: {e}"
        results["status"] = "UNHEALTHY"

    # Check metrics collector
    try:
        from monitoring.prometheus_exporter import BOSMetricsCollector
        collector = BOSMetricsCollector()
        collector.increment_counter("health_check", value=1)
        results["checks"]["metrics_collector"] = "OK"
    except _MONITORING_CHECK_ERRORS as e:
        results["checks"]["metrics_collector"] = f"ERROR: {e}"
        results["status"] = "UNHEALTHY"

    # Check constants module
    try:
        from nucleus.Z_Microkernel.constants import DatabaseConfig, LoggingConfig
        DatabaseConfig.get_bos_root()
        LoggingConfig.get_log_level()
        results["checks"]["constants"] = "OK"
    except _MONITORING_CHECK_ERRORS as e:
        results["checks"]["constants"] = f"ERROR: {e}"
        results["status"] = "UNHEALTHY"

    return results


def print_results(results: dict, title: str) -> None:
    """Print formatted results."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    print(json.dumps(results, indent=2, default=str))


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="B-OS Monitoring & Alerting Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    %(prog)s status              # Check monitoring status
    %(prog)s metrics             # Show current metrics
    %(prog)s alerts              # List alert rules
    %(prog)s logs --tail 50      # Show last 50 log lines
    %(prog)s logs --level ERROR  # Show ERROR level logs
    %(prog)s health              # Check system health
        """
    )

    parser.add_argument(
        "command",
        choices=["status", "metrics", "alerts", "logs", "health"],
        help="Command to execute"
    )
    parser.add_argument(
        "--tail",
        type=int,
        default=20,
        help="Number of log lines to show (default: 20)"
    )
    parser.add_argument(
        "--level",
        type=str,
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Filter logs by level"
    )

    args = parser.parse_args()

    if args.command == "status":
        results = check_status()
        print_results(results, "Monitoring Status")

    elif args.command == "metrics":
        results = get_metrics()
        print_results(results, "Current Metrics")

    elif args.command == "alerts":
        results = get_alerts()
        print_results(results, "Alert Rules")

    elif args.command == "logs":
        results = get_logs(tail=args.tail, level=args.level)
        print_results(results, f"Recent Logs (last {args.tail} lines)")

    elif args.command == "health":
        results = check_health()
        print_results(results, "System Health")

    return 0 if results.get("status") in ["OK", "HEALTHY"] else 1


if __name__ == "__main__":
    sys.exit(main())
